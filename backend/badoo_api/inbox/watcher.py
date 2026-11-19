"""Watcher de conversas: detecta mensagens recebidas e enfileira para o agente.

Fluxo (SERVER_GET_USER_LIST.md, anti-bot.md):

1. Carga inicial da folder 56 (direction 1) só para obter o ``sync_token``.
   O token fica salvo na fila, então um reinício retoma de onde parou e pega o
   que chegou enquanto o backend estava parado.
2. A cada ciclo, ``direction 2`` + ``sync_token`` devolve apenas as conversas
   que mudaram. O intervalo respeita ``delay_sec`` do servidor (10 observado) e
   ``WATCHER_POLL_SECONDS``, com variação aleatória.
3. Só para conversas mudadas com não lidas, com job pendente ou cuja prévia da
   última mensagem mudou o histórico é lido: 1 chamada extra por conversa. A
   prévia cobre a mensagem que a titular já abriu no celular ou no Badoo web
   antes do ciclo (``is_unread`` volta falso e a conversa sumiria). Na carga
   inicial, as WATCHER_BACKFILL conversas mais recentes também são conferidas,
   mesmo já lidas.
4. O job recebe as mensagens recebidas depois da última resposta da conta
   (a "cauda sem resposta"). Se a conta já respondeu, o job pendente é cancelado.

Todas as chamadas passam pelo mesmo controle de ritmo do BadooClient, então o
watcher compete de forma justa com o frontend. Se o cliente pausar (captcha,
sessão expirada, 429...), o watcher para de chamar até o backend reiniciar.

Efeito colateral conhecido: SERVER_GET_CHAT_MESSAGES pode limpar o "não lida"
do lado da conta (SERVER_GET_CHAT_MESSAGES.md). Não envia recibo explícito.
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
from typing import Any

from ..badoo.client import BadooClient
from ..errors import ApiError
from ..features.models import ChatMessage, messages_page
from .queue import BaseInbox, now_ms

log = logging.getLogger("badoo.watcher")

MAX_SYNC_PAGES = 5
HISTORY_LIMIT = 20
MAX_BACKOFF = 300.0
SKIPPABLE = {"BADOO_REQUEST_REJECTED", "UPSTREAM_PROTOCOL_ERROR"}


def pending_tail(items: list[ChatMessage]) -> list[ChatMessage]:
    """Mensagens recebidas depois da última mensagem própria, em ordem."""
    tail: list[ChatMessage] = []
    for item in items:
        if item.system:
            continue
        if item.own:
            tail = []
        elif not item.deleted and (item.text or item.image_url):
            tail.append(item)
    return tail


def preview(user: dict) -> str | None:
    """Texto da última mensagem que a lista de conversas mostra."""
    last = user.get("last_message") or {}
    return (
        last.get("mssg") or last.get("display_message") or user.get("display_message")
    )


def sync_token(result: dict) -> str | None:
    # Folder 56 devolve o token no topo; a 49 dentro da seção (docs).
    return result.get("sync_token") or next(
        (s["sync_token"] for s in result.get("section") or [] if s.get("sync_token")),
        None,
    )


class Watcher:
    def __init__(
        self,
        client: BadooClient,
        inbox: BaseInbox,
        poll_interval: float = 15.0,
        sleep: Any = asyncio.sleep,
        backfill: int = 20,
    ):
        self.client = client
        self.inbox = inbox
        self.poll_interval = poll_interval
        self.backfill = backfill
        self.sleep = sleep
        self.task: asyncio.Task | None = None
        self.state = "stopped"
        self.last_poll_at: int | None = None
        self.last_error: str | None = None
        self.polls = 0
        self.enqueued = 0
        self.failures = 0
        self.primed = False
        # Prévia da última mensagem por conversa (em memória; a carga inicial
        # só registra, sem tratar como mudança).
        self.previews: dict[str, str | None] = {}

    # Ciclo de vida -------------------------------------------------------

    def start(self) -> None:
        if not self.task:
            self.task = asyncio.create_task(self.run(), name="badoo-watcher")

    async def stop(self) -> None:
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None
        self.state = "stopped"

    def status(self) -> dict:
        return {
            "state": self.state,
            "last_poll_at": self.last_poll_at,
            "last_error": self.last_error,
            "polls": self.polls,
            "enqueued": self.enqueued,
        }

    async def run(self) -> None:
        self.state = "running"
        while True:
            if self.client.paused:
                # Intervenção manual necessária; nada de retry automático.
                self.state = "paused"
                self.last_error = self.client.paused.code
                await self.sleep(30)
                continue
            delay = self.poll_interval
            try:
                server_delay = await self.poll_once()
                delay = max(self.poll_interval, server_delay)
                self.failures = 0
                self.state = "running"
                self.last_error = None
            except asyncio.CancelledError:
                raise
            except ApiError as error:
                self.failures += 1
                self.last_error = error.code
                delay = min(MAX_BACKOFF, self.poll_interval * 2**self.failures)
                self.state = "paused" if self.client.paused else "backoff"
                log.warning(
                    "watcher: %s (próxima tentativa em %.0fs)", error.code, delay
                )
            except Exception:  # noqa: BLE001 - o loop não pode morrer calado
                self.failures += 1
                self.last_error = "INTERNAL_ERROR"
                delay = min(MAX_BACKOFF, self.poll_interval * 2**self.failures)
                self.state = "backoff"
                log.exception("watcher: erro inesperado")
            await self.sleep(delay * random.uniform(1.0, 1.3))

    # Um ciclo --------------------------------------------------------------

    async def poll_once(self) -> float:
        """Sincroniza uma vez. Devolve o delay_sec sugerido pelo servidor."""
        stored = await self.inbox.get_cursor()
        if not self.primed or not stored:
            # Carga inicial a cada start: registra os ids das conversas no
            # cliente (envio exige conexão carregada), pega as não lidas e
            # confere as `backfill` mais recentes mesmo se já lidas (mensagem
            # aberta no celular e não respondida). Ids já vistos não repetem.
            # Um cursor salvo continua valendo para o que mudou no intervalo.
            result = await self.client.connection_updates(None)
            await self.handle_sections(result, force=self.backfill)
            token = stored or sync_token(result)
            if token:
                await self.inbox.set_cursor(token)
            self.primed = True
            return self.finish(result)
        token = stored
        for _ in range(MAX_SYNC_PAGES):
            try:
                result = await self.client.connection_updates(token)
            except ApiError as error:
                if error.code in SKIPPABLE:
                    # Token expirado/incompatível: a próxima volta refaz a carga.
                    await self.inbox.set_cursor(None)
                raise
            await self.handle_sections(result, incremental=True)
            new_token = sync_token(result)
            if new_token:
                await self.inbox.set_cursor(new_token)
            sections = result.get("section") or []
            if (
                not new_token
                or new_token == token
                or all(section.get("last_block", True) for section in sections)
            ):
                break
            token = new_token
        return self.finish(result)

    def finish(self, result: dict) -> float:
        self.polls += 1
        self.last_poll_at = int(time.time())
        return float(result.get("delay_sec") or 0)

    async def handle_sections(
        self, result: dict, force: int = 0, incremental: bool = False
    ) -> None:
        index = 0
        for section in result.get("section") or []:
            for user in section.get("users") or []:
                index += 1
                try:
                    await self.handle_user(
                        user, force=index <= force, incremental=incremental
                    )
                except ApiError as error:
                    # Uma conversa problemática não trava as outras. Timeout,
                    # pausa e afins sobem: o token não avança e o ciclo repete.
                    if error.code not in SKIPPABLE or self.client.paused:
                        raise
                    log.warning("watcher: conversa ignorada (%s)", error.code)

    async def handle_user(
        self, user: dict, force: bool = False, incremental: bool = False
    ) -> None:
        person_id = user.get("user_id")
        if not person_id:
            return
        person_id = str(person_id)
        if user.get("is_deleted"):
            await self.inbox.cancel(person_id)
            return
        unread = bool(user.get("is_unread") or user.get("unread_messages_count"))
        text = preview(user)
        moved = incremental and bool(text) and text != self.previews.get(person_id)
        self.previews[person_id] = text
        if not (force or unread or moved or await self.inbox.has_pending(person_id)):
            return
        raw = await self.client.messages(person_id, HISTORY_LIMIT)
        items = messages_page(raw, person_id).items
        tail = pending_tail(items)
        if not tail:
            # Já respondida (aqui, no app ou no celular): nada a fazer. Conversa
            # vazia mantém o job de abertura que a varredura possa ter criado.
            if any(m.own and not m.system for m in items):
                await self.inbox.cancel(person_id)
            return
        fresh = set(await self.inbox.unseen([m.id for m in tail]))
        new = [m for m in tail if m.id in fresh]
        if not new:
            return
        now = now_ms()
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
                for m in new
            ],
            now,
        )
        await self.inbox.mark_seen([m.id for m in new], now)
        self.enqueued += len(new)
        log.info("watcher: %d mensagem(ns) nova(s) enfileirada(s)", len(new))
