"""Laboratório de regeração: versões geradas por pessoa e pedidos de prévia.

- ``versions:<pessoa>``: as últimas gerações (rascunhos normais e prévias), com
  provedor, modelo e raciocínio usados, para comparar modelos e prompts.
- ``regen:queue`` / ``regen:pending``: pedidos de prévia feitos pelo frontend e
  consumidos pelo agente, um por vez. Uma prévia nunca vira rascunho pendente
  nem é enviada.
"""

from __future__ import annotations

import json
import re
import uuid
from typing import Any

PREFIX = "badoo:agent:"
MAX_VERSIONS = 30
MAX_PENDING = 50

# O que refazer numa regeração, do mais leve ao mais profundo. ``forget``: caches
# da pessoa apagados antes; ``reuse_reading``: usa a última leitura da conversa
# sem rodar o leitor; ``fresh_reading``: o leitor ignora o estado anterior;
# ``forget_conversation``: apaga o estado da conversa (o que ela já contou).
SCOPES: dict[str, dict] = {
    "draft": {"forget": (), "reuse_reading": True},
    "reading": {"forget": (), "fresh_reading": True},
    "judge": {"forget": ("judge",)},
    "persona": {"forget": ("persona",)},
    "analysis": {"forget": ("person", "judge", "persona")},
    "all": {"forget": ("person", "judge", "persona"), "forget_conversation": True},
}
ORDER = list(SCOPES)
TARGETS = ("preview", "draft")


def merge_scope(a: str | None, b: str | None) -> str | None:
    """Dois pedidos para a mesma pessoa viram um, com o mais profundo."""
    if a == b or b is None:
        return a
    if a is None:
        return b
    if {a, b} == {"judge", "persona"}:
        return "analysis"
    return max(a, b, key=ORDER.index)


class LabStore:
    def __init__(self, redis: Any, prefix: str = PREFIX):
        self.redis = redis
        self.prefix = prefix

    # Versões ---------------------------------------------------------------

    def versions_key(self, person_id: str) -> str:
        return f"{self.prefix}versions:{person_id}"

    async def add_version(self, person_id: str, version: dict) -> dict:
        version = {"version_id": uuid.uuid4().hex[:12], **version}
        key = self.versions_key(person_id)
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.lpush(key, json.dumps(version, ensure_ascii=False))
            pipe.ltrim(key, 0, MAX_VERSIONS - 1)
            await pipe.execute()
        return version

    async def versions(self, person_id: str) -> list[dict]:
        raw = await self.redis.lrange(self.versions_key(person_id), 0, MAX_VERSIONS - 1)
        return [json.loads(item) for item in raw]

    async def clear_versions(self, person_id: str) -> None:
        await self.redis.delete(self.versions_key(person_id))

    # Pedidos de prévia ------------------------------------------------------

    async def request(
        self,
        person_id: str,
        fresh: bool,
        now: int,
        scope: str | None = None,
        target: str = "preview",
    ) -> dict:
        """Pede uma regeração. ``scope``: o que refazer (``SCOPES``); ``fresh``
        equivale a ``all``. ``target``: prévia ou novo rascunho pendente."""
        if fresh:
            scope = "all"
        pending = await self.pending()
        for item in pending:
            # Mesmo pedido ainda na fila: não duplica.
            if (
                item["person_id"] == person_id
                and item["state"] == "queued"
                and item.get("target", "preview") == target
            ):
                item["scope"] = merge_scope(item.get("scope"), scope)
                item["fresh"] = item["scope"] == "all"
                await self.redis.hset(
                    self.prefix + "regen:pending",
                    item["request_id"],
                    json.dumps(item, ensure_ascii=False),
                )
                return item
        if len(pending) >= MAX_PENDING:
            raise OverflowError("fila de regeração cheia")
        item = {
            "request_id": uuid.uuid4().hex[:12],
            "person_id": person_id,
            "fresh": scope == "all",
            "scope": scope,
            "target": target,
            "state": "queued",
            "requested_at": now,
        }
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.hset(
                self.prefix + "regen:pending",
                item["request_id"],
                json.dumps(item, ensure_ascii=False),
            )
            pipe.rpush(self.prefix + "regen:queue", item["request_id"])
            await pipe.execute()
        return item

    async def pending(self) -> list[dict]:
        raw = await self.redis.hgetall(self.prefix + "regen:pending")
        items = [json.loads(value) for value in raw.values()]
        return sorted(items, key=lambda item: item["requested_at"])

    async def next_request(self) -> dict | None:
        while True:
            request_id = await self.redis.lpop(self.prefix + "regen:queue")
            if request_id is None:
                return None
            raw = await self.redis.hget(self.prefix + "regen:pending", request_id)
            if not raw:
                continue  # cancelado
            item = {**json.loads(raw), "state": "running"}
            await self.redis.hset(
                self.prefix + "regen:pending",
                request_id,
                json.dumps(item, ensure_ascii=False),
            )
            return item

    async def finish(self, request_id: str) -> None:
        await self.redis.hdel(self.prefix + "regen:pending", request_id)

    async def cancel(self, request_id: str) -> bool:
        raw = await self.redis.hget(self.prefix + "regen:pending", request_id)
        if not raw or json.loads(raw)["state"] != "queued":
            return False
        await self.redis.hdel(self.prefix + "regen:pending", request_id)
        return True

    async def forget(
        self, person_id: str, kinds: tuple[str, ...], conversation: bool = False
    ) -> int:
        """Apaga só os caches pedidos da pessoa (todas as versões)."""
        escaped = re.sub(r"([*?\[\]\\])", r"\\\1", person_id)
        keys = [self.prefix + "conv:" + person_id] if conversation else []
        for kind in kinds:
            pattern = f"{self.prefix}{kind}:*:{escaped}:*"
            keys.extend([key async for key in self.redis.scan_iter(pattern)])
        return await self.redis.delete(*keys) if keys else 0

    async def forget_cache(self, person_id: str) -> int:
        """Apaga análise, julgamento, persona e estado da conversa da pessoa
        (todas as versões), mantendo o índice."""
        from .agent_store import PERSON_CACHES

        escaped = re.sub(r"([*?\[\]\\])", r"\\\1", person_id)
        keys = [self.prefix + "conv:" + person_id]
        for kind in PERSON_CACHES:
            pattern = f"{self.prefix}{kind}:*:{escaped}:*"
            keys.extend([key async for key in self.redis.scan_iter(pattern)])
        return await self.redis.delete(*keys)
