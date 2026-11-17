"""Configuração do agente no Redis, compartilhada entre backend e agente.

- ``settings``: modo de revisão, provedor/modelo e limites do envio automático.
- ``prompts``: textos editados pelo operador (sobrepõem os padrões do agente).
- ``people``: índice das pessoas já analisadas, com as chaves de cache.
- ``auto_sent``: horários dos envios automáticos (limite por hora).

O agente relê tudo a cada job, então mudanças valem sem reiniciar.
"""

from __future__ import annotations

import json
import re
from typing import Any

PREFIX = "badoo:agent:"
HOUR_MS = 3_600_000
# Etapas do agente que podem usar um modelo próprio (``settings["stages"]``).
# As marcadas como visão recebem fotos.
STAGES = ("analysis", "persona", "draft", "images")
VISION_STAGES = ("analysis", "images")

DEFAULTS: dict[str, Any] = {
    "review_mode": "manual",
    "provider": "ollama",
    "model": None,
    "vision_model": None,
    # ChatGPT (codex app-server): modelo e raciocínio próprios, para alternar
    # de provedor sem perder a escolha do outro. None = padrão do plano.
    "chatgpt_model": None,
    "chatgpt_vision_model": None,
    "chatgpt_effort": None,
    # Modelo por etapa: {etapa: {"provider", "model", "effort"}}. Etapa ausente
    # usa o padrão acima (provedor e modelo da conversa ou de visão).
    "stages": {},
    "auto_delay_min": 20,
    "auto_delay_max": 90,
    "auto_max_per_hour": 15,
}


class AgentStore:
    def __init__(self, redis: Any, prefix: str = PREFIX):
        self.redis = redis
        self.prefix = prefix

    # Configurações -------------------------------------------------------

    async def settings(self) -> dict:
        raw = await self.redis.get(self.prefix + "settings")
        stored = json.loads(raw) if raw else {}
        result = {**DEFAULTS, **{k: v for k, v in stored.items() if k in DEFAULTS}}
        result["stages"] = {
            stage: choice
            for stage, choice in (result.get("stages") or {}).items()
            if stage in STAGES and choice
        }
        return result

    async def update(self, changes: dict) -> dict:
        current = await self.settings()
        current.update({k: v for k, v in changes.items() if k in DEFAULTS})
        await self.redis.set(self.prefix + "settings", json.dumps(current))
        return current

    # Prompts ---------------------------------------------------------------

    async def prompt_overrides(self) -> dict[str, str]:
        return await self.redis.hgetall(self.prefix + "prompts")

    async def set_prompt(self, key: str, text: str) -> None:
        await self.redis.hset(self.prefix + "prompts", key, text)

    async def reset_prompt(self, key: str) -> None:
        await self.redis.hdel(self.prefix + "prompts", key)

    # Pessoas analisadas ----------------------------------------------------

    async def index_person(self, person_id: str, meta: dict) -> None:
        await self.redis.hset(
            self.prefix + "people", person_id, json.dumps(meta, ensure_ascii=False)
        )

    async def people(self) -> list[dict]:
        raw = await self.redis.hgetall(self.prefix + "people")
        people = [{"person_id": pid, **json.loads(value)} for pid, value in raw.items()]
        return sorted(people, key=lambda p: p.get("updated_at", 0), reverse=True)

    async def person(self, person_id: str) -> dict | None:
        raw = await self.redis.hget(self.prefix + "people", person_id)
        if not raw:
            return None
        meta = json.loads(raw)
        analysis, persona = await self.redis.mget(
            meta.get("analysis_key") or self.prefix + "-",
            meta.get("persona_key") or self.prefix + "-",
        )
        return {
            "person_id": person_id,
            **meta,
            "analysis": json.loads(analysis) if analysis else None,
            "persona": json.loads(persona) if persona else None,
        }

    async def forget_person(self, person_id: str) -> bool:
        """Apaga análise e persona: a próxima mensagem refaz tudo."""
        raw = await self.redis.hget(self.prefix + "people", person_id)
        if not raw:
            return False
        meta = json.loads(raw)
        keys = {k for k in (meta.get("analysis_key"), meta.get("persona_key")) if k}
        # Todas as versões (outros prompts/modelos), não só a mais recente.
        escaped = re.sub(r"([*?\[\]\\])", r"\\\1", person_id)
        for kind in ("person", "persona"):
            pattern = f"{self.prefix}{kind}:*:{escaped}:*"
            keys.update([key async for key in self.redis.scan_iter(pattern)])
        async with self.redis.pipeline(transaction=True) as pipe:
            if keys:
                pipe.delete(*sorted(keys))
            pipe.hdel(self.prefix + "people", person_id)
            await pipe.execute()
        return True

    # Envio automático ------------------------------------------------------

    async def auto_sent_last_hour(self, now: int) -> int:
        key = self.prefix + "auto_sent"
        await self.redis.zremrangebyscore(key, "-inf", now - HOUR_MS)
        return await self.redis.zcard(key)

    async def record_auto_sent(self, now: int, draft_id: str) -> None:
        await self.redis.zadd(self.prefix + "auto_sent", {draft_id: now})
