"""Autolike do Encontros, rodando no servidor (não depende de navegador aberto).

Um único loop em segundo plano, dentro do processo da API, usando o mesmo
BadooClient (fila serial com intervalo mínimo entre chamadas). A configuração
fica num JSON (AUTOLIKE_PATH) e é editada pelo frontend.

Cuidados contra banimento (docs/api/anti-bot.md):

- ritmo humano: espera aleatória por perfil ("olhando o perfil"), sessões curtas
  com pausas longas e só dentro de uma janela de horário;
- volume baixo: meta diária sorteada abaixo do limite escolhido e uma reserva de
  likes que o autolike nunca usa;
- não curte tudo: uma parte dos perfis aceitos recebe "passar", como uma pessoa;
- qualquer sinal do Badoo (captcha, checagem de segurança, bloqueio, sessão,
  assinatura, "ação exigida" no voto) **desliga** o autolike. Ele só volta
  quando o operador religar, depois de resolver no app;
- erros comuns repetidos também desligam, em vez de insistir.
"""

from __future__ import annotations

import asyncio
import json
import logging
import math
import os
import random
import time
from collections import deque
from datetime import datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field, model_validator

from ..badoo.client import BadooClient
from ..errors import ApiError
from ..security import require_operator
from .likes import LikeCounter
from .models import Person, person, vote_result
from .profile_index import TextRule, evaluate

log = logging.getLogger("badoo.autolike")

BATCH = 20
MAX_ERRORS = 3


class AutolikeConfig(BaseModel):
    enabled: bool = False
    # Volume
    daily_limit: int = Field(25, ge=1, le=150)
    reserve: int = Field(5, ge=0, le=100)
    like_ratio: int = Field(80, ge=10, le=100)
    # Ritmo
    delay_min: int = Field(10, ge=6, le=600)
    delay_max: int = Field(35, ge=6, le=1800)
    session_votes: int = Field(12, ge=1, le=60)
    break_min: int = Field(20, ge=5, le=720)
    break_max: int = Field(60, ge=5, le=1440)
    hour_start: int = Field(9, ge=0, le=23)
    hour_end: int = Field(23, ge=1, le=24)
    # Filtros
    age_min: int | None = Field(None, ge=18, le=99)
    age_max: int | None = Field(None, ge=18, le=99)
    max_distance_km: int | None = Field(None, ge=1, le=1000)
    min_photos: int = Field(1, ge=0, le=10)
    verified_only: bool = False
    require_about: bool = False
    liked_you_always: bool = True
    filtered_action: Literal["pass", "skip"] = "pass"
    # Busca avançada como filtro: só curte quem passa na regra de texto.
    text_rule: TextRule | None = None

    @model_validator(mode="after")
    def ranges(self):
        if self.delay_min > self.delay_max:
            raise ValueError("delay_min > delay_max")
        if self.break_min > self.break_max:
            raise ValueError("break_min > break_max")
        if self.age_min and self.age_max and self.age_min > self.age_max:
            raise ValueError("age_min > age_max")
        if self.hour_start == self.hour_end:
            raise ValueError("janela de horário vazia")
        if self.text_rule is not None:
            self.text_rule.compiled()  # regex inválida: ApiError 422
        return self


class AutolikeEvent(BaseModel):
    at: int
    person_id: str | None = None
    name: str | None = None
    action: Literal["like", "pass", "skip", "info", "halt"]
    result: str | None = None
    detail: str | None = None


class AutolikeToday(BaseModel):
    day: str
    likes: int = 0
    passes: int = 0
    skipped: int = 0
    matches: int = 0
    target: int | None = None


AutolikeState = Literal[
    "off", "running", "break", "outside_hours", "done_today", "empty", "backoff", "halted"
]


class AutolikeStatus(BaseModel):
    state: AutolikeState
    message: str | None = None
    next_at: int | None = None
    halted_reason: str | None = None
    today: AutolikeToday
    likes_remaining: int
    recent: list[AutolikeEvent]


class AutolikeView(BaseModel):
    config: AutolikeConfig
    status: AutolikeStatus


def rejection(config: AutolikeConfig, profile: Person, photos: int) -> str | None:
    """Motivo para não curtir pelos filtros (None = perfil aceito)."""
    if config.age_min and (profile.age is None or profile.age < config.age_min):
        return "idade"
    if config.age_max and (profile.age is None or profile.age > config.age_max):
        return "idade"
    if config.max_distance_km and (
        profile.distance_km is None or profile.distance_km > config.max_distance_km
    ):
        return "distância"
    if photos < config.min_photos:
        return "fotos"
    if config.verified_only and not profile.verified:
        return "não verificado"
    if config.require_about and not (profile.about or "").strip():
        return "sem bio"
    rule = config.text_rule
    if rule is not None and not rule.empty():
        if evaluate(rule, profile.model_dump()) is None:
            return "texto"
    return None


def decide(config: AutolikeConfig, profile: Person, photos: int, roll: float):
    """(ação, motivo). ``roll`` em [0, 1) decide a proporção de likes."""
    if profile.liked_you and config.liked_you_always:
        return "like", "curtiu você"
    reason = rejection(config, profile, photos)
    if reason:
        return config.filtered_action, reason
    if roll * 100 >= config.like_ratio:
        return "pass", "ritmo humano"
    return "like", None


def in_window(config: AutolikeConfig, hour: int) -> bool:
    start, end = config.hour_start, config.hour_end
    return start <= hour < end if start < end else hour >= start or hour < end


class ConfigStore:
    def __init__(self, path: str = ""):
        self.path = path
        self.memory: AutolikeConfig | None = None

    def load(self) -> AutolikeConfig:
        if self.path and os.path.isfile(self.path):
            try:
                with open(self.path, encoding="utf-8") as handle:
                    return AutolikeConfig(**json.load(handle))
            except (OSError, ValueError, ApiError):
                log.warning("autolike: configuração ilegível, usando o padrão")
        return self.memory or AutolikeConfig()

    def save(self, config: AutolikeConfig) -> None:
        self.memory = config
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        temporary = f"{self.path}.tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(config.model_dump(), handle, ensure_ascii=False, indent=2)
        os.replace(temporary, self.path)


class HistoryEntry(BaseModel):
    at: int
    person_id: str
    name: str
    age: int | None = None
    city: str | None = None
    image_url: str | None = None
    action: Literal["like", "pass"]
    match: bool = False
    reason: str | None = None


class HistoryPage(BaseModel):
    items: list[HistoryEntry]
    total: int
    likes: int
    passes: int
    matches: int
    next_offset: int | None = None


HISTORY_MAX = 20000


def history_path(config_path: str) -> str:
    """Ao lado da configuração: autolike.json -> autolike-history.jsonl."""
    if not config_path:
        return ""
    base = config_path[:-5] if config_path.endswith(".json") else config_path
    return f"{base}-history.jsonl"


class HistoryStore:
    """Votos dados pelo autolike, um JSON por linha (só acrescenta).

    Carrega tudo na partida e mantém em memória; o arquivo é a fonte durável.
    Vazio = só memória (testes).
    """

    def __init__(self, path: str = ""):
        self.path = path
        self.entries: list[HistoryEntry] = []
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                for line in handle:
                    try:
                        self.entries.append(HistoryEntry(**json.loads(line)))
                    except (ValueError, TypeError):
                        continue
            self.entries = self.entries[-HISTORY_MAX:]

    def add(self, entry: HistoryEntry) -> None:
        self.entries.append(entry)
        if len(self.entries) > HISTORY_MAX:
            del self.entries[: len(self.entries) - HISTORY_MAX]
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        descriptor = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(descriptor, "a", encoding="utf-8") as handle:
            handle.write(entry.model_dump_json() + "\n")

    def page(
        self, kind: str, limit: int, offset: int, search: str | None = None
    ) -> HistoryPage:
        def keep(entry: HistoryEntry) -> bool:
            if kind == "likes" and entry.action != "like":
                return False
            if kind == "matches" and not entry.match:
                return False
            if kind == "passes" and entry.action != "pass":
                return False
            return not search or search.casefold() in entry.name.casefold()

        recent = sorted(reversed(self.entries), key=lambda e: e.at, reverse=True)
        chosen = [e for e in recent if keep(e)]
        items = chosen[offset : offset + limit]
        return HistoryPage(
            items=items,
            total=len(chosen),
            likes=sum(e.action == "like" for e in self.entries),
            passes=sum(e.action == "pass" for e in self.entries),
            matches=sum(e.match for e in self.entries),
            next_offset=offset + limit if offset + limit < len(chosen) else None,
        )


class Autoliker:
    def __init__(
        self,
        client: BadooClient,
        likes: LikeCounter,
        store: ConfigStore,
        history: HistoryStore | None = None,
    ):
        self.client = client
        self.likes = likes
        self.store = store
        self.history = history or HistoryStore()
        self.config = store.load()
        self.wake = asyncio.Event()
        self.task: asyncio.Task | None = None
        # Testes usam 0 para não esperar de verdade.
        self.scale = 1.0
        self.state: AutolikeState = "off"
        self.message: str | None = None
        self.next_at: float | None = None
        self.halted_reason: str | None = None
        self.recent: deque[dict] = deque(maxlen=40)
        self.queue: list[dict] = []
        self.seen: dict[str, None] = {}
        self.cursor: str | None = None
        self.session_left = 0
        self.break_until = 0.0
        self.empty_until = 0.0
        self.errors = 0

    # ---- ciclo de vida -------------------------------------------------
    def start(self) -> None:
        if not self.task:
            self.task = asyncio.create_task(self.run(), name="badoo-autolike")

    async def stop(self) -> None:
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None

    def update(self, config: AutolikeConfig) -> None:
        if config.enabled and not self.config.enabled:
            # Religado pelo operador: começa uma sessão nova, sem pausa herdada.
            self.halted_reason = None
            self.errors = 0
            self.break_until = self.empty_until = 0.0
            self.session_left = 0
        self.store.save(config)
        self.config = config
        self.wake.set()

    # ---- contadores do dia ---------------------------------------------
    async def today(self) -> AutolikeToday:
        day = self.likes.today()
        raw = await self.likes.get(f"auto:{day}")
        try:
            return AutolikeToday(**json.loads(raw)) if raw else AutolikeToday(day=day)
        except ValueError:
            return AutolikeToday(day=day)

    async def save_today(self, today: AutolikeToday) -> None:
        await self.likes.set(f"auto:{today.day}", today.model_dump_json())

    async def status(self) -> AutolikeStatus:
        today = await self.today()
        return AutolikeStatus(
            state=self.state,
            message=self.message,
            next_at=int(self.next_at) if self.next_at else None,
            halted_reason=self.halted_reason,
            today=today,
            likes_remaining=(await self.likes.status())["remaining"],
            recent=[AutolikeEvent(**e) for e in reversed(self.recent)],
        )

    def event(self, action: str, profile: Person | None = None, **extra) -> None:
        self.recent.append(
            {
                "at": int(time.time()),
                "person_id": profile.id if profile else None,
                "name": profile.name if profile else None,
                "action": action,
                **extra,
            }
        )

    # ---- loop ----------------------------------------------------------
    async def pause(self, seconds: float) -> bool:
        """Espera (interrompível por mudança de configuração). True = acordado."""
        self.next_at = time.time() + seconds
        self.wake.clear()
        try:
            await asyncio.wait_for(self.wake.wait(), timeout=max(0.0, seconds * self.scale))
            return True
        except asyncio.TimeoutError:
            return False
        finally:
            self.next_at = None

    def set(self, state: AutolikeState, message: str | None = None) -> None:
        self.state, self.message = state, message

    def halt(self, reason: str, message: str) -> None:
        log.warning("autolike desligado: %s", reason)
        self.halted_reason = reason
        self.event("halt", result=reason, detail=message)
        self.config = self.config.model_copy(update={"enabled": False})
        self.store.save(self.config)
        self.set("halted", message)
        self.queue.clear()

    async def run(self) -> None:
        while True:
            try:
                await self.tick()
            except asyncio.CancelledError:
                raise
            except ApiError as error:
                if self.client.paused:
                    self.halt(error.code, error.message)
                    continue
                self.errors += 1
                self.event("info", result=error.code, detail=error.message)
                if self.errors >= MAX_ERRORS:
                    self.halt(error.code, f"{MAX_ERRORS} erros seguidos: {error.message}")
                    continue
                self.queue.clear()
                self.set("backoff", f"Erro do Badoo ({error.code}). Tentando de novo mais tarde.")
                await self.pause(random.uniform(300, 900))
            except Exception:  # noqa: BLE001 - registra e desliga
                log.exception("autolike: erro inesperado")
                self.halt("INTERNAL_ERROR", "Erro interno no autolike. Veja os logs da API.")

    async def tick(self) -> None:
        config = self.config
        if not config.enabled:
            if self.state != "halted":
                self.set("off")
            self.wake.clear()
            await self.wake.wait()
            return
        if self.client.paused:
            self.halt(self.client.paused.code, self.client.paused.message)
            return
        if not self.client.settings.session:
            self.halt("BADOO_NOT_CONFIGURED", "Sessão Badoo não configurada no servidor.")
            return

        now = datetime.now(self.likes.zone)
        if not in_window(config, now.hour):
            start = now.replace(hour=config.hour_start, minute=0, second=0, microsecond=0)
            if start <= now:
                start += timedelta(days=1)
            self.queue.clear()
            self.set("outside_hours", f"Fora do horário ({config.hour_start}h–{config.hour_end}h).")
            await self.pause((start - now).total_seconds() + random.uniform(0, 1200))
            return

        today = await self.today()
        if today.target is None or today.target > config.daily_limit:
            # Meta do dia sorteada entre 80% e 100% do limite: o volume varia.
            low = max(1, math.ceil(config.daily_limit * 0.8))
            today.target = random.randint(low, config.daily_limit)
            await self.save_today(today)
        quota = await self.likes.status()
        if quota["reached"] or today.likes >= today.target or quota["remaining"] <= config.reserve:
            reason = (
                "o Badoo avisou que a cota acabou" if quota["reached"]
                else f"meta de hoje atingida ({today.likes}/{today.target})"
                if today.likes >= today.target
                else f"restam {quota['remaining']} likes, reservados para você"
            )
            tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=5, second=0, microsecond=0)
            self.queue.clear()
            self.set("done_today", f"Pronto por hoje: {reason}.")
            await self.pause((tomorrow - now).total_seconds())
            return

        wall = time.time()
        if self.break_until > wall:
            self.set("break", "Pausa entre sessões.")
            await self.pause(self.break_until - wall)
            return
        if self.empty_until > wall:
            self.set("empty", "Sem perfis novos na fila. Tentando mais tarde.")
            await self.pause(self.empty_until - wall)
            return

        if self.session_left <= 0:
            low = max(1, math.ceil(config.session_votes * 0.6))
            self.session_left = random.randint(low, config.session_votes)
        self.set("running")

        if not self.queue and not await self.refill():
            self.empty_until = time.time() + random.uniform(1800, 3600)
            return
        raw = self.queue.pop(0)
        await self.handle(config, raw)

    async def refill(self) -> bool:
        result = await self.client.encounters(BATCH, self.cursor)
        await self.likes.server_quota((result.get("quota") or {}).get("yes_votes_quota"))
        fresh = []
        for item in result.get("results") or []:
            user = item.get("user") if isinstance(item, dict) else None
            if not isinstance(user, dict) or not user.get("user_id"):
                continue
            user_id = str(user["user_id"])
            if item.get("has_user_voted") or user_id in self.seen:
                continue
            fresh.append(user)
        if result.get("results"):
            last = result["results"][-1].get("user") or {}
            self.cursor = str(last.get("user_id") or "") or None
        self.queue = fresh
        self.errors = 0
        return bool(fresh)

    async def handle(self, config: AutolikeConfig, raw: dict) -> None:
        profile = person(raw)
        self.seen[profile.id] = None
        while len(self.seen) > 5000:
            self.seen.pop(next(iter(self.seen)))
        photos = len(profile.photos)
        action, reason = decide(config, profile, photos, random.random())
        today = await self.today()
        if action == "skip":
            today.skipped += 1
            await self.save_today(today)
            self.event("skip", profile, detail=reason)
            return

        # "Olhando o perfil" antes de votar. Mudou a configuração? Reavalia.
        if await self.pause(random.uniform(config.delay_min, config.delay_max)):
            self.queue.insert(0, raw)
            self.seen.pop(profile.id, None)
            return

        like = action == "like"
        try:
            response = await self.client.vote(profile.id, like)
        except ApiError as error:
            if error.code != "ENCOUNTER_NOT_LOADED":
                raise
            # Votado à mão no frontend enquanto o autolike esperava.
            self.event("skip", profile, detail="já votado")
            return
        result = vote_result(response)
        await self.likes.apply_vote(like, result.result, response)
        self.errors = 0
        today = await self.today()
        if result.result in ("accepted", "match"):
            if like:
                today.likes += 1
                today.matches += result.result == "match"
            else:
                today.passes += 1
            await self.save_today(today)
            self.event(action, profile, result=result.result, detail=reason)
            self.history.add(
                HistoryEntry(
                    at=int(time.time()),
                    person_id=profile.id,
                    name=profile.name,
                    age=profile.age,
                    city=profile.city,
                    image_url=profile.image_url,
                    action=action,
                    match=result.result == "match",
                    reason=reason,
                )
            )
        elif result.result == "quota_reached":
            self.event("info", profile, result="quota_reached", detail="Cota de likes do Badoo esgotada.")
            return
        else:
            self.halt(
                f"VOTE_{result.result.upper()}",
                result.message or "O Badoo pediu uma ação antes de continuar. Resolva no app.",
            )
            return

        self.session_left -= 1
        if self.session_left <= 0:
            minutes = random.uniform(config.break_min, config.break_max)
            self.break_until = time.time() + minutes * 60
            self.queue.clear()


# ---- API ---------------------------------------------------------------
router = APIRouter(
    prefix="/api/v1/autolike",
    tags=["Autolike"],
    dependencies=[Depends(require_operator)],
)


async def view(autoliker: Autoliker) -> AutolikeView:
    return AutolikeView(config=autoliker.config, status=await autoliker.status())


@router.get("", response_model=AutolikeView, summary="Configuração e estado do autolike")
async def read_autolike(request: Request):
    """Não acessa o Badoo. O frontend consulta com frequência."""
    return await view(request.app.state.autoliker)


@router.get(
    "/history", response_model=HistoryPage, summary="Histórico de votos do autolike"
)
async def read_history(
    request: Request,
    kind: Literal["likes", "matches", "passes", "all"] = "likes",
    limit: Annotated[int, Query(ge=1, le=100)] = 30,
    offset: Annotated[int, Query(ge=0, le=HISTORY_MAX)] = 0,
    q: Annotated[str | None, Query(max_length=80)] = None,
):
    """Perfis curtidos (ou passados) pelo autolike, do mais recente ao mais
    antigo. Não acessa o Badoo. ``match`` é o que o Badoo respondeu no voto."""
    return request.app.state.autoliker.history.page(kind, limit, offset, q)


@router.put("", response_model=AutolikeView, summary="Salvar a configuração do autolike")
async def save_autolike(request: Request, body: AutolikeConfig):
    """Liga, desliga e ajusta o autolike. Ligar curte perfis de verdade no Badoo,
    no ritmo configurado, mesmo com o frontend fechado. Religar depois de uma
    parada automática limpa o motivo; resolva antes o que o Badoo pediu."""
    autoliker = request.app.state.autoliker
    if body.enabled and autoliker.client.paused:
        raise ApiError(
            "BADOO_PAUSED",
            "As chamadas do Badoo estão pausadas. Resolva no app e reinicie a API antes de ligar.",
            503,
        )
    autoliker.update(body)
    await asyncio.sleep(0)
    return await view(autoliker)
