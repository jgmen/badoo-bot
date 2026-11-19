"""Rotas da fila para o agente (outro processo) consumir um job por vez."""

from typing import Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field

from ..errors import ApiError
from ..security import require_operator
from .queue import now_ms

router = APIRouter(
    prefix="/api/v1/inbox",
    tags=["Fila de conversas"],
    dependencies=[Depends(require_operator)],
)


class InboxMessage(BaseModel):
    id: str
    text: str | None = None
    created_at: int | None = None
    kind: int = 1
    image_url: str | None = None


class InboxJob(BaseModel):
    person_id: str
    name: str | None = None
    messages: list[InboxMessage]
    first_seen: int
    updated_at: int
    attempts: int
    claim_id: str
    claimed_at: int


class JobSummary(BaseModel):
    person_id: str
    name: str | None = None
    messages: int
    first_seen: int
    updated_at: int
    attempts: int
    ready_at: int | None = None
    lease_until: int | None = None


class WatcherStatus(BaseModel):
    state: Literal["disabled", "stopped", "running", "backoff", "paused"]
    last_poll_at: int | None = None
    last_error: str | None = None
    polls: int = 0
    enqueued: int = 0


class SweepStatus(BaseModel):
    state: Literal["idle", "running", "done", "stopped", "cancelled", "failed"]
    matches: bool | None = None
    unanswered: bool | None = None
    limit: int | None = None
    started_at: int | None = None
    finished_at: int | None = None
    checked: int = 0
    openers: int = 0
    replies: int = 0
    skipped: int = 0
    errors: int = 0
    error: str | None = None


class SweepRequest(BaseModel):
    matches: bool = True
    unanswered: bool = True
    limit: int = Field(default=60, ge=1, le=200)


class InboxStatus(BaseModel):
    backend: Literal["redis", "memory"]
    watcher: WatcherStatus
    sweep: SweepStatus = Field(default_factory=lambda: SweepStatus(state="idle"))
    pending: list[JobSummary]
    processing: list[JobSummary]


class ClaimRef(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    claim_id: str = Field(min_length=1, max_length=64)


class Release(ClaimRef):
    retry_in: int = Field(default=0, ge=0, le=86400)


class Priority(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    score: float = Field(ge=0, le=10)


class Done(BaseModel):
    ok: Literal[True] = True


def stale_claim() -> ApiError:
    return ApiError(
        "CLAIM_NOT_FOUND",
        "Este job não pertence mais a este claim (lease vencido ou já confirmado).",
        409,
    )


@router.get("", response_model=InboxStatus, summary="Estado do watcher e da fila")
async def inbox_status(request: Request):
    """Não acessa o Badoo. Lista os jobs pendentes e em processamento."""
    watcher = request.app.state.watcher
    return {
        "backend": request.app.state.inbox.backend,
        "sweep": request.app.state.sweeper.status(),
        "watcher": watcher.status() if watcher else {"state": "disabled"},
        **await request.app.state.inbox.snapshot(),
    }


@router.post(
    "/claim",
    response_model=InboxJob,
    responses={204: {"description": "Nenhum job pronto."}},
    summary="Pegar o próximo job pronto",
)
async def claim(request: Request):
    """Entrega uma conversa por vez, com lease de INBOX_LEASE_SECONDS.

    Responda dentro do lease e confirme com /ack, ou devolva com /release.
    Lease vencido devolve o job à fila automaticamente.
    """
    job = await request.app.state.inbox.claim(now_ms())
    if not job:
        return Response(status_code=204)
    return job


@router.post("/ack", response_model=Done, summary="Confirmar job processado")
async def ack(request: Request, body: ClaimRef):
    if not await request.app.state.inbox.ack(body.person_id, body.claim_id):
        raise stale_claim()
    return Done()


@router.post("/release", response_model=Done, summary="Devolver job à fila")
async def release(request: Request, body: Release):
    """Devolve o job (e o que chegou no meio) para depois de retry_in segundos."""
    if not await request.app.state.inbox.release(
        body.person_id, body.claim_id, body.retry_in * 1000, now_ms()
    ):
        raise stale_claim()
    return Done()


@router.post("/sweep", response_model=SweepStatus, summary="Varrer matches e conversas")
async def sweep(request: Request, body: SweepRequest | None = None):
    """Enfileira matches sem conversa (o agente abre) e conversas em que a última
    fala é da pessoa, mesmo as já enfileiradas antes. Roda em segundo plano, uma
    chamada de histórico por pessoa no ritmo do cliente; o progresso sai em
    GET /inbox (``sweep``). Nada é enviado: o agente só gera rascunhos."""
    body = body or SweepRequest()
    return request.app.state.sweeper.start(body.matches, body.unanswered, body.limit)


@router.post("/priority", response_model=Done, summary="Prioridade da pessoa")
async def priority(request: Request, body: Priority):
    """Nota do juiz do agente (0 a 10). Entre os jobs prontos, o claim entrega
    primeiro quem tem a maior; quem não tem nota vale 5."""
    await request.app.state.inbox.set_priority(body.person_id, body.score)
    return Done()


# Rascunhos do agente ---------------------------------------------------------

drafts_router = APIRouter(
    prefix="/api/v1/drafts",
    tags=["Rascunhos do agente"],
    dependencies=[Depends(require_operator)],
)


class DraftMessage(BaseModel):
    id: str
    text: str | None = None
    image_url: str | None = None
    image_description: str | None = None


class UsedAnswer(BaseModel):
    id: str
    title: str


class DraftPhoto(BaseModel):
    id: str
    description: str


class Draft(BaseModel):
    authorized_answers: list[UsedAnswer] = Field(default_factory=list)
    photos: list[DraftPhoto] = Field(default_factory=list)
    draft_id: str
    person_id: str
    name: str | None = None
    text: str = ""
    flag: Literal["ok", "attention", "skip"] = "ok"
    reason: str | None = None
    incoming: list[DraftMessage] = Field(default_factory=list)
    persona: str | None = None
    # Modo do redator (roteador), o porquê da resposta e as leituras dos agentes.
    mode: str | None = None
    mode_reason: str | None = None
    why: str | None = None
    judge: dict | None = None
    conversation: dict | None = None
    previous_texts: list[str] = Field(default_factory=list)
    created_at: int
    status: Literal[
        "pending", "sending", "approved", "rejected", "sent", "superseded", "failed"
    ]
    detail: str | None = None


class Replace(BaseModel):
    version_id: str | None = Field(default=None, max_length=64)
    person_id: str = Field(min_length=1, max_length=512)
    draft_id: str = Field(min_length=1, max_length=64)
    text: str = Field(min_length=1, max_length=1000)
    why: str | None = Field(default=None, max_length=500)
    mode: str | None = Field(default=None, max_length=40)


class Decision(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    draft_id: str = Field(min_length=1, max_length=64)
    action: Literal["approve", "edit", "reject"]
    text: str | None = Field(default=None, min_length=1, max_length=1000)
    # Fotos anexadas que vão junto; None = todas as do rascunho.
    photos: list[str] | None = Field(default=None, max_length=10)


def draft_store(request: Request):
    store = request.app.state.drafts
    if store is None:
        raise ApiError(
            "AGENT_REQUIRES_REDIS",
            "Os rascunhos do agente exigem REDIS_URL configurado no backend.",
            503,
        )
    return store


@drafts_router.get("", response_model=list[Draft], summary="Rascunhos pendentes")
async def list_drafts(request: Request):
    """Não acessa o Badoo. Um rascunho por pessoa, do mais antigo ao mais novo."""
    return await draft_store(request).pending()


@drafts_router.get("/recent", response_model=list[Draft], summary="Últimos rascunhos")
async def recent_drafts(request: Request):
    """Último rascunho de cada pessoa, com o resultado (enviado, rejeitado...)."""
    return await draft_store(request).recent()


@drafts_router.post("/decide", response_model=Draft, summary="Aprovar/editar/rejeitar")
async def decide(request: Request, body: Decision):
    """Aprovar envia o texto do rascunho; editar envia `text`; rejeitar descarta.

    O envio é feito pelo agente ao consumir a decisão, com o mesmo ritmo das
    outras chamadas. Se a conversa já tiver resposta mais nova, ele não envia.
    """
    if body.action == "edit" and not body.text:
        raise ApiError("INVALID_PARAMETERS", "Editar exige o texto final.", 422)
    draft = await draft_store(request).decide(
        body.person_id, body.draft_id, body.action, body.text, now_ms(), body.photos
    )
    if not draft:
        raise ApiError(
            "DRAFT_NOT_PENDING",
            "Este rascunho não está mais pendente (decidido ou substituído).",
            409,
        )
    return draft


@drafts_router.post("/replace", response_model=Draft, summary="Trocar o texto")
async def replace(request: Request, body: Replace):
    """Põe outro texto (ex.: uma versão do laboratório) no rascunho pendente,
    que continua esperando aprovação. Nada é enviado."""
    changes = {k: v for k, v in (("why", body.why), ("mode", body.mode)) if v}
    if body.version_id:
        from agent.answers import version as answers_version
        from .agent_store import AgentStore
        from .lab import LabStore

        store = draft_store(request)
        versions = await LabStore(store.redis).versions(body.person_id)
        source = next((v for v in versions if v["version_id"] == body.version_id), None)
        if source is None or not source.get("text"):
            raise ApiError("VERSION_NOT_FOUND", "Versão indisponível.", 404)
        current = await AgentStore(store.redis).authorized_answers()
        if source.get("answers_version") != answers_version(current) and (
            current or source.get("authorized_answers")
        ):
            raise ApiError(
                "ANSWERS_CHANGED", "As orientações mudaram; gere outra versão.", 409
            )
        body.text = source["text"]
        changes.update(
            {
                "authorized_answers": source.get("authorized_answers") or [],
                "photos": source.get("photos") or [],
                "answers_version": source.get("answers_version"),
                "flag": source.get("flag") or "attention",
                "reason": source.get("reason"),
            }
        )
    draft = await draft_store(request).replace_text(
        body.person_id, body.draft_id, body.text, changes
    )
    if not draft:
        raise ApiError(
            "DRAFT_NOT_PENDING",
            "Este rascunho não está mais pendente (decidido ou substituído).",
            409,
        )
    return draft
