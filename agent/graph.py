"""Grafo de uma conversa: contexto → perfis/juiz/persona → imagens → leitor →
roteador → rascunho → aprovação → envio.

Uma execução (thread) por job da fila. O nó ``review`` pausa com ``interrupt``
até o operador decidir; o checkpoint em SQLite permite retomar depois de
reinícios. No modo automático (configurado no frontend), rascunhos sem ⚠ são
enviados depois de uma espera aleatória, respeitando um limite por hora.

Agentes (prompts editáveis no frontend):
- juiz: uma vez por pessoa (cache). Intenção declarada, compatibilidade com o
  que o dono procura e se vale investir; a nota vira prioridade na fila.
- leitor: a cada job. Estado da conversa (clima, reciprocidade, fase...),
  guardado por pessoa no Redis e reaproveitado na próxima leitura.
- roteador (código, ``agent.router``): escolhe o modo do redator.
- redator: regras gerais + o playbook do modo.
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

from backend.badoo_api.inbox.photos import PhotoLibrary

from . import prompts
from . import answers as authorized
from .api import ApiError
from .chatgpt import transcript
from .persona import Profiler, bullet, patterns, profile_text, traits
from .router import route

log = logging.getLogger("agent.graph")
WEEKDAYS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
FLAG = re.compile(r"^\s*\[(ATEN[CÇ][AÃ]O|SEM_RESPOSTA)\s*:?\s*([^\]]*)\]\s*", re.I)
# Horário que o histórico põe nas falas; o modelo às vezes o imita na resposta.
STAMP = re.compile(r"^[ \t]*\[\d{2}/\d{2} \d{2}:\d{2}\][ \t]*", re.M)
# Motivo da escolha, que o redator põe na última linha (só para o dono).
WHY = re.compile(r"\[\s*POR[ _]?QU[EÊ]\s*:?\s*([^\]]*)\]", re.I)
ME_TTL = 3600
QUOTE_MAX = 200
MAX_AVOID = 5
# Cada linha do rascunho vira uma mensagem no chat. Teto de segurança: o que
# passar disso volta para a última mensagem (o modelo decide quantas, até aqui).
MAX_PARTS = 4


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
    judge: dict
    conversation_state: dict
    authorized_answers: list[dict]
    # Fotos autorizadas liberadas pelas orientações e as anexadas pelo redator.
    photo_options: list[dict]
    photos_sent: list[str]
    photos: list[dict]
    photo_limit: int
    answers_version: str
    answers_valid: bool
    mode: str
    mode_reason: str
    why: str | None
    images: dict[str, str]
    text: str
    flag: str
    reason: str | None
    decision: dict
    outcome: str
    auto: bool
    request_id: str
    # Regeração (laboratório): o que refazer e para onde vai.
    scope: str | None
    target: str | None
    reuse_reading: bool
    fresh_reading: bool
    manual: bool
    # Sugestões que o dono já viu para estas mensagens e trocou ("Outra resposta").
    avoid: list[str]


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
    # Painel de atividade (ActivityReporter). None desativa.
    activity: Any = None

    def llm_for(self, stage: str) -> Any:
        return self.stages.get(stage) or self.llm


def parse_draft(raw: str) -> tuple[str, str, str | None]:
    """Separa o prefixo [ATENCAO: ...]/[SEM_RESPOSTA: ...] do texto."""
    flag, reason = "ok", None
    raw = STAMP.sub("", raw or "")
    match = FLAG.match(raw)
    if match:
        flag = "skip" if match.group(1).upper() == "SEM_RESPOSTA" else "attention"
        reason = match.group(2).strip() or None
        raw = raw[match.end() :]
    text = "\n".join(split_messages(raw))
    if flag == "skip":
        text = ""
    return text[:1000], flag, reason


def split_messages(text: str) -> list[str]:
    """Uma mensagem por linha não vazia, como o rascunho é escrito e enviado.

    Acima de ``MAX_PARTS``, as linhas que sobram se juntam à última mensagem.
    """
    parts = [
        line.strip().strip('"“”').strip()
        for line in STAMP.sub("", text or "").splitlines()
    ]
    parts = [part for part in parts if part]
    if len(parts) > MAX_PARTS:
        parts = [*parts[: MAX_PARTS - 1], " ".join(parts[MAX_PARTS - 1 :])]
    return parts


def typing_pause(text: str) -> float:
    """Pausa antes da próxima mensagem da sequência: o tempo de digitá-la."""
    return min(8.0, random.uniform(0.8, 2.0) + len(text) / random.uniform(6, 10))


def owner_rhythm(history: list[dict]) -> str:
    """Como a titular costuma quebrar as falas nesta conversa (sem número fixo)."""
    bursts: list[int] = []
    previous_own = False
    for message in visible(history):
        own = bool(message["own"]) and bool(message.get("text"))
        if own:
            if previous_own:
                bursts[-1] += 1
            else:
                bursts.append(1)
        previous_own = own
    if len(bursts) < 2:
        return ""
    split = sum(1 for size in bursts if size > 1)
    if not split:
        return (
            "Nesta conversa você tem respondido numa mensagem só por vez; "
            "quebre só se ficar mais natural."
        )
    return (
        f"Nesta conversa, {split} de {len(bursts)} vezes você mandou mais de uma "
        f"mensagem seguida (até {max(bursts)}). Use isso só como referência de ritmo."
    )


def split_why(raw: str) -> tuple[str, str | None]:
    """Tira o [POR_QUE: ...] do texto (em qualquer posição)."""
    match = WHY.search(raw or "")
    if not match:
        return raw or "", None
    text = (raw[: match.start()] + raw[match.end() :]).strip()
    return text, match.group(1).strip() or None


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


# Match sem nenhuma mensagem: não há o que o leitor ler.
OPENER_STATE = {
    "intencao": "indefinido",
    "intencao_evidencia": "",
    "clima": "neutro",
    "reciprocidade": "media",
    "fase": "abertura",
    "recuar": False,
    "motivo_recuo": None,
    "pergunta_pendente": None,
    "convite_pendente": None,
    "pergunta_do_dono_pendente": None,
    "fatos_do_match": [],
    "assuntos_encerrados": [],
    "objetivo_proximo": "abrir a conversa com um gancho do perfil",
    "resumo": "Match novo, ninguém escreveu ainda.",
}


def unanswered(history: list[dict]) -> list[dict]:
    """O que a pessoa escreveu depois da sua última fala (o que o redator responde)."""
    messages = visible(history)
    own = [i for i, m in enumerate(messages) if m["own"]]
    return messages[own[-1] + 1 :] if own else messages


def waiting_hours(history: list[dict], now_ms: int) -> float | None:
    """Há quanto tempo a mensagem mais antiga dela sem resposta espera."""
    tail = unanswered(history)
    first = next((m.get("created_at") for m in tail if m.get("created_at")), None)
    if not first:
        return None
    return max(0.0, (now_ms / 1000 - first) / 3600)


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
    if not messages:
        lines.append(
            f"Match novo: ninguém escreveu ainda. Você abre a conversa com {name}."
        )
        return "\n".join(lines)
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
            'responda a isso como se fosse dela nem diga "também" sobre isso.'
        )
    return "\n".join(lines)


def judge_text(judge: dict | None) -> str:
    if not judge:
        return "(sem julgamento)"
    return (
        f"{judge.get('leitura_seca') or ''}\n"
        f"Intenção declarada no perfil: {judge.get('intencao_declarada')} "
        f"({judge.get('evidencia') or 'sem evidência'})\n"
        f"Compatibilidade com o que você procura: {judge.get('compatibilidade')}/10"
        f" · risco de enrolação: {judge.get('risco_de_enrolacao')}"
        f" · vale investir: {judge.get('vale_investir')}\n"
        f"Melhor abertura sugerida: {judge.get('melhor_abertura') or '-'}"
    )


def conversation_text(conv: dict | None) -> str:
    if not conv:
        return "(sem leitura)"
    lines = [
        conv.get("resumo") or "",
        f"Intenção mostrada: {conv.get('intencao')} "
        f"({conv.get('intencao_evidencia') or 'sem evidência'})",
        f"Clima: {conv.get('clima')} · reciprocidade: {conv.get('reciprocidade')}"
        f" · fase: {conv.get('fase')}",
    ]
    if conv.get("pergunta_pendente"):
        lines.append(f"Pergunta dela sem resposta: {conv['pergunta_pendente']}")
    if conv.get("pergunta_do_dono_pendente"):
        lines.append(
            f"Sua pergunta que ela ainda não respondeu: {conv['pergunta_do_dono_pendente']}"
            " (não repita nem reformule essa pergunta nesta resposta; responda ao que"
            " ela trouxe e, se quiser perguntar algo, que seja outra coisa)"
        )
    if conv.get("convite_pendente"):
        lines.append(f"Seu convite ainda sem resposta: {conv['convite_pendente']}")
    lines.append(
        "O que ela já contou: " + ("; ".join(conv.get("fatos_do_match") or []) or "-")
    )
    lines.append(
        "Assuntos encerrados (não volte): "
        + ("; ".join(conv.get("assuntos_encerrados") or []) or "-")
    )
    lines.append(f"Próximo objetivo: {conv.get('objetivo_proximo') or '-'}")
    return "\n".join(line for line in lines if line)


def system_prompt(
    state: State,
    rules: str | None = None,
    playbook: str = "",
    looking_for: str | None = None,
    now: str | None = None,
) -> str:
    owner, person, persona = state["owner"], state["person"], state["persona"]
    me_name = state["me"].get("name") or "o dono da conta"
    name = state.get("name") or state["profile"].get("name") or "a pessoa"
    mode = state.get("mode") or "rapport"
    rules = prompts.DRAFT_BASE if rules is None else rules
    sections = [
        f"Você escreve as mensagens de {me_name}, o dono da conta, numa conversa "
        f"com {name}.",
    ]
    if now:
        sections.append(f"AGORA\n{now}")
    sections.append(
        f"""\
SOBRE {me_name.upper()} (use só estes fatos)
{owner['resumo']}
Fatos:
{bullet(owner['fatos'])}
Interesses (opcionais; só cite com ligação natural com o assunto atual):
{bullet(owner['interesses'])}
Jeito de escrever: {owner['estilo']}"""
    )
    if looking_for:
        sections.append(
            f"O QUE VOCÊ PROCURA (não declare outra intenção)\n{looking_for}"
        )
    sections.append(
        f"""\
ESTRATÉGIA PROVISÓRIA PELO PERFIL DE {name.upper()} (sem histórico)
Use como apoio. Mensagens atuais, reciprocidade e limites prevalecem sobre ela.
{persona['abordagem']}
Voz: {persona['voz']}
Pontos em comum:
{bullet(persona['pontos_em_comum'])}
Assuntos:
{bullet(persona['assuntos'])}
Limites:
{bullet(persona['limites'])}"""
    )
    sections.append(
        f"""\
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
O que afasta: {', '.join(person.get('o_que_afasta', [])) or '(sem leitura)'}"""
    )
    sections.append(
        f"LEITURA DO JUIZ SOBRE {name.upper()}\n{judge_text(state.get('judge'))}"
    )
    sections.append(
        "ESTADO DA CONVERSA (leitor)\n"
        + conversation_text(state.get("conversation_state"))
    )
    avoid = [text for text in state.get("avoid") or [] if text]
    if avoid:
        sections.append(
            "SUGESTÕES QUE O DONO JÁ VIU E TROCOU (pediu outra resposta)\n"
            + bullet([f'"{text}"' for text in avoid])
            + "\nEscreva uma alternativa de verdade: outro ângulo, outro assunto ou "
            "outra estrutura. Não parafraseie estas nem repita a mesma pergunta."
        )
    sections.append(rules)
    options = state.get("photo_options") or []
    answer_context = authorized.context(state.get("authorized_answers") or [], options)
    if answer_context:
        sections.append(answer_context)
    photo_context = authorized.photo_context(
        options,
        set(state.get("photos_sent") or []),
        state.get("photo_limit", 2),
    )
    if photo_context:
        sections.append(photo_context)
    sections.append(
        f"MODO ATUAL: {mode} ({state.get('mode_reason') or 'padrão'})\n{playbook}".rstrip()
    )
    rhythm = owner_rhythm(state["history"])
    if rhythm:
        sections.append(f"SEU RITMO DE MENSAGENS\n{rhythm}")
    sections.append(current_turn(state, me_name, name))
    return "\n\n".join(sections)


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
    if not messages:
        messages.append(
            {
                "role": "user",
                "content": "(match novo: ninguém escreveu ainda; abra a conversa)",
            }
        )
    elif messages[-1]["role"] != "user":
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
            for stage in ("analysis", "judge", "persona", "reader", "draft", "images")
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
            "mode": state.get("mode"),
            "mode_reason": state.get("mode_reason"),
            "why": state.get("why"),
            "answers_version": state.get("answers_version"),
            "authorized_answers": [
                {"id": a["id"], "title": a["title"]}
                for a in state.get("authorized_answers") or []
            ],
            "photos": state.get("photos") or [],
            "created_at": deps.now_ms(),
            "duration_ms": deps.now_ms() - state["created_at"],
            "request_id": state.get("request_id"),
            "scope": state.get("scope"),
            "target": state.get("target"),
            **extra,
        },
    )


def reported(deps: Deps, name: str, node):
    """Avisa o painel de atividade da etapa antes de rodar o nó."""

    async def run(state: State) -> dict:
        if deps.activity is not None:
            await deps.activity.stage(name)
        return await node(state)

    run.__name__ = name
    return run


def summary(data: dict | None, keys: tuple[str, ...]) -> dict | None:
    return {k: data.get(k) for k in keys} if data else None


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
        judge, judge_key = await deps.profiler.judge(
            state["person_id"], state["profile"], person, person_fp, owner, owner_fp
        )
        persona, persona_key = await deps.profiler.persona(
            state["person_id"], owner, owner_fp, person, person_fp
        )
        if not preview:
            # Nota do juiz ordena a fila nas próximas mensagens da pessoa.
            try:
                await deps.api.set_priority(
                    state["person_id"], judge["compatibilidade"]
                )
            except (ApiError, AttributeError) as error:
                log.warning("prioridade não gravada: %s", type(error).__name__)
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
                    "judge_key": judge_key,
                    "summary": persona.get("resumo"),
                    "score": judge.get("compatibilidade"),
                    "verdict": judge.get("vale_investir"),
                    "intent": judge.get("intencao_declarada"),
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
            "judge": judge,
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

    async def read_conversation(state: State) -> dict:
        """Leitor + roteador: estado da conversa e modo do redator."""
        zone = ZoneInfo(settings.timezone)
        catalog = (
            await deps.agent_store.authorized_answers()
            if deps.agent_store is not None
            else []
        )
        enabled = [item for item in catalog if item["enabled"]]
        if not visible(state["history"]):
            # Match novo: abre a conversa sem gastar o leitor.
            reading = dict(OPENER_STATE)
            mode, reason = "abertura", "match novo: ninguém escreveu ainda"
        else:
            previous = await deps.profiler.conversation_state(state["person_id"])
            if state.get("reuse_reading") and previous and not enabled:
                # Só a resposta: a última leitura vale, sem rodar o leitor.
                reading = {
                    k: v for k, v in previous.items() if k not in ("mode", "updated_at")
                }
            else:
                if state.get("fresh_reading"):
                    previous = None  # relê a conversa do zero
                _, text = transcript(conversation(state, zone))
                reading = await deps.profiler.read(
                    previous, text, state.get("judge"), enabled
                )
            mode, reason = route(
                reading,
                state.get("judge"),
                waiting_hours(state["history"], deps.now_ms()),
            )
        if not preview:
            await deps.profiler.save_conversation_state(
                state["person_id"],
                {**reading, "mode": mode, "updated_at": deps.now_ms()},
            )
        if not enabled:
            reading["authorized_topics"] = []
        chosen, valid = authorized.selected(enabled, reading)
        if enabled and visible(state["history"]) and "authorized_topics" not in reading:
            valid = False
        log.info("modo %s: %s", mode, reason)
        options, sent_photos = [], []
        if chosen:
            library = PhotoLibrary(getattr(deps.settings, "photos_dir", "")).enabled()
            options = authorized.allowed_photos(chosen, library)
            if options and deps.agent_store is not None:
                sent_photos = await deps.agent_store.photos_sent(state["person_id"])
        return {
            "conversation_state": reading,
            "mode": mode,
            "mode_reason": reason,
            "authorized_answers": chosen,
            "answers_version": authorized.version(catalog),
            "answers_valid": valid,
            "photo_options": options,
            "photos_sent": sent_photos,
            "photo_limit": getattr(deps.settings, "max_reply_photos", 2),
        }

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

        playbook = deps.profiler.p(
            prompts.PLAYBOOKS.get(state.get("mode") or "", "PLAYBOOK_RAPPORT")
        )
        now = f"{await hora_atual()}. {await localizacao()}."
        raw = await deps.llm_for("draft").chat(
            [
                {
                    "role": "system",
                    "content": system_prompt(
                        state,
                        deps.profiler.p("DRAFT_BASE"),
                        playbook,
                        deps.profiler.looking_for(),
                        now,
                    ),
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
        raw, why = split_why(raw)
        text, flag, reason = parse_draft(raw)
        text, answer_reason, photos = authorized.finalize(
            text,
            state.get("authorized_answers") or [],
            state.get("photo_options") or [],
            state.get("photo_limit", 2),
        )
        if not state.get("answers_valid", True):
            answer_reason = (
                "o leitor não selecionou as orientações corretamente; revise a resposta"
            )
        text = "\n".join(split_messages(text))
        if answer_reason and flag != "skip":
            flag, reason = "attention", reason or answer_reason
        if flag == "ok" and not text:
            flag, reason = "attention", "o modelo não gerou resposta"
        return {
            "text": text,
            "flag": flag,
            "reason": reason,
            "why": why,
            "photos": photos,
        }

    async def publish(state: State) -> dict:
        images = state.get("images") or {}
        runtime = deps.runtime
        flag, reason, auto = state["flag"], state.get("reason"), False
        # Rascunho pedido pelo laboratório sempre espera aprovação.
        if (
            runtime.get("review_mode") == "auto"
            and flag == "ok"
            and not state.get("manual")
        ):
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
                "answers_version": state.get("answers_version"),
                "authorized_answers": [
                    {"id": a["id"], "title": a["title"]}
                    for a in state.get("authorized_answers") or []
                ],
                "photos": state.get("photos") or [],
                "persona": state["persona"].get("resumo"),
                "mode": state.get("mode"),
                "mode_reason": state.get("mode_reason"),
                "why": state.get("why"),
                # Para a próxima "Outra resposta" não repetir as já vistas.
                "previous_texts": (state.get("avoid") or [])[-MAX_AVOID:],
                "judge": summary(
                    state.get("judge"),
                    (
                        "intencao_declarada",
                        "evidencia",
                        "compatibilidade",
                        "risco_de_enrolacao",
                        "vale_investir",
                        "leitura_seca",
                    ),
                ),
                "conversation": summary(
                    state.get("conversation_state"),
                    ("intencao", "clima", "reciprocidade", "fase", "resumo"),
                ),
                # Do histórico lido agora, não do job: o job congela as
                # mensagens de quando foi enfileirado (requeue, regeração,
                # conversa que seguiu no celular) e o card mostraria uma fala
                # antiga ao lado de uma resposta à mais nova.
                "incoming": [
                    {
                        "id": m["id"],
                        "text": m.get("text"),
                        "image_url": m.get("image_url"),
                        "image_description": images.get(m["id"]),
                    }
                    for m in unanswered(state["history"])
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
                "decision": {
                    "action": "approve",
                    "text": state["text"],
                    "auto": True,
                    "photos": [p["id"] for p in state.get("photos") or []],
                }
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
        parts = split_messages(decision.get("text") or "")
        if not parts:
            return await finish("failed", "texto vazio")
        auto = bool(decision.get("auto"))
        if auto:
            # Ritmo humano: espera aleatória antes de responder.
            low = deps.runtime.get("auto_delay_min", 20)
            high = max(low, deps.runtime.get("auto_delay_max", 90))
            await deps.sleep(random.uniform(low, high))
        answer_version = decision.get("answers_version") or state.get("answers_version")
        if answer_version and deps.agent_store is not None:
            current_answers = await deps.agent_store.authorized_answers()
            if authorized.version(current_answers) != answer_version:
                return await finish(
                    "superseded", "orientações alteradas; gere outra resposta"
                )
        try:
            recent = await deps.api.messages(person_id, 10)
            answered = any(
                m["own"] and (m.get("created_at") or 0) * 1000 > state["created_at"]
                for m in recent
            )
            if answered:
                return await finish("superseded", "a conversa já foi respondida")
        except ApiError as error:
            return await finish("failed", error.code)
        sent_parts = 0
        for part in parts:
            if sent_parts:
                await deps.sleep(typing_pause(part))
            try:
                await deps.api.send(person_id, part[:1000])
            except ApiError as error:
                if not sent_parts:
                    return await finish("failed", error.code)
                if auto:
                    await deps.agent_store.record_auto_sent(deps.now_ms(), draft_id)
                return await finish(
                    "sent",
                    f"{sent_parts} de {len(parts)} mensagens enviadas ({error.code})",
                )
            sent_parts += 1
        # Fotos depois do texto. A decisão traz as do rascunho aprovado (o
        # operador pode tirar alguma); o backend só sobe fotos do catálogo.
        wanted = decision.get("photos")
        if wanted is None:
            wanted = [p["id"] for p in state.get("photos") or []]
        failed = None
        for photo_id in dict.fromkeys(wanted):
            try:
                await deps.api.send_photo(person_id, photo_id)
            except ApiError as error:
                failed = error.code
                break
            if deps.agent_store is not None:
                await deps.agent_store.record_photo_sent(person_id, photo_id)
        detail = "automático" if auto else None
        if failed:
            detail = f"texto enviado; foto não enviada ({failed})"
        if auto:
            await deps.agent_store.record_auto_sent(deps.now_ms(), draft_id)
        return await finish("sent", detail)

    graph = StateGraph(State)
    steps = [
        ("load_context", load_context),
        ("build_persona", build_persona),
        ("describe_images", describe_images),
        ("read_conversation", read_conversation),
        ("write_draft", write_draft),
    ]
    if preview:
        steps.append(("record_preview", record_preview))
    else:
        steps += [("publish", publish), ("review", review), ("deliver", deliver)]
    for name, node in steps:
        graph.add_node(name, reported(deps, name, node))
    order = [START, *(name for name, _ in steps), END]
    for source, target in zip(order, order[1:]):
        graph.add_edge(source, target)
    return graph.compile(checkpointer=checkpointer)
