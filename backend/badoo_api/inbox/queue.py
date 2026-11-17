"""Fila de conversas aguardando resposta: um job por pessoa, um por vez.

Semântica (igual nas duas implementações):

- ``push`` junta mensagens novas no job pendente da pessoa e reagenda o
  ``ready_at`` para ``agora + debounce``, limitado a ``first_seen + max_wait``.
  Uma rajada de mensagens vira um job só, e quem escreve sem parar não fica
  adiado para sempre.
- ``claim`` entrega o job pronto mais antigo cuja pessoa não esteja em
  processamento, com um ``claim_id`` e um lease. Lease vencido volta para a fila.
- Mensagens que chegam durante o processamento formam um job novo, liberado só
  depois do ``ack``/``release`` do anterior (nunca duas respostas em paralelo
  para a mesma pessoa).
- ``ack``/``release`` exigem o ``claim_id``: um worker com lease vencido não
  confirma o job que outro já pegou.
- ``seen`` guarda ids de mensagens já enfileiradas para não repetir após
  reinícios; ``cursor`` guarda o sync_token da folder 56.
- ``priority`` (nota do juiz do agente, 0 a 10): entre os jobs prontos, o
  ``claim`` entrega primeiro o de maior prioridade; sem nota vale
  ``DEFAULT_PRIORITY``. Empate: o pronto há mais tempo.

Tempos em milissegundos epoch.
"""

from __future__ import annotations

import asyncio
import copy
import json
import secrets
import time
from typing import Any

SEEN_LIMIT = 20_000
# Prioridade de quem ainda não foi julgado (nota do juiz vai de 0 a 10).
DEFAULT_PRIORITY = 5


def now_ms() -> int:
    return int(time.time() * 1000)


class BaseInbox:
    backend = "base"

    def __init__(self, debounce: float, max_wait: float, lease: float):
        self.debounce_ms = int(debounce * 1000)
        self.max_wait_ms = int(max_wait * 1000)
        self.lease_ms = int(lease * 1000)

    async def close(self) -> None:
        return None


def _merge(base: dict, extra: dict) -> dict:
    """Mensagens de ``base`` primeiro; acrescenta as de ``extra`` ainda ausentes."""
    known = {m["id"] for m in base["messages"]}
    base["messages"].extend(m for m in extra["messages"] if m["id"] not in known)
    if extra.get("name"):
        base["name"] = extra["name"]
    base["updated_at"] = max(base.get("updated_at", 0), extra.get("updated_at", 0))
    return base


class MemoryInbox(BaseInbox):
    """Fallback sem Redis: mesmo contrato, mas perde a fila ao reiniciar."""

    backend = "memory"

    def __init__(self, debounce: float, max_wait: float, lease: float):
        super().__init__(debounce, max_wait, lease)
        self.lock = asyncio.Lock()
        self.jobs: dict[str, dict] = {}
        self.pending: dict[str, int] = {}
        self.claimed: dict[str, dict] = {}
        self.processing: dict[str, int] = {}
        self.seen: dict[str, int] = {}
        self.cursor: str | None = None
        self.priority: dict[str, float] = {}

    async def set_priority(self, person_id: str, score: float) -> None:
        self.priority[person_id] = score

    async def push(
        self, person_id: str, name: str | None, messages: list[dict], now: int
    ) -> int:
        async with self.lock:
            incoming = {"name": name, "messages": messages, "updated_at": now}
            job = self.jobs.get(person_id)
            if job:
                _merge(job, incoming)
            else:
                job = {
                    "person_id": person_id,
                    "name": name,
                    "messages": list(messages),
                    "first_seen": now,
                    "updated_at": now,
                    "attempts": 0,
                }
                self.jobs[person_id] = job
            self.pending[person_id] = min(
                now + self.debounce_ms, job["first_seen"] + self.max_wait_ms
            )
            return len(job["messages"])

    def _requeue(self, person_id: str, ready: int) -> None:
        claimed = self.claimed.pop(person_id, None)
        self.processing.pop(person_id, None)
        if not claimed:
            return
        claimed.pop("claim_id", None)
        claimed.pop("claimed_at", None)
        newer = self.jobs.get(person_id)
        if newer:
            _merge(claimed, newer)
            ready = min(ready, self.pending.get(person_id, ready))
        self.jobs[person_id] = claimed
        self.pending[person_id] = ready

    async def claim(self, now: int) -> dict | None:
        async with self.lock:
            for person_id, deadline in list(self.processing.items()):
                if deadline <= now:
                    self._requeue(person_id, now)
            ready = sorted(
                (-self.priority.get(pid, DEFAULT_PRIORITY), score, pid)
                for pid, score in self.pending.items()
                if score <= now
            )
            for _, _, person_id in ready:
                if person_id in self.processing:
                    continue
                del self.pending[person_id]
                job = self.jobs.pop(person_id, None)
                if not job:
                    continue
                job["attempts"] = job.get("attempts", 0) + 1
                job["claim_id"] = secrets.token_urlsafe(12)
                job["claimed_at"] = now
                self.claimed[person_id] = job
                self.processing[person_id] = now + self.lease_ms
                return copy.deepcopy(job)
            return None

    def _owns(self, person_id: str, claim_id: str) -> bool:
        job = self.claimed.get(person_id)
        return bool(job) and secrets.compare_digest(job["claim_id"], claim_id)

    async def ack(self, person_id: str, claim_id: str) -> bool:
        async with self.lock:
            if not self._owns(person_id, claim_id):
                return False
            del self.claimed[person_id]
            self.processing.pop(person_id, None)
            return True

    async def release(
        self, person_id: str, claim_id: str, delay_ms: int, now: int
    ) -> bool:
        async with self.lock:
            if not self._owns(person_id, claim_id):
                return False
            self._requeue(person_id, now + delay_ms)
            return True

    async def cancel(self, person_id: str) -> bool:
        async with self.lock:
            self.pending.pop(person_id, None)
            return self.jobs.pop(person_id, None) is not None

    async def has_pending(self, person_id: str) -> bool:
        return person_id in self.jobs or person_id in self.claimed

    async def unseen(self, ids: list[str]) -> list[str]:
        return [i for i in ids if i not in self.seen]

    async def mark_seen(self, ids: list[str], now: int) -> None:
        async with self.lock:
            for message_id in ids:
                self.seen[message_id] = now
            while len(self.seen) > SEEN_LIMIT:
                self.seen.pop(next(iter(self.seen)))

    async def get_cursor(self) -> str | None:
        return self.cursor

    async def set_cursor(self, token: str | None) -> None:
        self.cursor = token

    async def snapshot(self) -> dict:
        async with self.lock:
            return {
                "pending": [
                    _summary(self.jobs[pid], ready_at=score)
                    for pid, score in sorted(self.pending.items(), key=lambda i: i[1])
                    if pid in self.jobs
                ],
                "processing": [
                    _summary(self.claimed[pid], lease_until=score)
                    for pid, score in self.processing.items()
                    if pid in self.claimed
                ],
            }


def _summary(job: dict, **extra: int) -> dict:
    return {
        "person_id": job["person_id"],
        "name": job.get("name"),
        "messages": len(job["messages"]),
        "first_seen": job["first_seen"],
        "updated_at": job["updated_at"],
        "attempts": job.get("attempts", 0),
        **extra,
    }


# Funções Lua compartilhadas. As chaves são montadas com o prefixo recebido
# (instância única de Redis/Valkey; não é para Redis Cluster).
_LUA_COMMON = """
local P = ARGV[1]
local function merge(base, extra)
  local known = {}
  for _, m in ipairs(base.messages) do known[m.id] = true end
  for _, m in ipairs(extra.messages) do
    if not known[m.id] then table.insert(base.messages, m) end
  end
  if extra.name and extra.name ~= cjson.null then base.name = extra.name end
  if (extra.updated_at or 0) > (base.updated_at or 0) then
    base.updated_at = extra.updated_at
  end
  return base
end
local function requeue(pid, ready)
  local raw = redis.call('GET', P .. 'claimed:' .. pid)
  redis.call('DEL', P .. 'claimed:' .. pid)
  redis.call('ZREM', P .. 'processing', pid)
  if not raw then return end
  local job = cjson.decode(raw)
  job.claim_id = nil
  job.claimed_at = nil
  local newer = redis.call('GET', P .. 'job:' .. pid)
  if newer then
    merge(job, cjson.decode(newer))
    local score = redis.call('ZSCORE', P .. 'pending', pid)
    if score and tonumber(score) < ready then ready = tonumber(score) end
  end
  redis.call('SET', P .. 'job:' .. pid, cjson.encode(job))
  redis.call('ZADD', P .. 'pending', ready, pid)
end
local function owns(pid, claim_id)
  local raw = redis.call('GET', P .. 'claimed:' .. pid)
  return raw and cjson.decode(raw).claim_id == claim_id
end
"""

# ARGV: prefix, person_id, incoming_json, now, debounce_ms, max_wait_ms
_LUA_PUSH = (
    _LUA_COMMON
    + """
local pid, now = ARGV[2], tonumber(ARGV[4])
local incoming = cjson.decode(ARGV[3])
local raw = redis.call('GET', P .. 'job:' .. pid)
local job
if raw then
  job = merge(cjson.decode(raw), incoming)
else
  job = incoming
  job.person_id = pid
  job.first_seen = now
  job.attempts = 0
end
job.updated_at = now
local ready = math.min(now + tonumber(ARGV[5]), job.first_seen + tonumber(ARGV[6]))
redis.call('SET', P .. 'job:' .. pid, cjson.encode(job))
redis.call('ZADD', P .. 'pending', ready, pid)
return #job.messages
"""
)

# ARGV: prefix, now, lease_ms, claim_id, default_priority
_LUA_CLAIM = (
    _LUA_COMMON
    + """
local now = tonumber(ARGV[2])
for _, pid in ipairs(redis.call('ZRANGEBYSCORE', P .. 'processing', '-inf', now)) do
  requeue(pid, now)
end
local ready = redis.call('ZRANGEBYSCORE', P .. 'pending', '-inf', now, 'LIMIT', 0, 100)
-- Maior prioridade primeiro; empate: quem está pronto há mais tempo.
local ranked = {}
for i, pid in ipairs(ready) do
  local score = redis.call('ZSCORE', P .. 'priority', pid)
  table.insert(ranked, {pid = pid, p = tonumber(score or ARGV[5]), i = i})
end
table.sort(ranked, function(a, b)
  if a.p ~= b.p then return a.p > b.p end
  return a.i < b.i
end)
for _, item in ipairs(ranked) do
  local pid = item.pid
  if not redis.call('ZSCORE', P .. 'processing', pid) then
    redis.call('ZREM', P .. 'pending', pid)
    local raw = redis.call('GET', P .. 'job:' .. pid)
    if raw then
      local job = cjson.decode(raw)
      job.attempts = (job.attempts or 0) + 1
      job.claim_id = ARGV[4]
      job.claimed_at = now
      local out = cjson.encode(job)
      redis.call('DEL', P .. 'job:' .. pid)
      redis.call('SET', P .. 'claimed:' .. pid, out)
      redis.call('ZADD', P .. 'processing', now + tonumber(ARGV[3]), pid)
      return out
    end
  end
end
return false
"""
)

# ARGV: prefix, person_id, claim_id
_LUA_ACK = (
    _LUA_COMMON
    + """
if not owns(ARGV[2], ARGV[3]) then return 0 end
redis.call('DEL', P .. 'claimed:' .. ARGV[2])
redis.call('ZREM', P .. 'processing', ARGV[2])
return 1
"""
)

# ARGV: prefix, person_id, claim_id, ready_at
_LUA_RELEASE = (
    _LUA_COMMON
    + """
if not owns(ARGV[2], ARGV[3]) then return 0 end
requeue(ARGV[2], tonumber(ARGV[4]))
return 1
"""
)


class RedisInbox(BaseInbox):
    """Redis/Valkey: fila durável, compartilhável com o processo do agente."""

    backend = "redis"

    def __init__(
        self,
        url: str,
        debounce: float,
        max_wait: float,
        lease: float,
        prefix: str = "badoo:inbox:",
    ):
        super().__init__(debounce, max_wait, lease)
        from redis import asyncio as aioredis

        self.redis: Any = aioredis.from_url(url, decode_responses=True)
        self.prefix = prefix
        self._push = self.redis.register_script(_LUA_PUSH)
        self._claim = self.redis.register_script(_LUA_CLAIM)
        self._ack = self.redis.register_script(_LUA_ACK)
        self._release = self.redis.register_script(_LUA_RELEASE)

    async def close(self) -> None:
        await self.redis.aclose()

    async def ping(self) -> None:
        await self.redis.ping()

    async def push(
        self, person_id: str, name: str | None, messages: list[dict], now: int
    ) -> int:
        incoming = json.dumps(
            {"name": name, "messages": messages, "updated_at": now},
            ensure_ascii=False,
        )
        return int(
            await self._push(
                args=[
                    self.prefix,
                    person_id,
                    incoming,
                    now,
                    self.debounce_ms,
                    self.max_wait_ms,
                ]
            )
        )

    async def claim(self, now: int) -> dict | None:
        raw = await self._claim(
            args=[
                self.prefix,
                now,
                self.lease_ms,
                secrets.token_urlsafe(12),
                DEFAULT_PRIORITY,
            ]
        )
        if not raw:
            return None
        job = json.loads(raw)
        # cjson grava a lista vazia (job de abertura) como objeto vazio.
        if not job.get("messages"):
            job["messages"] = []
        return job

    async def set_priority(self, person_id: str, score: float) -> None:
        await self.redis.zadd(self.prefix + "priority", {person_id: score})

    async def ack(self, person_id: str, claim_id: str) -> bool:
        return bool(await self._ack(args=[self.prefix, person_id, claim_id]))

    async def release(
        self, person_id: str, claim_id: str, delay_ms: int, now: int
    ) -> bool:
        return bool(
            await self._release(args=[self.prefix, person_id, claim_id, now + delay_ms])
        )

    async def cancel(self, person_id: str) -> bool:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.delete(self.prefix + "job:" + person_id)
            pipe.zrem(self.prefix + "pending", person_id)
            deleted, _ = await pipe.execute()
        return bool(deleted)

    async def has_pending(self, person_id: str) -> bool:
        return bool(
            await self.redis.exists(
                self.prefix + "job:" + person_id, self.prefix + "claimed:" + person_id
            )
        )

    async def unseen(self, ids: list[str]) -> list[str]:
        if not ids:
            return []
        scores = await self.redis.zmscore(self.prefix + "seen", ids)
        return [i for i, score in zip(ids, scores) if score is None]

    async def mark_seen(self, ids: list[str], now: int) -> None:
        if not ids:
            return
        key = self.prefix + "seen"
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.zadd(key, {i: now for i in ids})
            pipe.zremrangebyrank(key, 0, -SEEN_LIMIT - 1)
            await pipe.execute()

    async def get_cursor(self) -> str | None:
        return await self.redis.get(self.prefix + "cursor")

    async def set_cursor(self, token: str | None) -> None:
        if token:
            await self.redis.set(self.prefix + "cursor", token)
        else:
            await self.redis.delete(self.prefix + "cursor")

    async def snapshot(self) -> dict:
        pending = await self.redis.zrange(
            self.prefix + "pending", 0, -1, withscores=True
        )
        processing = await self.redis.zrange(
            self.prefix + "processing", 0, -1, withscores=True
        )
        jobs = await self.redis.mget(
            [self.prefix + "job:" + pid for pid, _ in pending] or [self.prefix + "-"]
        )
        claimed = await self.redis.mget(
            [self.prefix + "claimed:" + pid for pid, _ in processing]
            or [self.prefix + "-"]
        )
        return {
            "pending": [
                _summary(json.loads(raw), ready_at=int(score))
                for (_, score), raw in zip(pending, jobs)
                if raw
            ],
            "processing": [
                _summary(json.loads(raw), lease_until=int(score))
                for (_, score), raw in zip(processing, claimed)
                if raw
            ],
        }
