"""Devolve à fila as conversas que já viraram rascunho, para gerar de novo.

Útil depois de mudar prompts/modelo. Rascunhos enviados ficam de fora (não
manda segunda resposta). O rascunho novo substitui o pendente da mesma pessoa.
"""

from __future__ import annotations

import json

from backend.badoo_api.inbox.drafts import DraftStore
from backend.badoo_api.inbox.queue import RedisInbox, now_ms

SKIP = {"sent"}
CACHES = ("me", "owner:*", "person:*", "persona:*")


async def requeue(redis, redis_url: str, fresh: bool = False) -> None:
    if fresh:
        removed = 0
        for pattern in CACHES:
            keys = [key async for key in redis.scan_iter("badoo:agent:" + pattern)]
            if keys:
                removed += await redis.delete(*keys)
        print(f"cache das análises apagado ({removed} chaves)")
    # Pronto na hora: sem debounce.
    inbox = RedisInbox(redis_url, debounce=0, max_wait=0, lease=600)
    try:
        count = 0
        async for key in redis.scan_iter("badoo:agent:draft:*"):
            draft = json.loads(await redis.get(key))
            if draft.get("status") in SKIP or not draft.get("incoming"):
                continue
            messages = [
                {
                    "id": m["id"],
                    "text": m.get("text"),
                    "created_at": None,
                    "kind": 1,
                    "image_url": m.get("image_url"),
                }
                for m in draft["incoming"]
            ]
            await inbox.push(draft["person_id"], draft.get("name"), messages, now_ms())
            # Sai do review já: o rascunho antigo não deve ser aprovado por engano.
            if draft.get("status") == "pending":
                await DraftStore(redis).finish(
                    draft["person_id"],
                    draft["draft_id"],
                    "superseded",
                    "regenerando",
                    now_ms(),
                )
            count += 1
        print(
            f"{count} conversa(s) de volta na fila. Rode `make agent` para processar."
        )
    finally:
        await inbox.close()
