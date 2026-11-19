"""Rascunhos do agente aguardando aprovação do operador (Redis, compartilhado).

O agente publica um rascunho por pessoa (o mais novo substitui o anterior). O
operador aprova, edita ou rejeita pelo backend; a decisão entra numa lista que o
agente consome para retomar o grafo e enviar. Nada é enviado sem decisão.
"""

from __future__ import annotations

import json
from typing import Any

from redis.exceptions import WatchError

PREFIX = "badoo:agent:"
ACTIONS = {"approve": "approved", "edit": "approved", "reject": "rejected"}


class DraftStore:
    def __init__(self, redis: Any, prefix: str = PREFIX):
        self.redis = redis
        self.prefix = prefix

    def key(self, person_id: str) -> str:
        return self.prefix + "draft:" + person_id

    async def publish(self, draft: dict, status: str = "pending") -> None:
        """Grava o rascunho; um anterior da mesma pessoa é trocado.

        ``status="sending"`` é o envio automático: não aparece como pendente.
        """
        draft = {**draft, "status": status}
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.set(
                self.key(draft["person_id"]), json.dumps(draft, ensure_ascii=False)
            )
            if status == "pending":
                pipe.zadd(
                    self.prefix + "drafts", {draft["person_id"]: draft["created_at"]}
                )
            else:
                pipe.zrem(self.prefix + "drafts", draft["person_id"])
            pipe.zadd(
                self.prefix + "history", {draft["person_id"]: draft["created_at"]}
            )
            pipe.zremrangebyrank(self.prefix + "history", 0, -201)
            await pipe.execute()

    async def get(self, person_id: str) -> dict | None:
        raw = await self.redis.get(self.key(person_id))
        return json.loads(raw) if raw else None

    async def pending(self) -> list[dict]:
        ids = await self.redis.zrange(self.prefix + "drafts", 0, -1)
        if not ids:
            return []
        raws = await self.redis.mget([self.key(i) for i in ids])
        drafts = [json.loads(raw) for raw in raws if raw]
        return [d for d in drafts if d.get("status") == "pending"]

    async def recent(self, limit: int = 50) -> list[dict]:
        """Último rascunho de cada pessoa, do mais novo ao mais antigo."""
        ids = await self.redis.zrevrange(self.prefix + "history", 0, limit - 1)
        if not ids:
            return []
        raws = await self.redis.mget([self.key(i) for i in ids])
        return [json.loads(raw) for raw in raws if raw]

    async def _update(self, person_id: str, draft_id: str, change) -> dict | None:
        """Aplica ``change(draft, pipe)`` se o rascunho atual ainda for draft_id."""
        key = self.key(person_id)
        async with self.redis.pipeline(transaction=True) as pipe:
            while True:
                try:
                    await pipe.watch(key)
                    raw = await pipe.get(key)
                    draft = json.loads(raw) if raw else None
                    if not draft or draft.get("draft_id") != draft_id:
                        await pipe.unwatch()
                        return None
                    pipe.multi()
                    if change(draft, pipe) is False:
                        await pipe.reset()
                        return None
                    pipe.set(key, json.dumps(draft, ensure_ascii=False))
                    await pipe.execute()
                    return draft
                except WatchError:
                    continue

    async def decide(
        self,
        person_id: str,
        draft_id: str,
        action: str,
        text: str | None,
        now: int,
        photos: list[str] | None = None,
    ) -> dict | None:
        """Registra a decisão do operador. Só vale para o rascunho pendente atual.

        ``photos`` escolhe quais fotos anexadas vão junto (None = todas); só
        valem fotos que o rascunho já trazia.
        """

        def change(draft: dict, pipe: Any):
            if draft.get("status") != "pending" or action not in ACTIONS:
                return False
            final = text if action == "edit" else draft.get("text")
            if action != "reject" and not (final or "").strip():
                return False
            decision = {"action": action, "text": final if action != "reject" else None}
            if draft.get("answers_version"):
                decision["answers_version"] = draft["answers_version"]
            attached = [p["id"] for p in draft.get("photos") or []]
            if action != "reject":
                chosen = attached if photos is None else photos
                decision["photos"] = [key for key in attached if key in chosen]
            draft.update(status=ACTIONS[action], decision=decision, decided_at=now)
            pipe.zrem(self.prefix + "drafts", person_id)
            # A decisão leva tudo que o agente precisa: não depende do rascunho
            # continuar o mesmo (um mais novo pode substituí-lo antes do envio).
            pipe.rpush(
                self.prefix + "decisions",
                json.dumps(
                    {
                        "person_id": person_id,
                        "draft_id": draft_id,
                        "thread_id": draft["thread_id"],
                        **decision,
                    },
                    ensure_ascii=False,
                ),
            )

        return await self._update(person_id, draft_id, change)

    async def replace_text(
        self, person_id: str, draft_id: str, text: str, changes: dict | None = None
    ) -> dict | None:
        """Troca o texto do rascunho pendente (ex.: por uma versão do
        laboratório). A execução pausada continua a mesma; aprovar envia isto."""

        def change(draft: dict, pipe: Any):
            if draft.get("status") != "pending":
                return False
            draft.update(
                {"flag": "ok", "reason": None, **(changes or {}), "text": text}
            )

        return await self._update(person_id, draft_id, change)

    async def next_decision(self) -> dict | None:
        raw = await self.redis.lpop(self.prefix + "decisions")
        return json.loads(raw) if raw else None

    async def finish(
        self, person_id: str, draft_id: str, status: str, detail: str | None, now: int
    ) -> None:
        """Marca o resultado final (sent, rejected, superseded, failed)."""

        def change(draft: dict, pipe: Any):
            draft.update(status=status, detail=detail, finished_at=now)
            pipe.zrem(self.prefix + "drafts", person_id)

        await self._update(person_id, draft_id, change)
