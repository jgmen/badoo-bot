"""Grafo de uma conversa: contexto → persona → imagens → rascunho → aprovação → envio.

Uma execução (thread) por job da fila. O nó ``review`` pausa com ``interrupt``
até o operador decidir; o checkpoint em SQLite permite retomar depois de
reinícios. No modo automático (configurado no frontend), rascunhos sem ⚠ são
enviados depois de uma espera aleatória, respeitando um limite por hora.
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, TypedDict
from zoneinfo import ZoneInfo

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from . import prompts
from .api import ApiError
from .persona import Profiler, bullet, patterns, profile_text, traits

log = logging.getLogger("agent.graph")
WEEKDAYS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
FLAG = re.compile(r"^\s*\[(ATEN[CÇ][AÃ]O|SEM_RESPOSTA)\s*:?\s*([^\]]*)\]\s*", re.I)
# Horário que o histórico põe nas falas; o modelo às vezes o imita na resposta.
STAMP = re.compile(r"^\s*\[\d{2}/\d{2} \d{2}:\d{2}\]\s*")
ME_TTL = 3600
QUOTE_MAX = 200


class State(TypedDict, total=False):
    person_id: str
    name: str | None
    job: dict
    draft_id: str
    thread_id: str
    created_at: int
    me: dict
    profile: dict
    history: list[dict]
    owner: dict
    owner_fp: str
    person: dict
    person_fp: str
    persona: dict
    images: dict[str, str]
    text: str
    flag: str
    reason: str | None
    decision: dict
    outcome: str
    auto: bool
    request_id: str


@dataclass
class Deps:
    api: Any
    llm: Any
    profiler: Profiler
    drafts: Any
    redis: Any
    settings: Any
    now_ms: Any
    agent_store: Any = None
    # Configuração do frontend (AgentStore.settings), relida a cada job.
    runtime: dict = field(default_factory=dict)
    sleep: Any = asyncio.sleep
    # Provedores disponíveis por id (AgentStore.settings["provider"]).
    llms: dict = field(default_factory=dict)
    # Laboratório: histórico de versões geradas (LabStore). None desativa.
    lab: Any = None
    # Modelo por etapa (agent.stages), montado pelo worker a cada job.
    stages: dict = field(default_factory=dict)

    def llm_for(self, stage: str) -> Any:
        return self.stages.get(stage) or self.llm


def parse_draft(raw: str) -> tuple[str, str, str | None]:
    """Separa o prefixo [ATENCAO: ...]/[SEM_RESPOSTA: ...] do texto."""
    flag, reason = "ok", None
    raw = STAMP.sub("", raw or "", count=1)
    match = FLAG.match(raw)
    if match:
        flag = "skip" if match.group(1).upper() == "SEM_RESPOSTA" else "attention"
        reason = match.group(2).strip() or None
        raw = raw[match.end() :]
    text = raw.strip().strip('"“”').strip()
    if flag == "skip":
        text = ""
    return text[:1000], flag, reason


def line_for(message: dict, images: dict[str, str]) -> str:
    parts = []
    if message.get("text"):
        parts.append(message["text"])
    if message.get("image_url"):
        description = images.get(message["id"])
        parts.append(
            f"[foto enviada: {description}]" if description else "[foto que não abriu]"
        )
    return " ".join(parts) or "[mensagem sem texto]"


def stamp(message: dict, zone: ZoneInfo | None) -> str:
    created = message.get("created_at")
    if not created or zone is None:
        return ""
    return f"[{datetime.fromtimestamp(created, zone):%d/%m %H:%M}] "


def visible(history: list[dict]) -> list[dict]:
    return [m for m in history if not m.get("system") and not m.get("deleted")]


def quote(message: dict, images: dict[str, str]) -> str:
    text = line_for(message, images)
    if len(text) > QUOTE_MAX:
        text = text[: QUOTE_MAX - 1] + "…"
    return f'- "{text}"'


def current_turn(state: State, me_name: str, name: str) -> str:
    """Âncora de autoria: sua última fala e o que a pessoa disse depois.

    Evita o modelo atribuir à pessoa algo que o próprio dono disse (ex.: o dono
    conta "nunca namorei" e o rascunho responde "também nunca namorei").
    """
    images = state.get("images") or {}
    messages = visible(state["history"])
    own = [i for i, m in enumerate(messages) if m["own"]]
    theirs_after = messages[own[-1] + 1 :] if own else messages
    lines = ["PONTO ATUAL DA CONVERSA (confira antes de escrever)"]
    if own:
        start = own[-1]
        while start > 0 and messages[start - 1]["own"]:
            start -= 1
        lines.append(f"Sua última fala (VOCÊ, {me_name}, escreveu isto):")
        lines += [quote(m, images) for m in messages[start : own[-1] + 1]]
    else:
        lines.append(f"Você ainda não escreveu nada; {name} abriu a conversa.")
    if theirs_after:
        lines.append(f"Depois disso, {name} escreveu (é a isto que você responde):")
        lines += [quote(m, images) for m in theirs_after]
    else:
        lines.append(
            f"{name} ainda não respondeu sua última fala: não repita o que você "
            "já disse."
        )
    if own:
        lines.append(
            f"O que está na sua fala foi dito por você, não por {name}: não "
            "responda a isso como se fosse dela nem diga \"também\" sobre isso."
        )
    return "\n".join(lines)


def system_prompt(state: State, rules: str = prompts.DRAFT_RULES) -> str:
    owner, person, persona = state["owner"], state["person"], state["persona"]
    me_name = state["me"].get("name") or "o dono da conta"
    name = state.get("name") or state["profile"].get("name") or "a pessoa"
    return f"""\
Você escreve as mensagens de {me_name}, o dono da conta, numa conversa com {name}.

SOBRE {me_name.upper()} (use só estes fatos)
{owner['resumo']}
Fatos:
{bullet(owner['fatos'])}
Interesses (opcionais; só cite com ligação natural com o assunto atual):
{bullet(owner['interesses'])}
Jeito de escrever: {owner['estilo']}

ESTRATÉGIA PROVISÓRIA PELO PERFIL DE {name.upper()} (sem histórico)
Use como apoio. Mensagens atuais, reciprocidade e limites prevalecem sobre ela.
{persona['abordagem']}
Voz: {persona['voz']}
Pontos em comum:
{bullet(persona['pontos_em_comum'])}
Assuntos:
{bullet(persona['assuntos'])}
Limites:
{bullet(persona['limites'])}

SOBRE {name.upper()}
{person['resumo']}
Interesses: {', '.join(person['interesses']) or '(não informado)'}
Busca no app: {person.get('intencao') or 'não informado'}
Ganchos: {', '.join(person['ganchos']) or '(nenhum)'}
Evitar: {', '.join(person['evitar']) or '(nada)'}
Estilo de vida (pelas fotos): {'; '.join(patterns(person)) or '(sem leitura)'}
Traços (hipóteses): {'; '.join(traits(person)) or '(sem leitura confiável)'}
Humor: {person.get('humor') or 'não evidente'}
O que engaja: {', '.join(person.get('o_que_engaja', [])) or '(sem leitura)'}
O que afasta: {', '.join(person.get('o_que_afasta', [])) or '(sem leitura)'}

{rules}

{current_turn(state, me_name, name)}"""


def conversation(state: State, zone: ZoneInfo | None = None) -> list[dict]:
    """Histórico em papéis: assistant = dono, user = pessoa (com horário)."""
    images = state.get("images") or {}
    messages = []
    for message in visible(state["history"]):
        role = "assistant" if message["own"] else "user"
        content = stamp(message, zone) + line_for(message, images)
        if messages and messages[-1]["role"] == role:
            messages[-1]["content"] += "\n" + content
        else:
            messages.append({"role": role, "content": content})
    if not messages or messages[-1]["role"] != "user":
        messages.append(
            {"role": "user", "content": "(sem mensagem nova; puxe assunto)"}
        )
    return messages


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": parameters
            or {"type": "object", "properties": {}, "required": []},
        },
    }
    for name, description, parameters in (
        ("hora_atual", "Data, dia da semana e hora atuais do dono da conta.", None),
        ("localizacao", "Cidade do dono e cidade/distância da pessoa.", None),
        ("perfil_da_pessoa", "Perfil completo da pessoa (bio, signo, hábitos).", None),
        ("meu_perfil", "Perfil completo do dono da conta.", None),
        (
            "ver_foto_da_pessoa",
            "Descreve uma foto do perfil da pessoa (1 = principal).",
            {
                "type": "object",
                "properties": {"numero": {"type": "integer", "minimum": 1}},
                "required": ["numero"],
            },
        ),
    )
]


def describe_llm(deps: Deps, llm: Any) -> dict:
    return {
        "provider": getattr(llm, "provider", None)
        or deps.runtime.get("provider")
        or "ollama",
        "model": getattr(llm, "model", None),
        "effort": getattr(llm, "effort", None),
    }


def generation_info(deps: Deps) -> dict:
    """Provedor, modelos e raciocínio usados (para comparar versões).

    Os campos de topo são os do rascunho; ``stages`` traz cada etapa.
    """
    draft = deps.llm_for("draft")
    return {
        **describe_llm(deps, draft),
        "vision_model": getattr(deps.llm_for("images"), "vision_model", None),
        "stages": {
            stage: describe_llm(deps, deps.llm_for(stage))
            for stage in ("analysis", "persona", "draft", "images")
        },
    }


async def record_version(deps: Deps, state: State, kind: str, **extra) -> None:
    if deps.lab is None:
        return
    await deps.lab.add_version(
        state["person_id"],
        {
            "kind": kind,
            **generation_info(deps),
            "text": state.get("text"),
            "flag": state.get("flag"),
            "reason": state.get("reason"),
            "persona": (state.get("persona") or {}).get("resumo"),
            "approach": (state.get("persona") or {}).get("abordagem"),
            "voice": (state.get("persona") or {}).get("voz"),
            "created_at": deps.now_ms(),
            "duration_ms": deps.now_ms() - state["created_at"],
            "request_id": state.get("request_id"),
            **extra,
        },
    )


def build_graph(deps: Deps, checkpointer: Any, preview: bool = False):
    """Grafo completo, ou ``preview=True``: só gera o rascunho e registra a versão.

    A prévia não publica, não pausa para revisão e não envia nada.
    """
    settings = deps.settings

    async def load_context(state: State) -> dict:
        cached = await deps.redis.get(deps.profiler.prefix + "me")
        if cached:
            me = json.loads(cached)
        else:
            me = await deps.api.me()
            await deps.redis.set(
                deps.profiler.prefix + "me",
                json.dumps(me, ensure_ascii=False),
                ex=ME_TTL,
            )
        profile = await deps.api.profile(state["person_id"])
        history = await deps.api.messages(state["person_id"], settings.history)
        return {"me": me, "profile": profile, "history": history}

    async def build_persona(state: State) -> dict:
        owner, owner_fp = await deps.profiler.owner(state["me"])
        person, person_fp, person_key = await deps.profiler.person(state["profile"])
        persona, persona_key = await deps.profiler.persona(
            state["person_id"], owner, owner_fp, person, person_fp
        )
        if deps.agent_store is not None:
            profile = state["profile"]
            photos = profile.get("photos") or []
            await deps.agent_store.index_person(
                state["person_id"],
                {
                    "name": profile.get("name") or state.get("name"),
                    "photo_url": photos[0]["url"] if photos else None,
                    "analysis_key": person_key,
                    "persona_key": persona_key,
                    "summary": persona.get("resumo"),
                    "model": getattr(deps.llm_for("persona"), "model", None),
                    "updated_at": deps.now_ms(),
                },
            )
        return {
            "owner": owner,
            "owner_fp": owner_fp,
            "person": person,
            "person_fp": person_fp,
            "persona": persona,
        }

    async def describe_images(state: State) -> dict:
        images = {}
        recent = [m for m in state["history"][-10:] if not m["own"]]
        for message in recent:
            if message.get("image_url") and not message.get("deleted"):
                description = await deps.profiler.describe(
                    f"msg:{message['id']}", message["image_url"], "IMAGE_SYSTEM"
                )
                if description:
                    images[message["id"]] = description
        return {"images": images}

    async def write_draft(state: State) -> dict:
        me, profile = state["me"], state["profile"]
        zone = ZoneInfo(settings.timezone)

        async def hora_atual() -> str:
            now = datetime.now(zone)
            return (
                f"{WEEKDAYS[now.weekday()]}, {now:%d/%m/%Y %H:%M} ({settings.timezone})"
            )

        async def localizacao() -> str:
            return (
                f"Dono: {me.get('city') or 'cidade não informada'}. "
                f"Pessoa: {profile.get('city') or 'cidade não informada'}"
                + (f", {profile['distance']}" if profile.get("distance") else "")
            )

        async def perfil_da_pessoa() -> str:
            return profile_text(profile)

        async def meu_perfil() -> str:
            return profile_text(me)

        async def ver_foto_da_pessoa(numero: int = 1) -> str:
            photos = profile.get("photos") or []
            if not 1 <= int(numero) <= len(photos):
                return f"A pessoa tem {len(photos)} foto(s)."
            photo = photos[int(numero) - 1]
            description = await deps.profiler.describe(
                f"photo:{photo['id']}", photo["url"], "PHOTO_SYSTEM"
            )
            return description or "Não foi possível abrir a foto."

        raw = await deps.llm_for("draft").chat(
            [
                {
                    "role": "system",
                    "content": system_prompt(state, deps.profiler.p("DRAFT_RULES")),
                },
                *conversation(state, zone),
            ],
            TOOLS,
            {
                "hora_atual": hora_atual,
                "localizacao": localizacao,
                "perfil_da_pessoa": perfil_da_pessoa,
                "meu_perfil": meu_perfil,
                "ver_foto_da_pessoa": ver_foto_da_pessoa,
            },
        )
        text, flag, reason = parse_draft(raw)
        if flag == "ok" and not text:
            flag, reason = "attention", "o modelo não gerou resposta"
        return {"text": text, "flag": flag, "reason": reason}

    async def publish(state: State) -> dict:
        images = state.get("images") or {}
        runtime = deps.runtime
        flag, reason, auto = state["flag"], state.get("reason"), False
        if runtime.get("review_mode") == "auto" and flag == "ok":
            sent = await deps.agent_store.auto_sent_last_hour(deps.now_ms())
            if sent < runtime.get("auto_max_per_hour", 15):
                auto = True
            else:
                flag = "attention"
                reason = "limite do envio automático por hora atingido"
        await deps.drafts.publish(
            {
                "draft_id": state["draft_id"],
                "thread_id": state["thread_id"],
                "person_id": state["person_id"],
                "name": state.get("name") or state["profile"].get("name"),
                "text": state["text"],
                "flag": flag,
                "reason": reason,
                "persona": state["persona"].get("resumo"),
                "incoming": [
                    {
                        "id": m["id"],
                        "text": m.get("text"),
                        "image_url": m.get("image_url"),
                        "image_description": images.get(m["id"]),
                    }
                    for m in state["job"].get("messages", [])
                ],
                "created_at": state["created_at"],
            },
            status="sending" if auto else "pending",
        )
        await record_version(deps, {**state, "flag": flag, "reason": reason}, "draft")
        return {"flag": flag, "reason": reason, "auto": auto}

    async def record_preview(state: State) -> dict:
        await record_version(deps, state, "preview")
        return {}

    async def review(state: State) -> dict:
        if state.get("auto"):
            return {
                "decision": {"action": "approve", "text": state["text"], "auto": True}
            }
        decision = interrupt({"draft_id": state["draft_id"], "text": state["text"]})
        return {"decision": decision}

    async def deliver(state: State) -> dict:
        decision = state["decision"]
        person_id, draft_id = state["person_id"], state["draft_id"]

        async def finish(status: str, detail: str | None = None) -> dict:
            await deps.drafts.finish(person_id, draft_id, status, detail, deps.now_ms())
            log.info("rascunho %s: %s %s", draft_id, status, detail or "")
            return {"outcome": status}

        if decision.get("action") == "reject":
            return await finish("rejected")
        text = (decision.get("text") or "").strip()
        if not text:
            return await finish("failed", "texto vazio")
        auto = bool(decision.get("auto"))
        if auto:
            # Ritmo humano: espera aleatória antes de responder.
            low = deps.runtime.get("auto_delay_min", 20)
            high = max(low, deps.runtime.get("auto_delay_max", 90))
            await deps.sleep(random.uniform(low, high))
        try:
            recent = await deps.api.messages(person_id, 10)
            answered = any(
                m["own"] and (m.get("created_at") or 0) * 1000 > state["created_at"]
                for m in recent
            )
            if answered:
                return await finish("superseded", "a conversa já foi respondida")
            await deps.api.send(person_id, text[:1000])
        except ApiError as error:
            return await finish("failed", error.code)
        if auto:
            await deps.agent_store.record_auto_sent(deps.now_ms(), draft_id)
            return await finish("sent", "automático")
        return await finish("sent")

    graph = StateGraph(State)
    steps = [
        ("load_context", load_context),
        ("build_persona", build_persona),
        ("describe_images", describe_images),
        ("write_draft", write_draft),
    ]
    if preview:
        steps.append(("record_preview", record_preview))
    else:
        steps += [("publish", publish), ("review", review), ("deliver", deliver)]
    for name, node in steps:
        graph.add_node(name, node)
    order = [START, *(name for name, _ in steps), END]
    for source, target in zip(order, order[1:]):
        graph.add_edge(source, target)
    return graph.compile(checkpointer=checkpointer)
