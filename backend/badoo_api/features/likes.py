"""Contador diário de likes do Encontros.

O Badoo grátis limita os likes por dia, mas desde 2026-11-14 a resposta de
SERVER_GET_ENCOUNTERS não traz mais `quota.yes_votes_quota` (o campo é omitido).
Então contamos aqui os likes aceitos pelo servidor e aprendemos o limite:

- se o Badoo mandar a cota (encontros ou resposta do voto), ela manda;
- quando o voto volta com "cota esgotada", o limite vira o total do dia;
- até lá, o limite estimado é 50 (último valor informado pelo Badoo).

Conta só os likes dados por esta API (não os dados no app do celular).
"""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

DEFAULT_LIMIT = 50
PREFIX = "badoo:likes:"
TTL = 3 * 86400


class LikeCounter:
    def __init__(self, redis=None, timezone: str = "America/Sao_Paulo"):
        self.redis = redis
        self.zone = ZoneInfo(timezone)
        self.memory: dict[str, str] = {}

    def today(self) -> str:
        return datetime.now(self.zone).strftime("%Y-%m-%d")

    async def get(self, key: str) -> str | None:
        if self.redis is not None:
            return await self.redis.get(PREFIX + key)
        return self.memory.get(key)

    async def set(self, key: str, value, ttl: int | None = TTL) -> None:
        if self.redis is not None:
            await self.redis.set(PREFIX + key, str(value), ex=ttl)
        else:
            self.memory[key] = str(value)

    async def record_like(self) -> None:
        day = self.today()
        if self.redis is not None:
            await self.redis.incr(PREFIX + f"used:{day}")
            await self.redis.expire(PREFIX + f"used:{day}", TTL)
        else:
            self.memory[f"used:{day}"] = str(int(self.memory.get(f"used:{day}", 0)) + 1)
        # Like aceito: a cota não estava esgotada (ou já renovou).
        await self.set(f"reached:{day}", 0)
        remaining = await self.get(f"server:{day}")
        if remaining is not None and int(remaining) > 0:
            await self.set(f"server:{day}", int(remaining) - 1)

    async def mark_reached(self) -> None:
        """O Badoo recusou por cota: o total de hoje é o limite real."""
        day = self.today()
        used = int(await self.get(f"used:{day}") or 0)
        await self.set(f"reached:{day}", 1)
        if self.redis is not None:
            await self.redis.delete(PREFIX + f"server:{day}")
        else:
            self.memory.pop(f"server:{day}", None)
        if used:
            await self.set("limit", used, ttl=None)

    async def server_quota(self, remaining: int | None) -> None:
        """Cota informada pelo Badoo: vale mais que a estimativa."""
        if remaining is None:
            return
        day = self.today()
        used = int(await self.get(f"used:{day}") or 0)
        await self.set(f"server:{day}", remaining)
        await self.set("limit", used + remaining, ttl=None)

    async def apply_vote(self, like: bool, result: str, raw: dict) -> None:
        """Atualiza o contador com a resposta de um voto (rota manual e autolike)."""
        if like:
            if result in ("accepted", "match"):
                await self.record_like()
            elif result == "quota_reached":
                await self.mark_reached()
        await self.server_quota((raw.get("quota") or {}).get("yes_votes_quota"))

    async def status(self) -> dict:
        day = self.today()
        used = int(await self.get(f"used:{day}") or 0)
        reached = (await self.get(f"reached:{day}")) == "1"
        server = await self.get(f"server:{day}")
        learned = await self.get("limit")
        limit = int(learned) if learned else DEFAULT_LIMIT
        if reached:
            remaining, source = 0, "badoo"
        elif server is not None:
            remaining, source = int(server), "badoo"
        else:
            remaining, source = max(0, limit - used), (
                "learned" if learned else "estimated"
            )
        return {
            "day": day,
            "used_today": used,
            "remaining": remaining,
            "limit": limit,
            "source": source,
            "reached": reached,
        }
