"""Varredura sob demanda: matches sem conversa e conversas sem resposta.

O watcher só olha o que muda (e as mais recentes ao iniciar) e nunca repete
mensagens já enfileiradas. A varredura percorre a barra de matches (folder 49)
e as conversas (folder 56), lê o histórico de cada uma e enfileira:

- **abertura**: match sem nenhuma mensagem (job sem mensagens: o agente abre);
- **sem resposta**: a última fala é da pessoa (a cauda depois da sua última
  mensagem), mesmo que já tenha sido enfileirada antes.

Conversas em que a última fala é sua ficam de fora. Uma chamada de histórico
por pessoa, no mesmo ritmo do BadooClient; se o cliente pausar, a varredura
para. Uma por vez.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from ..badoo.client import BadooClient
from ..errors import ApiError
from ..features.models import messages_page
from .queue import BaseInbox, now_ms
from .watcher import HISTORY_LIMIT, pending_tail

log = logging.getLogger("badoo.sweep")
MAX_PAGES = 5
PAGE_SIZE = 36


def skip(user: dict) -> bool:
    return bool(
        user.get("is_deleted") or user.get("is_blocked") or user.get("is_removed")
    )


class Sweeper:
    def __init__(self, client: BadooClient, inbox: BaseInbox):
        self.client = client
        self.inbox = inbox
        self.task: asyncio.Task | None = None
        self.state: dict[str, Any] = {"state": "idle"}

    def status(self) -> dict:
        return {k: v for k, v in self.state.items() if k != "task"}

    @property
    def running(self) -> bool:
        return bool(self.task and not self.task.done())

    def start(self, matches: bool, unanswered: bool, limit: int) -> dict:
        if self.running:
            raise ApiError(
                "SWEEP_RUNNING", "Já existe uma varredura em andamento.", 409
            )
        if self.client.paused:
            raise ApiError(
                "BADOO_PAUSED",
                "O cliente do Badoo está pausado; resolva antes de varrer.",
                503,
            )
        self.state = {
            "state": "running",
            "matches": matches,
            "unanswered": unanswered,
            "limit": limit,
            "started_at": int(time.time()),
            "finished_at": None,
            "checked": 0,
            "openers": 0,
            "replies": 0,
            "skipped": 0,
            "errors": 0,
            "error": None,
        }
        self.task = asyncio.create_task(
            self.run(matches, unanswered, limit), name="badoo-sweep"
        )
        return self.status()

    async def stop(self) -> None:
        if self.running:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def people(self, matches: bool) -> list[dict]:
        """Matches primeiro (aberturas), depois as conversas; sem repetir."""
        found: dict[str, dict] = {}
        if matches:
            result = await self.client.users(49, PAGE_SIZE, None, 0)
            for user in users_of(result):
                found.setdefault(str(user["user_id"]), user)
        cursor = None
        for _ in range(MAX_PAGES):
            result = await self.client.users(56, PAGE_SIZE, cursor, 0)
            for user in users_of(result):
                found.setdefault(str(user["user_id"]), user)
            cursor = result.get("page_token")
            sections = result.get("section") or []
            if not cursor or all(s.get("last_block", True) for s in sections):
                break
        return [user for user in found.values() if not skip(user)]

    async def run(self, matches: bool, unanswered: bool, limit: int) -> None:
        state = self.state
        try:
            for user in (await self.people(matches))[:limit]:
                if self.client.paused:
                    state["error"] = self.client.paused.code
                    break
                state["checked"] += 1
                try:
                    kind = await self.check(user, matches, unanswered)
                except ApiError as error:
                    if self.client.paused:
                        state["error"] = error.code
                        break
                    state["errors"] += 1
                    log.warning("varredura: conversa ignorada (%s)", error.code)
                    continue
                key = {"opener": "openers", "reply": "replies"}.get(kind, "skipped")
                state[key] += 1
            state["state"] = "done" if not state["error"] else "stopped"
        except asyncio.CancelledError:
            state["state"] = "cancelled"
            raise
        except ApiError as error:
            state.update(state="failed", error=error.code)
        except Exception:  # noqa: BLE001 - registra e encerra
            log.exception("varredura: erro inesperado")
            state.update(state="failed", error="INTERNAL_ERROR")
        finally:
            state["finished_at"] = int(time.time())
            log.info(
                "varredura %s: %d conferidas, %d aberturas, %d sem resposta",
                state["state"],
                state["checked"],
                state["openers"],
                state["replies"],
            )

    async def check(self, user: dict, matches: bool, unanswered: bool) -> str | None:
        person_id = str(user["user_id"])
        raw = await self.client.messages(person_id, HISTORY_LIMIT)
        items = messages_page(raw, person_id).items
        visible = [m for m in items if not m.system and not m.deleted]
        now = now_ms()
        if not visible:
            if not matches:
                return None
            await self.inbox.push(person_id, user.get("name"), [], now)
            return "opener"
        tail = pending_tail(items)
        if not tail or not unanswered:
            return None
        await self.inbox.push(
            person_id,
            user.get("name"),
            [
                {
                    "id": m.id,
                    "text": m.text,
                    "created_at": m.created_at,
                    "kind": m.kind,
                    "image_url": m.image_url,
                }
                for m in tail
            ],
            now,
        )
        await self.inbox.mark_seen([m.id for m in tail], now)
        return "reply"


def users_of(result: dict) -> list[dict]:
    return [
        user
        for section in result.get("section") or []
        for user in section.get("users") or []
        if user.get("user_id")
    ]
