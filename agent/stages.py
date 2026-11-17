"""Modelo por etapa: análise de perfis, estratégia, rascunho e fotos.

Cada etapa pode ter provedor, modelo e raciocínio próprios (configurados no
frontend, em ``settings["stages"]``). Sem escolha, a etapa herda o padrão: o
modelo da conversa (estratégia e rascunho) ou o de visão (análise e fotos).
Ex.: um modelo forte com mais raciocínio na estratégia, que roda uma vez por
pessoa, e um mais leve no rascunho, que roda a cada mensagem.
"""

from __future__ import annotations

import copy
from typing import Any

from backend.badoo_api.inbox.agent_store import STAGES, VISION_STAGES

CHATGPT = "chatgpt_browser"
OLLAMA = "ollama"

__all__ = ["STAGES", "VISION_STAGES", "choice", "view"]


def ollama_default(runtime: dict, settings: Any, vision: bool) -> str:
    if vision:
        return (
            runtime.get("vision_model") or runtime.get("model") or settings.vision_model
        )
    return runtime.get("model") or settings.model


def choice(runtime: dict, settings: Any, stage: str) -> dict:
    """Provedor, modelo e raciocínio efetivos de uma etapa."""
    vision = stage in VISION_STAGES
    custom = (runtime.get("stages") or {}).get(stage)
    if custom:
        provider = custom.get("provider") or OLLAMA
        if provider == CHATGPT:
            # model None = padrão do plano; effort None = padrão do modelo.
            return {
                "provider": provider,
                "model": custom.get("model"),
                "effort": custom.get("effort"),
            }
        return {
            "provider": provider,
            "model": custom.get("model") or ollama_default(runtime, settings, vision),
            "effort": None,
        }
    provider = runtime.get("provider") or OLLAMA
    if provider == CHATGPT:
        model = (runtime.get("chatgpt_vision_model") if vision else None) or runtime.get(
            "chatgpt_model"
        )
        return {
            "provider": provider,
            "model": model,
            "effort": runtime.get("chatgpt_effort"),
        }
    return {
        "provider": provider,
        "model": ollama_default(runtime, settings, vision),
        "effort": None,
    }


def view(base: Any, selected: dict) -> Any:
    """Cópia rasa do provedor com o modelo da etapa.

    Compartilha conexões (cliente Ollama, app-server do Codex) com o original;
    só ``model``/``vision_model``/``effort`` mudam. A etapa usa um único modelo,
    com ou sem fotos.
    """
    llm = copy.copy(base)
    llm.model = selected["model"]
    llm.vision_model = selected["model"]
    if hasattr(base, "effort") or selected["effort"]:
        llm.effort = selected["effort"]
    llm.provider = selected["provider"]
    return llm
