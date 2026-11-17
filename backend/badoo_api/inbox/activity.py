"""O que o agente está fazendo agora (Redis, escrito pelo agente, lido pelo backend).

- ``activity``: batimento do agente e a tarefa atual (job da fila, prévia ou
  envio decidido), com a etapa do grafo. Sem batimento recente, o agente é
  considerado parado.
- ``activity:recent``: as últimas tarefas concluídas, com resultado e duração.

Só o agente escreve; o frontend lê por ``GET /api/v1/agent/activity``.
"""

from __future__ import annotations

import json
from typing import Any

PREFIX = "badoo:agent:"
# Sem batimento por este tempo, o agente aparece como parado. O agente bate a
# cada volta do loop (ocioso: a cada 5 s) e a cada etapa do grafo; uma etapa
# longa (ex.: análise com fotos no ChatGPT) renova pelo ``stage``.
ONLINE_MS = 90_000
MAX_RECENT = 15
# Etapas do grafo (agent.graph), na ordem, com o texto mostrado no frontend.
STAGES = {
    "load_context": "Lendo a conversa e os perfis",
    "build_persona": "Analisando o perfil e julgando o match",
    "describe_images": "Descrevendo fotos recebidas",
    "read_conversation": "Lendo o clima da conversa",
    "write_draft": "Escrevendo o rascunho",
    "publish": "Publicando o rascunho",
    "record_preview": "Guardando a prévia",
    "review": "Aguardando você",
    "deliver": "Enviando a mensagem",
}


class ActivityStore:
    def __init__(self, redis: Any, prefix: str = PREFIX):
        self.redis = redis
        self.prefix = prefix
        self.key = prefix + "activity"
        self.recent_key = prefix + "activity:recent"

    async def read(self) -> dict:
        raw = await self.redis.get(self.key)
        return json.loads(raw) if raw else {}

    async def write(self, state: dict) -> None:
        # Expira sozinho: agente morto não deixa "trabalhando" para sempre.
        await self.redis.set(
            self.key, json.dumps(state, ensure_ascii=False), px=ONLINE_MS * 4
        )

    async def recent(self, limit: int = MAX_RECENT) -> list[dict]:
        raw = await self.redis.lrange(self.recent_key, 0, limit - 1)
        return [json.loads(item) for item in raw]

    async def remember(self, item: dict) -> None:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.lpush(self.recent_key, json.dumps(item, ensure_ascii=False))
            pipe.ltrim(self.recent_key, 0, MAX_RECENT - 1)
            await pipe.execute()


class ActivityReporter:
    """Lado do agente: batimento, tarefa atual e etapa. Falhas não param o job."""

    def __init__(self, store: ActivityStore, now_ms, info: dict | None = None):
        self.store = store
        self.now_ms = now_ms
        self.info = info or {}
        self.started_at = now_ms()
        self.current: dict | None = None

    async def _save(self) -> None:
        try:
            await self.store.write(
                {
                    **self.info,
                    "started_at": self.started_at,
                    "heartbeat_at": self.now_ms(),
                    "current": self.current,
                }
            )
        except Exception:  # noqa: BLE001 - painel é secundário ao trabalho
            pass

    async def heartbeat(self, **info) -> None:
        self.info.update(info)
        await self._save()

    async def begin(self, kind: str, person_id: str, name: str | None, **extra) -> None:
        now = self.now_ms()
        self.current = {
            "kind": kind,
            "person_id": person_id,
            "name": name,
            "stage": None,
            "stage_label": None,
            "started_at": now,
            "stage_at": now,
            **extra,
        }
        await self._save()

    async def stage(self, stage: str) -> None:
        if self.current is None:
            return
        # Na retomada o LangGraph reexecuta o nó da revisão: não é espera.
        if stage == "review" and self.current["kind"] == "decision":
            return
        self.current.update(
            stage=stage,
            stage_label=STAGES.get(stage, stage),
            stage_at=self.now_ms(),
        )
        await self._save()

    async def finish(self, outcome: str, detail: str | None = None) -> None:
        if self.current is None:
            return
        now = self.now_ms()
        done = {
            **self.current,
            "outcome": outcome,
            "detail": detail,
            "finished_at": now,
            "duration_ms": now - self.current["started_at"],
        }
        self.current = None
        try:
            await self.store.remember(done)
        except Exception:  # noqa: BLE001
            pass
        await self._save()
