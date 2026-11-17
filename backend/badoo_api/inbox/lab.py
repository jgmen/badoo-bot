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

    async def request(self, person_id: str, fresh: bool, now: int) -> dict:
        pending = await self.pending()
        for item in pending:
            # Mesmo pedido ainda na fila: não duplica.
            if item["person_id"] == person_id and item["state"] == "queued":
                item["fresh"] = item["fresh"] or fresh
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
            "fresh": fresh,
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

    async def forget_cache(self, person_id: str) -> int:
        """Apaga análise e persona da pessoa (todas as versões), mantendo o índice."""
        escaped = re.sub(r"([*?\[\]\\])", r"\\\1", person_id)
        keys = []
        for kind in ("person", "persona"):
            pattern = f"{self.prefix}{kind}:*:{escaped}:*"
            keys.extend([key async for key in self.redis.scan_iter(pattern)])
        return await self.redis.delete(*keys) if keys else 0
