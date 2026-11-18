"""Índice local de perfis e busca avançada por texto (bio, interesses, intenção).

O Badoo não tem busca por texto em perfis de outras pessoas (`search_string` da
folder 10 é ignorado, `SERVER_SEARCH_INTERESTS` busca no catálogo). Então todo
perfil que passa pela API (Por perto, Encontros, Curtiu você, filas do autolike)
entra neste índice, e a busca roda aqui: palavra, curinga ou regex, sem
diferenciar maiúsculas e acentos, com atalhos para contato externo e hashtags.

O índice guarda só texto e links de foto, fica no disco local
(PROFILE_INDEX_PATH) e expira perfis não vistos há RETENTION_DAYS dias.
A varredura ativa do Por perto é opcional, manual e lenta.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import time
import unicodedata
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field, field_validator

from ..badoo.client import BadooClient
from ..errors import ApiError
from ..security import require_operator
from .models import person

log = logging.getLogger("badoo.index")

RETENTION_DAYS = 30
MAX_PROFILES = 20000
MAX_TEXT = 4000
SAVE_EVERY = 20.0
SOURCES = {10: "nearby", 6: "liked_you"}

TextField = Literal["about", "interests", "intention", "name"]
Source = Literal["nearby", "encounters", "liked_you"]


def fold(text: str) -> str:
    """Minúsculas e sem acentos: "Café" e "cafe" são iguais."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


HASHTAG = re.compile(r"#(\w{2,40})")
# Contato fora do Badoo (no texto já normalizado). Pega disfarces comuns.
CONTACT = re.compile(
    r"(?:instagram\.com/\S+|tiktok\.com/\S+|wa\.me/\S+|t\.me/\S+"
    r"|(?<![\w.])@\s?[a-z0-9_][a-z0-9_.]{2,29}"
    r"|\b(?:insta(?:gram)?|1nsta|inst4|ig|tiktok|whats(?:app)?|zap|wpp|telegram|tg"
    r"|snap(?:chat)?|twitter|onlyfans|privacy)\b\s*[:=\-–>]*\s*@?\s?[a-z0-9_.]{0,30}"
    r"|\(?\b\d{2}\)?\s?9\s?\d{4}[\s.-]?\d{4}\b)"
)
# Padrões que fazem o `re` travar (backtracking catastrófico).
NESTED = re.compile(r"\((?:[^()\\]|\\.)*[+*}](?:[^()\\]|\\.)*\)\s*[+*{]")
BACKREF = re.compile(r"\\[1-9]|\(\?P=")


class TextRule(BaseModel):
    """Regra de texto: usada na busca e como filtro do autolike."""

    terms: list[Annotated[str, Field(min_length=1, max_length=120)]] = Field(
        default_factory=list, max_length=20
    )
    mode: Literal["text", "wildcard", "regex"] = "text"
    match: Literal["any", "all"] = "any"
    fields: list[TextField] = Field(
        default_factory=lambda: ["about", "interests", "intention"], min_length=1
    )
    exclude: list[Annotated[str, Field(min_length=1, max_length=120)]] = Field(
        default_factory=list, max_length=20
    )
    contact: bool = False
    hashtags: list[Annotated[str, Field(min_length=1, max_length=40)]] = Field(
        default_factory=list, max_length=20
    )

    @field_validator("terms", "exclude")
    @classmethod
    def strip(cls, values: list[str]) -> list[str]:
        return [v.strip() for v in values if v.strip()]

    @field_validator("hashtags")
    @classmethod
    def tags(cls, values: list[str]) -> list[str]:
        return [fold(v.strip().lstrip("#")) for v in values if v.strip().lstrip("#")]

    def empty(self) -> bool:
        return not (self.terms or self.exclude or self.contact or self.hashtags)

    def compiled(self) -> tuple[list[re.Pattern], list[re.Pattern]]:
        return [compile_term(t, self.mode) for t in self.terms], [
            compile_term(t, self.mode) for t in self.exclude
        ]


def compile_term(term: str, mode: str) -> re.Pattern:
    """text = trecho em qualquer lugar; wildcard = palavra inteira, com * e ?;
    regex = expressão regular (sem quantificadores aninhados nem backrefs)."""
    folded = fold(term)
    if mode == "text":
        return re.compile(re.escape(folded))
    if mode == "wildcard":
        body = "".join(
            r"\w*" if c == "*" else r"\w" if c == "?" else re.escape(c) for c in folded
        )
        start = "" if folded.startswith("*") else r"(?<!\w)"
        end = "" if folded.endswith("*") else r"(?!\w)"
        return re.compile(start + body + end)
    if NESTED.search(term) or BACKREF.search(term):
        raise ApiError(
            "INVALID_PATTERN",
            f"Regex “{term}” tem quantificador aninhado ou backreference, que podem travar a busca.",
            422,
        )
    try:
        return re.compile(folded, re.IGNORECASE)
    except re.error as error:
        raise ApiError("INVALID_PATTERN", f"Regex “{term}” inválida: {error}.", 422) from None


class Hit(BaseModel):
    field: str
    text: str
    start: int
    end: int
    # Posição no texto inteiro (para não repetir trechos sobrepostos).
    span: tuple[int, int] = Field((0, 0), exclude=True)


def snippet(field: str, text: str, start: int, end: int) -> Hit:
    left = max(0, start - 50)
    right = min(len(text), end + 50)
    prefix = "…" if left else ""
    suffix = "…" if right < len(text) else ""
    piece = prefix + text[left:right] + suffix
    return Hit(
        field=field,
        text=piece,
        start=start - left + len(prefix),
        end=end - left + len(prefix),
        span=(start, end),
    )


def documents(profile: dict, fields: list[str]) -> list[tuple[str, str, str]]:
    """(campo, texto original, texto normalizado). fold() preserva o tamanho
    na maioria dos casos; quando não, o trecho usa o normalizado."""
    result = []
    for name in fields:
        value = profile.get(name)
        if name == "interests":
            value = " · ".join(value or [])
        if not value:
            continue
        original = str(value)[:MAX_TEXT]
        folded = fold(original)
        result.append((name, original if len(folded) == len(original) else folded, folded))
    return result


def evaluate(rule: TextRule, profile: dict, compiled=None) -> list[Hit] | None:
    """Trechos que casaram, ou None se o perfil não passa na regra."""
    include, exclude = compiled or rule.compiled()
    docs = documents(profile, rule.fields)
    hits: list[Hit] = []
    for pattern in exclude:
        if any(pattern.search(folded) for _, _, folded in docs):
            return None
    if include:
        found = 0
        for pattern in include:
            matched = False
            for name, original, folded in docs:
                hit = pattern.search(folded)
                if hit and hit.end() > hit.start():
                    overlaps = any(
                        h.field == name and h.span[0] < hit.end() and hit.start() < h.span[1]
                        for h in hits
                    )
                    if not overlaps:
                        hits.append(snippet(name, original, hit.start(), hit.end()))
                    matched = True
                    break
            found += matched
        if (rule.match == "all" and found < len(include)) or found == 0:
            return None
    if rule.contact:
        about = documents(profile, ["about", "name", "intention"])
        contact = next(
            ((n, o, m) for n, o, f in about if (m := CONTACT.search(f))), None
        )
        if not contact:
            return None
        name, original, hit = contact
        hits.append(snippet(name, original, hit.start(), hit.end()))
    if rule.hashtags:
        wanted = set(rule.hashtags)
        tagged = None
        for name, original, folded in docs:
            for hit in HASHTAG.finditer(folded):
                if hit.group(1) in wanted:
                    tagged = snippet(name, original, hit.start(), hit.end())
                    break
            if tagged:
                break
        if not tagged:
            return None
        hits.append(tagged)
    return hits


# ---- índice -------------------------------------------------------------
class IndexedProfile(BaseModel):
    id: str
    name: str
    age: int | None = None
    city: str | None = None
    image_url: str | None = None
    photos: list[str] = Field(default_factory=list)
    verified: bool | None = None
    about: str | None = None
    interests: list[str] = Field(default_factory=list)
    intention: str | None = None
    distance: str | None = None
    distance_km: int | None = None
    liked_you: bool = False
    blurred: bool = False
    sources: list[str] = Field(default_factory=list)
    first_seen: int
    last_seen: int


class ProfileIndex:
    def __init__(self, path: str = ""):
        self.path = path
        self.profiles: dict[str, IndexedProfile] = {}
        self.dirty = False
        self.task: asyncio.Task | None = None
        if path and os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as handle:
                    for raw in json.load(handle).get("profiles", []):
                        try:
                            item = IndexedProfile(**raw)
                        except (ValueError, TypeError):
                            continue
                        self.profiles[item.id] = item
            except (OSError, ValueError):
                log.warning("índice de perfis ilegível; começando vazio")
        self.prune()

    def prune(self) -> None:
        cutoff = time.time() - RETENTION_DAYS * 86400
        for key in [k for k, v in self.profiles.items() if v.last_seen < cutoff]:
            del self.profiles[key]
            self.dirty = True
        if len(self.profiles) > MAX_PROFILES:
            ordered = sorted(self.profiles.values(), key=lambda p: p.last_seen)
            for item in ordered[: len(self.profiles) - MAX_PROFILES]:
                del self.profiles[item.id]
            self.dirty = True

    def ingest(self, users: list[dict], source: str) -> int:
        """Acrescenta ou atualiza perfis. Campos vazios não apagam os já vistos."""
        now = int(time.time())
        added = 0
        for raw in users:
            if not isinstance(raw, dict) or not raw.get("user_id"):
                continue
            try:
                seen = person(raw, blurred=source == "liked_you")
            except (KeyError, TypeError, ValueError):
                continue
            fresh = {
                "name": seen.name,
                "age": seen.age,
                "city": seen.city,
                "image_url": seen.image_url,
                "photos": [p.url for p in seen.photos][:12],
                "verified": seen.verified,
                "about": seen.about,
                "interests": seen.interests,
                "intention": seen.intention,
                "distance": seen.distance,
                "distance_km": seen.distance_km,
            }
            current = self.profiles.get(seen.id)
            if current is None:
                self.profiles[seen.id] = IndexedProfile(
                    id=seen.id,
                    **fresh,
                    liked_you=seen.liked_you or source == "liked_you",
                    blurred=source == "liked_you",
                    sources=[source],
                    first_seen=now,
                    last_seen=now,
                )
                added += 1
            else:
                update = {
                    k: v
                    for k, v in fresh.items()
                    if v not in (None, [], "") and not (k == "name" and v == "Perfil sem nome")
                }
                if source == "liked_you":
                    # A foto da folder 6 vem censurada: não troca uma boa.
                    update.pop("image_url", None)
                    update.pop("photos", None)
                elif "image_url" in update:
                    update["blurred"] = False
                update["liked_you"] = current.liked_you or seen.liked_you or source == "liked_you"
                update["sources"] = sorted({*current.sources, source})
                update["last_seen"] = now
                self.profiles[seen.id] = current.model_copy(update=update)
        if users:
            self.dirty = True
            if len(self.profiles) > MAX_PROFILES:
                self.prune()
        return added

    def clear(self) -> None:
        self.profiles.clear()
        self.dirty = True

    def save(self) -> None:
        self.dirty = False
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        temporary = f"{self.path}.tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(
                {"profiles": [p.model_dump() for p in self.profiles.values()]},
                handle,
                ensure_ascii=False,
            )
        os.replace(temporary, self.path)

    def start(self) -> None:
        if not self.task:
            self.task = asyncio.create_task(self.autosave(), name="profile-index-save")

    async def autosave(self) -> None:
        while True:
            await asyncio.sleep(SAVE_EVERY)
            if self.dirty:
                self.prune()
                try:
                    self.save()
                except OSError:
                    log.exception("índice de perfis: falha ao salvar")

    async def stop(self) -> None:
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None
        if self.dirty:
            self.save()

    def stats(self) -> dict:
        by_source: dict[str, int] = {}
        for item in self.profiles.values():
            for source in item.sources:
                by_source[source] = by_source.get(source, 0) + 1
        oldest = min((p.first_seen for p in self.profiles.values()), default=None)
        return {
            "total": len(self.profiles),
            "by_source": by_source,
            "oldest": oldest,
            "with_about": sum(bool(p.about) for p in self.profiles.values()),
            "retention_days": RETENTION_DAYS,
        }

    def hashtags(self, limit: int) -> list[dict]:
        counts: dict[str, int] = {}
        for item in self.profiles.values():
            tags = {m.group(1) for m in HASHTAG.finditer(fold(item.about or ""))}
            for tag in tags:
                counts[tag] = counts.get(tag, 0) + 1
        ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
        return [{"tag": tag, "count": count} for tag, count in ordered]


# ---- varredura ativa (opcional) ----------------------------------------
class Scanner:
    """Folheia o Por perto devagar para encher o índice. Manual, com teto de
    páginas e pausas aleatórias além do intervalo do BadooClient."""

    def __init__(self, client: BadooClient):
        self.client = client
        self.task: asyncio.Task | None = None
        self.scale = 1.0
        self.state: dict = {"state": "idle"}

    @property
    def running(self) -> bool:
        return bool(self.task and not self.task.done())

    def start(self, pages: int) -> dict:
        if self.running:
            raise ApiError("SCAN_RUNNING", "Já existe uma varredura em andamento.", 409)
        if self.client.paused:
            raise ApiError("BADOO_PAUSED", "As chamadas do Badoo estão pausadas.", 503)
        self.state = {
            "state": "running",
            "pages": pages,
            "done_pages": 0,
            "profiles": 0,
            "new": 0,
            "started_at": int(time.time()),
            "finished_at": None,
            "error": None,
        }
        self.task = asyncio.create_task(self.run(pages), name="profile-scan")
        return dict(self.state)

    async def stop(self) -> None:
        if self.running:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def run(self, pages: int) -> None:
        state = self.state
        offset = 0
        index = self.client.index
        try:
            for page in range(pages):
                if page:
                    await asyncio.sleep(random.uniform(6, 14) * self.scale)
                before = len(index.profiles) if index else 0
                result = await self.client.users(10, 20, None, offset)
                users = [
                    u
                    for s in result.get("section") or []
                    for u in s.get("users") or []
                    if u.get("user_id")
                ]
                state["done_pages"] += 1
                state["profiles"] += len(users)
                state["new"] += (len(index.profiles) - before) if index else 0
                if not users:
                    break
                offset += len(users)
            state["state"] = "done"
        except asyncio.CancelledError:
            state["state"] = "cancelled"
            raise
        except ApiError as error:
            state.update(state="failed", error=error.code)
        finally:
            state["finished_at"] = int(time.time())


# ---- API -----------------------------------------------------------------
class SearchRequest(BaseModel):
    rule: TextRule = Field(default_factory=TextRule)
    sources: list[Source] = Field(default_factory=list)
    age_min: int | None = Field(None, ge=18, le=99)
    age_max: int | None = Field(None, ge=18, le=99)
    verified_only: bool = False
    sort: Literal["recent", "distance", "age"] = "recent"
    limit: int = Field(30, ge=1, le=100)
    offset: int = Field(0, ge=0, le=MAX_PROFILES)


class SearchItem(IndexedProfile):
    hits: list[Hit] = Field(default_factory=list)
    votable: bool = False
    openable: bool = False


class SearchPage(BaseModel):
    items: list[SearchItem]
    total: int
    scanned: int
    next_offset: int | None = None


class IndexStats(BaseModel):
    total: int
    by_source: dict[str, int]
    oldest: int | None
    with_about: int
    retention_days: int
    scan: dict


class ScanRequest(BaseModel):
    pages: int = Field(5, ge=1, le=10)


router = APIRouter(
    prefix="/api/v1/search",
    tags=["Busca avançada"],
    dependencies=[Depends(require_operator)],
)


def run_search(index: ProfileIndex, client: BadooClient, body: SearchRequest) -> SearchPage:
    compiled = body.rule.compiled()
    found: list[SearchItem] = []
    for item in index.profiles.values():
        if body.sources and not set(body.sources) & set(item.sources):
            continue
        if body.verified_only and not item.verified:
            continue
        if body.age_min and (item.age is None or item.age < body.age_min):
            continue
        if body.age_max and (item.age is None or item.age > body.age_max):
            continue
        hits = evaluate(body.rule, item.model_dump(), compiled)
        if hits is None:
            continue
        found.append(
            SearchItem(
                **item.model_dump(),
                hits=hits,
                votable=item.id in client.encounter_ids,
                openable=item.id in client.known_ids,
            )
        )
    if body.sort == "distance":
        found.sort(key=lambda p: (p.distance_km is None, p.distance_km or 0))
    elif body.sort == "age":
        found.sort(key=lambda p: (p.age is None, p.age or 0))
    else:
        found.sort(key=lambda p: -p.last_seen)
    end = body.offset + body.limit
    return SearchPage(
        items=found[body.offset : end],
        total=len(found),
        scanned=len(index.profiles),
        next_offset=end if end < len(found) else None,
    )


@router.post("", response_model=SearchPage, summary="Buscar no índice local de perfis")
async def search(request: Request, body: SearchRequest):
    """Não acessa o Badoo. Busca em bio, interesses, intenção e nome dos perfis
    já vistos por esta API. ``votable``: dá para curtir/passar agora (está na
    fila de Encontros carregada); ``openable``: dá para abrir o perfil completo."""
    return run_search(request.app.state.profile_index, request.app.state.badoo, body)


@router.get("/index", response_model=IndexStats, summary="Tamanho do índice e varredura")
async def index_stats(request: Request):
    return {
        **request.app.state.profile_index.stats(),
        "scan": request.app.state.scanner.state,
    }


@router.get("/hashtags", summary="Hashtags mais comuns nas bios do índice")
async def hashtags(request: Request, limit: int = 40) -> list[dict]:
    return request.app.state.profile_index.hashtags(max(1, min(limit, 200)))


@router.delete("/index", response_model=IndexStats, summary="Apagar o índice local")
async def clear_index(request: Request):
    index = request.app.state.profile_index
    index.clear()
    index.save()
    return {**index.stats(), "scan": request.app.state.scanner.state}


@router.post("/scan", summary="Varredura lenta do Por perto para encher o índice")
async def scan(request: Request, body: ScanRequest) -> dict:
    """Lê até ``pages`` páginas da folder 10 (20 perfis cada), com 6–14 s extras
    entre páginas. Só leitura, mas folhear muito é o comportamento mais
    "robótico" daqui: use pouco."""
    return request.app.state.scanner.start(body.pages)
