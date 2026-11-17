"""Roteador: escolhe o modo (playbook) do redator a partir do estado da conversa.

É código, não LLM: previsível, testável e auditável. O leitor descreve a
conversa, o juiz traz a intenção declarada no perfil, e a regra abaixo escolhe.
Prioridade: recuo > retomada > abertura > convite > casual direto > flerte >
sério > rapport. Retomada: ela está esperando resposta há ``RETOMADA_HOURS`` ou
mais (conversa que ficou sem resposta).

A intenção casual só libera o modo direto com reciprocidade: o que a pessoa
escreveu (perfil ou conversa) e como ela responde decidem, nunca as fotos.
"""

from __future__ import annotations

WARM = {"media", "alta"}
RETOMADA_HOURS = 24
FLIRTY = {"flerte", "picante"}


def intent(conversation: dict, judge: dict | None) -> str:
    """Intenção dita na conversa vale mais que a do perfil."""
    said = conversation.get("intencao") or "indefinido"
    if said != "indefinido":
        return said
    return (judge or {}).get("intencao_declarada") or "indefinido"


def route(
    conversation: dict,
    judge: dict | None = None,
    waiting_hours: float | None = None,
) -> tuple[str, str]:
    """Devolve (modo, motivo). O modo é uma chave de ``prompts.PLAYBOOKS``.

    ``waiting_hours``: há quanto tempo a mensagem mais antiga dela sem resposta
    está esperando (None quando não se sabe ou quando não há o que responder).
    """
    phase = conversation.get("fase")
    mood = conversation.get("clima")
    reciprocity = conversation.get("reciprocidade")
    wanted = intent(conversation, judge)
    if conversation.get("recuar") or phase == "esfriando":
        reason = conversation.get("motivo_recuo") or "a conversa esfriou"
        return "recuo", reason
    if waiting_hours is not None and waiting_hours >= RETOMADA_HOURS:
        days = waiting_hours / 24
        since = f"{days:.0f} dia(s)" if days >= 1.5 else f"{waiting_hours:.0f} h"
        return "retomada", f"ela está esperando resposta há {since}"
    if phase == "abertura":
        return "abertura", "conversa começando"
    if phase in {"convite", "logistica"}:
        return "convite", "encontro em pauta"
    warm = reciprocity in WARM and mood != "frio"
    if wanted == "casual" and warm:
        source = (
            "na conversa" if conversation.get("intencao") == "casual" else "no perfil"
        )
        return "casual_direto", f"declarou casual {source} e está correspondendo"
    if mood in FLIRTY and reciprocity in WARM:
        return "flerte", f"clima {mood} com reciprocidade {reciprocity}"
    if wanted == "serio":
        return "serio", "busca algo sério"
    return "rapport", "se conhecendo"
