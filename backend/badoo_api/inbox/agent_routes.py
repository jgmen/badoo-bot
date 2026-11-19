"""Configuração do agente pelo frontend: revisão, modelo, prompts e pessoas.

Não acessa o Badoo. Lê e grava no Redis compartilhado com o processo do agente,
que aplica as mudanças no próximo job. A lista de modelos vem do Ollama local
ou, no provedor ChatGPT, do ``codex app-server`` (login no navegador).
"""

import asyncio
import contextlib
import time
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, Path as PathParam, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from ..codex_app import CodexAppServer, CodexError, codex_binary
from ..errors import ApiError
from ..security import require_operator
from .answers import AuthorizedAnswers
from .photos import ID as PHOTO_ID, LibraryError
from .activity import ONLINE_MS, STAGES as ACTIVITY_STAGES, ActivityStore
from .agent_store import VISION_STAGES, AgentStore
from .lab import SCOPES, TARGETS, LabStore
from .model_config import EFFORTS
from .queue import now_ms

router = APIRouter(
    prefix="/api/v1/agent",
    tags=["Agente"],
    dependencies=[Depends(require_operator)],
)

OLLAMA = {"id": "ollama", "label": "Ollama (local)"}
CHATGPT = {"id": "chatgpt_browser", "label": "ChatGPT (login no navegador)"}
Stage = Literal["analysis", "judge", "persona", "reader", "draft", "images"]
LOGIN_TIMEOUT = 600


def providers() -> list[dict]:
    # O ChatGPT usa o Codex CLI oficial; sem ele instalado, fica indisponível.
    return [
        {**OLLAMA, "available": True},
        {**CHATGPT, "available": codex_binary() is not None},
    ]


def codex_server(request: Request) -> CodexAppServer:
    return CodexAppServer(request.app.state.settings.codex_home or None)


def codex_failure(error: CodexError) -> ApiError:
    status = 503 if error.code in {"CODEX_NOT_INSTALLED", "CODEX_CLOSED"} else 502
    return ApiError(error.code, error.message, status)


def masked(email: str | None) -> str | None:
    if not email or "@" not in email:
        return None
    name, domain = email.split("@", 1)
    return f"{name[:1]}***@{domain}"


def ollama_client(host: str) -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=host, timeout=10, trust_env=False)


def agent_store(request: Request) -> AgentStore:
    drafts = request.app.state.drafts
    if drafts is None:
        raise ApiError(
            "AGENT_REQUIRES_REDIS",
            "O agente exige REDIS_URL configurado no backend.",
            503,
        )
    return AgentStore(drafts.redis)


def catalog():
    # O agente é o dono dos prompts; os textos padrão vêm do arquivo privado.
    from agent import prompts

    try:
        return prompts.EDITABLE, prompts.defaults()
    except prompts.PromptsMissing as error:
        raise ApiError("PROMPTS_FILE_MISSING", str(error), 503) from None


class Provider(BaseModel):
    id: str
    label: str
    available: bool


class StageChoice(BaseModel):
    """Modelo próprio de uma etapa. model None = padrão do provedor/plano."""

    provider: str = Field(max_length=64)
    model: str | None = Field(default=None, min_length=1, max_length=200)
    effort: Literal[EFFORTS] | None = None  # type: ignore[valid-type]


class AgentSettings(BaseModel):
    review_mode: Literal["manual", "auto"]
    provider: str
    model: str
    vision_model: str
    chatgpt_model: str | None = None
    chatgpt_vision_model: str | None = None
    chatgpt_effort: str | None = None
    stages: dict[Stage, StageChoice] = Field(default_factory=dict)
    auto_delay_min: int
    auto_delay_max: int
    auto_max_per_hour: int
    providers: list[Provider]


class SettingsEdit(BaseModel):
    review_mode: Literal["manual", "auto"] | None = None
    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, min_length=1, max_length=200)
    vision_model: str | None = Field(default=None, min_length=1, max_length=200)
    # "" volta ao padrão do plano/modelo.
    chatgpt_model: str | None = Field(default=None, max_length=200)
    chatgpt_vision_model: str | None = Field(default=None, max_length=200)
    chatgpt_effort: Literal[EFFORTS + ("",)] | None = None  # type: ignore[valid-type]
    # Por etapa: uma escolha própria, ou null para voltar ao padrão.
    stages: dict[Stage, StageChoice | None] | None = None
    auto_delay_min: int | None = Field(default=None, ge=0, le=3600)
    auto_delay_max: int | None = Field(default=None, ge=0, le=3600)
    auto_max_per_hour: int | None = Field(default=None, ge=1, le=60)


class LocalModel(BaseModel):
    name: str
    size_gb: float
    parameters: str | None = None
    vision: bool = False
    tools: bool = False


class PromptItem(BaseModel):
    key: str
    title: str
    description: str
    group: str
    text: str
    default: str
    edited: bool


class PromptEdit(BaseModel):
    text: str = Field(min_length=20, max_length=20000)


class PersonSummary(BaseModel):
    person_id: str
    name: str | None = None
    photo_url: str | None = None
    updated_at: int = 0
    model: str | None = None
    summary: str | None = None
    # Juiz: compatibilidade (0-10), se vale investir e a intenção declarada.
    score: int | None = None
    verdict: str | None = None
    intent: str | None = None


class PersonDetail(PersonSummary):
    analysis: dict | None = None
    persona: dict | None = None
    judge: dict | None = None
    conversation: dict | None = None


class Done(BaseModel):
    ok: Literal[True] = True


def effective(request: Request, stored: dict) -> dict:
    default_model = request.app.state.settings.agent_model
    return {
        **stored,
        "model": stored["model"] or default_model,
        "vision_model": stored["vision_model"] or stored["model"] or default_model,
        "providers": providers(),
    }


@router.get("/settings", response_model=AgentSettings, summary="Configuração atual")
async def read_settings(request: Request):
    return effective(request, await agent_store(request).settings())


@router.put("/settings", response_model=AgentSettings, summary="Alterar configuração")
async def write_settings(request: Request, body: SettingsEdit):
    """Modo de revisão, modelo e limites do automático. Vale no próximo job.

    No modo automático, rascunhos marcados com ⚠ continuam esperando aprovação,
    e o envio respeita a espera aleatória e o limite por hora.
    """
    changes = body.model_dump(exclude_none=True, exclude={"stages"})
    for key in ("chatgpt_model", "chatgpt_vision_model", "chatgpt_effort"):
        if changes.get(key) == "":
            changes[key] = None
    if "provider" in changes and not any(
        p["id"] == changes["provider"] and p["available"] for p in providers()
    ):
        raise ApiError(
            "PROVIDER_UNAVAILABLE", "Este provedor não está disponível aqui.", 422
        )
    if changes.get("provider") == CHATGPT["id"]:
        status = await chatgpt_account(request)
        if not status["logged_in"]:
            raise ApiError(
                "CHATGPT_LOGIN_REQUIRED",
                "Entre com sua conta do ChatGPT antes de usar este provedor.",
                422,
            )
    store = agent_store(request)
    current = await store.settings()
    stage_edits = {}
    stages = dict(current["stages"])
    if body.stages is not None:
        for stage, selected in body.stages.items():
            if selected is None:
                stages.pop(stage, None)
                stage_edits[stage] = None
                continue
            stage_choice = selected.model_dump()
            if stage_choice["model"] is not None:
                stage_choice["model"] = stage_choice["model"].strip()
                if not stage_choice["model"]:
                    raise ApiError(
                        "INVALID_PARAMETERS", "Informe um nome de modelo.", 422
                    )
            if stage_choice["provider"] != CHATGPT["id"]:
                stage_choice["effort"] = None  # raciocínio só existe no ChatGPT
            if stage_choice != stages.get(stage):
                stages[stage] = stage_choice
                stage_edits[stage] = stage_choice
    merged = {**current, **changes}
    await validate_stages(request, stages, [k for k in stage_edits if stage_edits[k]])
    if any(
        changes.get(k)
        for k in ("chatgpt_model", "chatgpt_vision_model", "chatgpt_effort")
    ):
        await validate_chatgpt_choice(request, merged)
    if merged["auto_delay_min"] > merged["auto_delay_max"]:
        raise ApiError(
            "INVALID_PARAMETERS", "A espera mínima passa da espera máxima.", 422
        )
    return effective(request, await store.update(changes, stage_edits=stage_edits))


@router.get("/models", response_model=list[LocalModel], summary="Modelos do Ollama")
async def models(request: Request):
    """Modelos instalados no Ollama local, com suporte a visão e ferramentas."""
    host = request.app.state.settings.ollama_host
    try:
        async with ollama_client(host) as http:
            tags = (await http.get("/api/tags")).raise_for_status().json()
            result = []
            for item in tags.get("models", []):
                show = (
                    await http.post("/api/show", json={"model": item["name"]})
                ).json()
                capabilities = show.get("capabilities") or []
                result.append(
                    {
                        "name": item["name"],
                        "size_gb": round(item.get("size", 0) / 1e9, 1),
                        "parameters": (item.get("details") or {}).get("parameter_size"),
                        "vision": "vision" in capabilities,
                        "tools": "tools" in capabilities,
                    }
                )
    except (httpx.HTTPError, ValueError):
        raise ApiError(
            "OLLAMA_UNAVAILABLE",
            "Não foi possível consultar o Ollama. Confira se ele está rodando.",
            503,
        ) from None
    return sorted(result, key=lambda m: m["name"])


@router.get("/answers", response_model=AuthorizedAnswers)
async def list_answers(request: Request):
    return {"items": await agent_store(request).authorized_answers()}


@router.put("/answers", response_model=AuthorizedAnswers)
async def save_answers(request: Request, body: AuthorizedAnswers):
    items = [item.model_dump() for item in body.items]
    if len({item["id"] for item in items}) != len(items):
        raise ApiError(
            "DUPLICATE_ANSWER", "Cada orientação precisa de um ID único.", 422
        )
    await agent_store(request).save_authorized_answers(items)
    return body


class PhotoItem(BaseModel):
    id: str
    file: str
    description: str
    tags: list[str] = Field(default_factory=list)
    enabled: bool
    analyzed_by: str | None = None
    analyzed_at: int | None = None
    missing: bool = False


class PhotoLibraryView(BaseModel):
    folder: str | None
    items: list[PhotoItem]
    pending: list[str] = Field(
        default_factory=list, description="Arquivos sem análise ou alterados."
    )


class PhotoEdit(BaseModel):
    description: str | None = Field(default=None, min_length=1, max_length=1000)
    tags: list[str] | None = Field(default=None, max_length=20)
    enabled: bool | None = None


@router.get("/photos", response_model=PhotoLibraryView, summary="Fotos autorizadas")
async def list_photos(request: Request):
    """Catálogo da pasta de fotos (``photos.json``) e arquivos ainda sem análise."""
    return request.app.state.photos.status()


@router.get("/photos/{photo_id}/image", summary="Imagem de uma foto autorizada")
async def photo_image(
    request: Request, photo_id: str = PathParam(pattern=PHOTO_ID)
):
    try:
        data, content_type, _ = request.app.state.photos.read(
            photo_id, require_enabled=False
        )
    except LibraryError as error:
        raise ApiError(error.code, str(error), 404) from None
    return Response(
        data, media_type=content_type, headers={"Cache-Control": "private, max-age=60"}
    )


@router.patch("/photos/{photo_id}", response_model=PhotoLibraryView)
async def edit_photo(
    request: Request, body: PhotoEdit, photo_id: str = PathParam(pattern=PHOTO_ID)
):
    """Ajusta descrição, etiquetas ou se a foto pode ser enviada."""
    library = request.app.state.photos
    items = library.items()
    item = next((i for i in items if i["id"] == photo_id), None)
    if item is None:
        raise ApiError("PHOTO_NOT_FOUND", "Foto fora do catálogo.", 404)
    item.update(body.model_dump(exclude_none=True))
    try:
        library.save(items)
    except (LibraryError, ValueError):
        raise ApiError("INVALID_PARAMETERS", "Não foi possível salvar a foto.", 422)
    return library.status()


@router.get("/prompts", response_model=list[PromptItem], summary="Prompts do agente")
async def list_prompts(request: Request):
    overrides = await agent_store(request).prompt_overrides()
    editable, defaults = catalog()
    return [
        {
            "key": key,
            "title": title,
            "description": description,
            "group": group,
            "text": overrides.get(key, defaults[key]),
            "default": defaults[key],
            "edited": key in overrides,
        }
        for key, (title, description, group) in editable.items()
    ]


def known_prompt(key: str) -> None:
    if key not in catalog()[0]:
        raise ApiError("PROMPT_NOT_FOUND", "Prompt desconhecido.", 404)


@router.put("/prompts/{key}", response_model=Done, summary="Editar um prompt")
async def edit_prompt(request: Request, key: str, body: PromptEdit):
    """Análises e personas afetadas são refeitas na próxima mensagem de cada pessoa."""
    known_prompt(key)
    await agent_store(request).set_prompt(key, body.text)
    return Done()


@router.delete("/prompts/{key}", response_model=Done, summary="Restaurar o padrão")
async def reset_prompt(request: Request, key: str):
    known_prompt(key)
    await agent_store(request).reset_prompt(key)
    return Done()


@router.get("/people", response_model=list[PersonSummary], summary="Pessoas analisadas")
async def people(request: Request, order: Literal["recent", "score"] = "recent"):
    """``order=score``: maior compatibilidade (juiz) primeiro."""
    items = await agent_store(request).people()
    if order == "score":
        # Sem nota vai para o fim; o sort é estável (mantém o mais recente antes).
        items.sort(key=lambda p: (p.get("score") is None, -(p.get("score") or 0)))
    return items


@router.get(
    "/people/{person_id}", response_model=PersonDetail, summary="Análise e persona"
)
async def person(request: Request, person_id: str):
    detail = await agent_store(request).person(person_id)
    if not detail:
        raise ApiError("PERSON_NOT_ANALYZED", "Esta pessoa não foi analisada.", 404)
    return detail


@router.delete("/people/{person_id}", response_model=Done, summary="Apagar análise")
async def forget(request: Request, person_id: str):
    """A próxima mensagem dessa pessoa refaz a análise e a persona do zero."""
    if not await agent_store(request).forget_person(person_id):
        raise ApiError("PERSON_NOT_ANALYZED", "Esta pessoa não foi analisada.", 404)
    return Done()


# ChatGPT pelo Codex CLI ------------------------------------------------------


class ChatGptLogin(BaseModel):
    state: Literal["idle", "pending", "success", "failed", "cancelled"] = "idle"
    auth_url: str | None = None
    error: str | None = None


class ChatGptStatus(BaseModel):
    installed: bool
    logged_in: bool = False
    auth_type: str | None = None
    plan: str | None = None
    email: str | None = None
    login: ChatGptLogin = Field(default_factory=ChatGptLogin)


class ChatGptModel(BaseModel):
    id: str
    label: str
    default: bool = False
    vision: bool = False
    efforts: list[str] = Field(default_factory=list)
    default_effort: str | None = None


def login_state(request: Request) -> dict:
    state = getattr(request.app.state, "chatgpt_login", None)
    if state is None:
        state = {"state": "idle"}
        request.app.state.chatgpt_login = state
    return state


async def chatgpt_account(request: Request) -> dict:
    if codex_binary() is None:
        return {"installed": False, "logged_in": False}
    try:
        async with codex_server(request) as server:
            account = await server.account()
    except CodexError as error:
        raise codex_failure(error) from None
    return {"installed": True, **account, "email": masked(account.get("email"))}


async def chatgpt_catalog(request: Request) -> dict[str, dict]:
    try:
        async with codex_server(request) as server:
            return {model["id"]: model for model in await server.models()}
    except CodexError as error:
        raise codex_failure(error) from None


STAGE_LABEL = {
    "analysis": "análise de perfis",
    "judge": "juiz",
    "persona": "estratégia",
    "reader": "leitor",
    "draft": "respostas",
    "images": "fotos",
}


async def validate_stages(request: Request, stages: dict, changed: list[str]) -> None:
    """Confere só as etapas alteradas agora (as outras já foram validadas)."""
    if not changed:
        return
    available = {p["id"] for p in providers() if p["available"]}
    chatgpt = []
    for stage in changed:
        stage_choice = stages[stage]
        if stage_choice["provider"] not in available:
            raise ApiError(
                "PROVIDER_UNAVAILABLE",
                f"O provedor escolhido para {STAGE_LABEL[stage]} não está disponível.",
                422,
            )
        if stage_choice["provider"] == CHATGPT["id"]:
            chatgpt.append(stage)
    if not chatgpt:
        return
    if not (await chatgpt_account(request))["logged_in"]:
        raise ApiError(
            "CHATGPT_LOGIN_REQUIRED",
            "Entre com sua conta do ChatGPT antes de usar este provedor.",
            422,
        )
    catalog = await chatgpt_catalog(request)
    default = next((m for m in catalog.values() if m["default"]), None)
    for stage in chatgpt:
        stage_choice = stages[stage]
        label = STAGE_LABEL[stage]
        model = catalog.get(stage_choice["model"]) if stage_choice["model"] else default
        if stage_choice["model"] and model is None:
            raise ApiError(
                "INVALID_PARAMETERS", f"Modelo do ChatGPT desconhecido em {label}.", 422
            )
        if stage in VISION_STAGES and model and not model.get("vision"):
            raise ApiError(
                "INVALID_PARAMETERS",
                f"A etapa {label} recebe fotos: escolha um modelo com visão.",
                422,
            )
        effort = stage_choice["effort"]
        if effort and model and model["efforts"] and effort not in model["efforts"]:
            raise ApiError(
                "INVALID_PARAMETERS",
                f"O modelo {model['label']} não aceita o raciocínio “{effort}”.",
                422,
            )


async def validate_chatgpt_choice(request: Request, merged: dict) -> None:
    catalog = await chatgpt_catalog(request)
    model_id = merged.get("chatgpt_model")
    model = (
        catalog.get(model_id)
        if model_id
        else next((m for m in catalog.values() if m["default"]), None)
    )
    if model_id and model is None:
        raise ApiError("INVALID_PARAMETERS", "Modelo do ChatGPT desconhecido.", 422)
    vision_id = merged.get("chatgpt_vision_model")
    if vision_id and not (catalog.get(vision_id) or {}).get("vision"):
        raise ApiError(
            "INVALID_PARAMETERS", "O modelo de visão precisa aceitar imagens.", 422
        )
    effort = merged.get("chatgpt_effort")
    if effort and model and model["efforts"] and effort not in model["efforts"]:
        raise ApiError(
            "INVALID_PARAMETERS",
            f"O modelo {model['label']} não aceita o raciocínio “{effort}”.",
            422,
        )


@router.get("/chatgpt", response_model=ChatGptStatus, summary="Conta ChatGPT do agente")
async def chatgpt_status(request: Request):
    """Conta usada pelo provedor ChatGPT (CODEX_HOME próprio do agente)."""
    state = login_state(request)
    status = await chatgpt_account(request)
    return {
        **status,
        "login": {k: state.get(k) for k in ("state", "auth_url", "error")},
    }


async def finish_login(request_state, server: CodexAppServer, login_id: str | None):
    state = request_state.chatgpt_login
    try:
        result = await server.wait_login(login_id, LOGIN_TIMEOUT)
        if result.get("success"):
            state.update({"state": "success", "auth_url": None, "error": None})
        else:
            state.update(
                {"state": "failed", "error": result.get("error") or "Login recusado."}
            )
    except asyncio.TimeoutError:
        await server.login_cancel(login_id or "")
        state.update({"state": "failed", "error": "O login expirou. Tente de novo."})
    except asyncio.CancelledError:
        await server.login_cancel(login_id or "")
        state.update({"state": "cancelled", "auth_url": None})
        raise
    except CodexError as error:
        state.update({"state": "failed", "error": error.message})
    finally:
        state.pop("task", None)
        await server.close()


@router.post(
    "/chatgpt/login", response_model=ChatGptLogin, summary="Entrar com o ChatGPT"
)
async def chatgpt_login(request: Request):
    """Abre o login do ChatGPT (OAuth no navegador) pelo Codex CLI.

    Devolve a URL para abrir no navegador. O app-server fica escutando o retorno
    do OAuth até concluir ou expirar (10 min); o estado sai em GET /chatgpt.
    """
    state = login_state(request)
    if state.get("state") == "pending" and state.get("task"):
        return state
    server = codex_server(request)
    try:
        await server.start()
        started = await server.login_start()
    except CodexError as error:
        await server.close()
        raise codex_failure(error) from None
    state.clear()
    state.update(
        {
            "state": "pending",
            "auth_url": started["auth_url"],
            "error": None,
            "started_at": time.time(),
        }
    )
    state["task"] = asyncio.create_task(
        finish_login(request.app.state, server, started.get("login_id"))
    )
    return state


@router.delete(
    "/chatgpt/login", response_model=ChatGptLogin, summary="Cancelar o login"
)
async def chatgpt_login_cancel(request: Request):
    state = login_state(request)
    task = state.get("task")
    if task:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
    if state.get("state") == "pending":
        state.update({"state": "cancelled", "auth_url": None})
    return state


@router.post("/chatgpt/logout", response_model=Done, summary="Sair do ChatGPT")
async def chatgpt_logout(request: Request):
    """Remove o login do agente (não afeta o Codex pessoal) e volta ao Ollama."""
    try:
        async with codex_server(request) as server:
            await server.logout()
    except CodexError as error:
        raise codex_failure(error) from None
    login_state(request).update({"state": "idle", "auth_url": None, "error": None})
    store = agent_store(request)
    current = await store.settings()
    changes: dict = {}
    if current["provider"] == CHATGPT["id"]:
        changes["provider"] = OLLAMA["id"]
    # Etapas no ChatGPT voltam ao padrão (que agora é o Ollama).
    stage_edits = {
        stage: None
        for stage, choice in current["stages"].items()
        if choice.get("provider") == CHATGPT["id"]
    }
    if changes or stage_edits:
        await store.update(changes, stage_edits=stage_edits)
    return Done()


@router.get(
    "/chatgpt/models",
    response_model=list[ChatGptModel],
    summary="Modelos do ChatGPT",
)
async def chatgpt_models(request: Request):
    """Modelos que o plano libera no Codex, com níveis de raciocínio e visão."""
    try:
        async with codex_server(request) as server:
            return await server.models()
    except CodexError as error:
        raise codex_failure(error) from None


# Laboratório: regerar com o modelo atual e comparar versões ----------------


class Version(BaseModel):
    answers_version: str | None = None
    authorized_answers: list[dict[str, str]] = Field(default_factory=list)
    photos: list[dict[str, str]] = Field(default_factory=list)
    version_id: str
    kind: Literal["draft", "preview"]
    provider: str | None = None
    model: str | None = None
    vision_model: str | None = None
    effort: str | None = None
    # Provedor/modelo/raciocínio de cada etapa (versões antigas não têm).
    stages: dict[str, dict] | None = None
    text: str | None = None
    flag: str | None = None
    reason: str | None = None
    persona: str | None = None
    approach: str | None = None
    voice: str | None = None
    mode: str | None = None
    mode_reason: str | None = None
    why: str | None = None
    created_at: int
    duration_ms: int | None = None
    request_id: str | None = None
    error: str | None = None
    # Regeração: o que foi refeito e para onde foi (prévia ou rascunho).
    scope: str | None = None
    target: str | None = None


Scope = Literal[tuple(SCOPES)]  # type: ignore[valid-type]
Target = Literal[TARGETS]  # type: ignore[valid-type]


class RegenRequest(BaseModel):
    request_id: str
    person_id: str
    fresh: bool
    scope: str | None = None
    target: str = "preview"
    state: Literal["queued", "running"]
    requested_at: int


class RegenEdit(BaseModel):
    person_ids: list[str] = Field(min_length=1, max_length=50)
    # Compatível com o pedido antigo: fresh = scope "all".
    fresh: bool = False
    scope: Scope | None = None
    target: Target = "preview"


def lab_store(request: Request) -> LabStore:
    agent_store(request)  # mesmo requisito de Redis
    return LabStore(request.app.state.drafts.redis)


@router.get("/regenerate", response_model=list[RegenRequest], summary="Prévias na fila")
async def regen_pending(request: Request):
    return await lab_store(request).pending()


@router.post(
    "/regenerate",
    response_model=list[RegenRequest],
    summary="Regerar com o modelo atual",
)
async def regenerate(request: Request, body: RegenEdit):
    """Pede ao agente uma regeração por pessoa, com o provedor/modelo atuais.

    ``scope`` diz o que refazer: ``draft`` (só a resposta, com a última leitura
    da conversa), ``reading`` (relê a conversa do zero), ``judge``, ``persona``,
    ``analysis`` (análise do perfil, juiz e estratégia) ou ``all`` (tudo, inclusive
    o que ela já contou). ``fresh`` equivale a ``all``.

    ``target``: ``preview`` fica só no histórico de versões (nunca vira rascunho
    nem é enviada); ``draft`` vira o novo rascunho pendente, substituindo o
    anterior, e sempre espera aprovação, mesmo no modo automático. Usa as
    mensagens do último rascunho da pessoa. Consome o modelo (no ChatGPT, o
    limite do plano).
    """
    store, lab = agent_store(request), lab_store(request)
    known = {person["person_id"] for person in await store.people()}
    unknown = [pid for pid in body.person_ids if pid not in known]
    if unknown:
        raise ApiError(
            "PERSON_NOT_ANALYZED",
            "Só dá para regerar pessoas que o agente já analisou.",
            404,
        )
    queued = []
    try:
        for person_id in dict.fromkeys(body.person_ids):
            queued.append(
                await lab.request(
                    person_id, body.fresh, now_ms(), body.scope, body.target
                )
            )
    except OverflowError:
        raise ApiError(
            "REGEN_QUEUE_FULL", "A fila de prévias está cheia. Aguarde o agente.", 429
        ) from None
    return queued


@router.delete(
    "/regenerate/{request_id}", response_model=Done, summary="Cancelar uma prévia"
)
async def regen_cancel(request: Request, request_id: str):
    if not await lab_store(request).cancel(request_id):
        raise ApiError("NOT_FOUND", "Pedido não encontrado ou já em andamento.", 404)
    return Done()


@router.get(
    "/people/{person_id}/versions",
    response_model=list[Version],
    summary="Versões geradas para a pessoa",
)
async def versions(request: Request, person_id: str):
    """Rascunhos e prévias mais recentes primeiro (até 30), com o modelo usado."""
    return await lab_store(request).versions(person_id)


@router.delete(
    "/people/{person_id}/versions", response_model=Done, summary="Limpar versões"
)
async def clear_versions(request: Request, person_id: str):
    await lab_store(request).clear_versions(person_id)
    return Done()


# Atividade: o que o agente está fazendo e o que está na fila ------------------


class ActivityTask(BaseModel):
    kind: Literal["job", "preview", "decision"]
    person_id: str
    name: str | None = None
    stage: str | None = None
    stage_label: str | None = None
    started_at: int
    stage_at: int | None = None
    messages: int | None = None
    attempt: int | None = None
    action: str | None = None
    fresh: bool | None = None
    scope: str | None = None
    target: str | None = None
    outcome: str | None = None
    detail: str | None = None
    finished_at: int | None = None
    duration_ms: int | None = None


class AgentPresence(BaseModel):
    online: bool
    heartbeat_at: int | None = None
    started_at: int | None = None
    provider: str | None = None
    model: str | None = None
    review_mode: str | None = None


class QueuedItem(BaseModel):
    kind: Literal["job", "preview"]
    person_id: str
    name: str | None = None
    messages: int | None = None
    state: Literal["waiting", "ready", "processing", "queued", "running"]
    ready_at: int | None = None
    attempts: int | None = None
    fresh: bool | None = None
    scope: str | None = None
    target: str | None = None


class Activity(BaseModel):
    agent: AgentPresence
    current: ActivityTask | None = None
    queue: list[QueuedItem]
    sweep: dict
    drafts_pending: int
    recent: list[ActivityTask]
    stages: dict[str, str]


@router.get("/activity", response_model=Activity, summary="Atividade do agente")
async def activity(request: Request):
    """O que o agente está fazendo, a fila (conversas e prévias), a varredura e as
    últimas tarefas. Não acessa o Badoo; o frontend consulta com frequência."""
    store = agent_store(request)
    redis = request.app.state.drafts.redis
    tracker = ActivityStore(redis)
    state, recent = await tracker.read(), await tracker.recent()
    now = now_ms()
    beat = state.get("heartbeat_at")
    online = bool(beat and now - beat < ONLINE_MS)
    current = state.get("current") if online else None

    names = {p["person_id"]: p.get("name") for p in await store.people()}
    snapshot = await request.app.state.inbox.snapshot()
    queue = [
        {
            "kind": "job",
            "person_id": job["person_id"],
            "name": job.get("name") or names.get(job["person_id"]),
            "messages": job["messages"],
            "state": "processing",
            "attempts": job.get("attempts"),
        }
        for job in snapshot["processing"]
        if not current or current.get("person_id") != job["person_id"]
    ]
    for job in snapshot["pending"]:
        queue.append(
            {
                "kind": "job",
                "person_id": job["person_id"],
                "name": job.get("name") or names.get(job["person_id"]),
                "messages": job["messages"],
                "state": "ready" if job["ready_at"] <= now else "waiting",
                "ready_at": job["ready_at"],
                "attempts": job.get("attempts"),
            }
        )
    for item in await LabStore(redis).pending():
        if item["state"] == "running" and current and current.get("kind") == "preview":
            continue
        queue.append(
            {
                "kind": "preview",
                "person_id": item["person_id"],
                "name": names.get(item["person_id"]),
                "state": item["state"],
                "fresh": item.get("fresh"),
                "scope": item.get("scope"),
                "target": item.get("target"),
            }
        )
    return {
        "agent": {
            "online": online,
            "heartbeat_at": beat,
            "started_at": state.get("started_at"),
            "provider": state.get("provider"),
            "model": state.get("model"),
            "review_mode": state.get("review_mode"),
        },
        "current": current,
        "queue": queue,
        "sweep": request.app.state.sweeper.status(),
        "drafts_pending": len(await request.app.state.drafts.pending()),
        "recent": recent,
        "stages": ACTIVITY_STAGES,
    }
