"""Watcher de conversas e fila do agente, com dados fictícios."""

import asyncio
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.badoo_api.badoo.client import WATCH_PROJECTION, BadooClient
from backend.badoo_api.config import Settings
from backend.badoo_api.errors import ApiError
from backend.badoo_api.inbox import MemoryInbox, RedisInbox, Watcher
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo

DEBOUNCE, MAX_WAIT, LEASE = 10.0, 30.0, 60.0
S = 1000  # ms


def msg(uid, text="oi"):
    return {"id": uid, "text": text, "created_at": 1, "kind": 1, "image_url": None}


def run(coro):
    return asyncio.run(coro)


# Fila -------------------------------------------------------------------------


@pytest.fixture(params=["memory", "redis"])
def make_inbox(request):
    if request.param == "memory":
        return lambda: MemoryInbox(DEBOUNCE, MAX_WAIT, LEASE)
    url = request.getfixturevalue("redis_url")
    counter = iter(range(10_000))

    def factory():
        return RedisInbox(
            url,
            DEBOUNCE,
            MAX_WAIT,
            LEASE,
            prefix=f"test:{time.time_ns()}:{next(counter)}:",
        )

    return factory


def test_queue_debounce_merge_and_single_flight(make_inbox):
    async def scenario():
        inbox = make_inbox()
        assert await inbox.push("ana", "Ana", [msg("1")], 0) == 1
        assert await inbox.push("ana", None, [msg("1"), msg("2")], 5 * S) == 2
        # Debounce reiniciou em 5 s: pronto só em 15 s.
        assert await inbox.claim(14 * S) is None
        job = await inbox.claim(15 * S)
        assert job["person_id"] == "ana" and job["name"] == "Ana"
        assert [m["id"] for m in job["messages"]] == ["1", "2"]
        assert job["attempts"] == 1 and job["claim_id"]
        # Mensagem nova durante o processamento: job novo, mas não em paralelo.
        await inbox.push("ana", "Ana", [msg("3")], 16 * S)
        assert await inbox.has_pending("ana")
        assert await inbox.claim(40 * S) is None
        assert not await inbox.ack("ana", "outro-claim")
        assert await inbox.ack("ana", job["claim_id"])
        second = await inbox.claim(40 * S)
        assert [m["id"] for m in second["messages"]] == ["3"]
        assert await inbox.ack("ana", second["claim_id"])
        assert not await inbox.has_pending("ana")
        await inbox.close()

    run(scenario())


def test_queue_max_wait_order_and_cancel(make_inbox):
    async def scenario():
        inbox = make_inbox()
        await inbox.push("bia", "Bia", [msg("1")], 0)
        await inbox.push("caio", "Caio", [msg("2")], 1 * S)
        for second in (8, 16, 24):
            await inbox.push("bia", "Bia", [msg(f"b{second}")], second * S)
        # Quem escreve sem parar sai em first_seen + max_wait (30 s).
        status = await inbox.snapshot()
        ready = {item["person_id"]: item["ready_at"] for item in status["pending"]}
        assert ready == {"caio": 11 * S, "bia": 30 * S}
        assert (await inbox.claim(30 * S))["person_id"] == "caio"
        assert await inbox.cancel("bia")
        assert await inbox.claim(30 * S) is None
        await inbox.close()

    run(scenario())


def test_queue_claims_highest_priority_first(make_inbox):
    async def scenario():
        inbox = make_inbox()
        for i, person in enumerate(("bia", "caio", "duda", "eva")):
            await inbox.push(person, None, [msg(person)], i * S)
        await inbox.set_priority("caio", 9)  # juiz: vale muito a pena
        await inbox.set_priority("bia", 2)  # juiz: não vale
        # duda e eva sem nota (5): empate resolvido por quem ficou pronto antes.
        order = []
        for _ in range(4):
            job = await inbox.claim(60 * S)
            order.append(job["person_id"])
            await inbox.ack(job["person_id"], job["claim_id"])
        assert order == ["caio", "duda", "eva", "bia"]
        # Prioridade só reordena quem já está pronto.
        await inbox.push("caio", None, [msg("c2")], 60 * S)
        await inbox.push("bia", None, [msg("b2")], 50 * S)
        assert (await inbox.claim(60 * S))["person_id"] == "bia"
        await inbox.close()

    run(scenario())


def test_queue_lease_expiry_and_release_merge(make_inbox):
    async def scenario():
        inbox = make_inbox()
        await inbox.push("ana", "Ana", [msg("1")], 0)
        first = await inbox.claim(DEBOUNCE * S)
        await inbox.push("ana", "Ana", [msg("2")], 11 * S)
        # Lease (60 s) vence: o job volta junto com a mensagem nova.
        again = await inbox.claim(DEBOUNCE * S + LEASE * S)
        assert [m["id"] for m in again["messages"]] == ["1", "2"]
        assert again["attempts"] == 2
        assert not await inbox.ack("ana", first["claim_id"])
        assert await inbox.release("ana", again["claim_id"], 5 * S, 80 * S)
        assert await inbox.claim(84 * S) is None
        third = await inbox.claim(85 * S)
        assert third["attempts"] == 3
        snapshot = await inbox.snapshot()
        assert snapshot["processing"][0]["person_id"] == "ana"
        assert snapshot["pending"] == []
        await inbox.close()

    run(scenario())


def test_queue_seen_and_cursor(make_inbox):
    async def scenario():
        inbox = make_inbox()
        assert await inbox.unseen(["1", "2"]) == ["1", "2"]
        await inbox.mark_seen(["1"], 0)
        assert await inbox.unseen(["1", "2"]) == ["2"]
        assert await inbox.get_cursor() is None
        await inbox.set_cursor("token")
        assert await inbox.get_cursor() == "token"
        await inbox.set_cursor(None)
        assert await inbox.get_cursor() is None
        await inbox.close()

    run(scenario())


# Watcher ----------------------------------------------------------------------


class FakeClient:
    """Folder 56 e histórico roteirizados; sem HTTP."""

    def __init__(self):
        self.paused = None
        self.updates: list = []
        self.histories: dict[str, list[dict]] = {}
        self.calls: list = []

    async def connection_updates(self, sync_token=None, limit=36):
        self.calls.append(("updates", sync_token))
        step = self.updates.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

    async def messages(self, person_id, limit, before=None, cursor=None):
        self.calls.append(("messages", person_id))
        history = self.histories[person_id]
        if isinstance(history, Exception):
            raise history
        return {"chat_instance": {"uid": person_id}, "messages": history}


def chat(uid, sender, text="oi", **extra):
    return {
        "uid": uid,
        "from_person_id": sender,
        "mssg": text,
        "message_type": 1,
        "date_created": int(uid),
        **extra,
    }


def listing(users, sync="sync-1", delay=1):
    return {
        "section": [{"users": users, "last_block": True}],
        "sync_token": sync,
        "delay_sec": delay,
    }


def test_watcher_enqueues_unanswered_tail_and_dedupes():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(0, 0, LEASE)
        watcher = Watcher(client, inbox, backfill=0)
        client.histories["ana"] = [
            chat("100", "ana", "primeira"),
            chat("110", "me", "resposta"),
            chat("120", "ana", "deu match", message_type=22, allow_reply=False),
            chat("130", "ana", "apagada", deleted=True),
            chat("140", "ana", "tudo bem?"),
            chat("150", "ana", "?"),
        ]
        client.updates = [
            listing(
                [
                    {"user_id": "ana", "name": "Ana", "is_unread": True},
                    {"user_id": "lida", "name": "Lida"},
                ]
            ),
            listing(
                [{"user_id": "ana", "unread_messages_count": 1}],
                sync="sync-2",
                delay=10,
            ),
        ]
        assert await watcher.poll_once() == 1
        # Só a conversa não lida tem o histórico consultado.
        assert client.calls == [("updates", None), ("messages", "ana")]
        assert await inbox.get_cursor() == "sync-1"
        job = await inbox.claim(time.time_ns() // 10**6)
        assert [m["id"] for m in job["messages"]] == ["140", "150"]
        assert job["name"] == "Ana"
        await inbox.ack("ana", job["claim_id"])

        client.histories["ana"].append(chat("160", "ana", "oi??"))
        assert await watcher.poll_once() == 10
        assert client.calls[-2] == ("updates", "sync-1")
        assert await inbox.get_cursor() == "sync-2"
        job = await inbox.claim(time.time_ns() // 10**6)
        assert [m["id"] for m in job["messages"]] == ["160"]
        assert watcher.enqueued == 3

    run(scenario())


def test_watcher_catches_message_already_read_elsewhere():
    """A titular abriu a conversa no celular antes do ciclo: is_unread volta
    falso, mas a prévia mudou, então o histórico é lido e a cauda entra."""

    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(0, 0, LEASE)
        watcher = Watcher(client, inbox, backfill=0)
        client.histories["joao"] = [
            chat("100", "me", "oi"),
            chat("110", "joao", "e aí"),
        ]
        client.updates = [
            listing([{"user_id": "joao", "display_message": "e aí"}]),
            # Online/offline e afins: prévia igual, nada a ler.
            listing([{"user_id": "joao", "display_message": "e aí"}], sync="sync-2"),
            listing([{"user_id": "joao", "display_message": "em kkk?"}], sync="sync-3"),
        ]
        await watcher.poll_once()
        await watcher.poll_once()
        assert ("messages", "joao") not in client.calls
        client.histories["joao"].append(chat("120", "joao", "em kkk?"))
        await watcher.poll_once()
        assert client.calls[-1] == ("messages", "joao")
        job = await inbox.claim(time.time_ns() // 10**6)
        assert [m["id"] for m in job["messages"]] == ["110", "120"]

    run(scenario())


def test_watcher_cancels_answered_and_deleted_conversations():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(60, 120, LEASE)
        watcher = Watcher(client, inbox)
        client.histories["ana"] = [chat("1", "ana")]
        client.histories["bia"] = [chat("2", "bia")]
        client.updates = [
            listing(
                [
                    {"user_id": "ana", "is_unread": True},
                    {"user_id": "bia", "is_unread": True},
                ]
            ),
            # Ana foi respondida pelo celular (não lida = false, mas há job).
            listing(
                [{"user_id": "ana"}, {"user_id": "bia", "is_deleted": True}],
                sync="sync-2",
            ),
        ]
        await watcher.poll_once()
        assert await inbox.has_pending("ana") and await inbox.has_pending("bia")
        client.histories["ana"].append(chat("3", "me", "respondi"))
        await watcher.poll_once()
        assert not await inbox.has_pending("ana")
        assert not await inbox.has_pending("bia")

    run(scenario())


def test_watcher_skips_broken_conversation_and_resets_expired_token():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(0, 0, LEASE)
        watcher = Watcher(client, inbox)
        client.histories["quebrada"] = ApiError("BADOO_REQUEST_REJECTED", "x")
        client.histories["ana"] = [chat("1", "ana")]
        client.updates = [
            listing(
                [
                    {"user_id": "quebrada", "is_unread": True},
                    {"user_id": "ana", "is_unread": True},
                ]
            ),
            ApiError("BADOO_REQUEST_REJECTED", "token expirado"),
        ]
        await watcher.poll_once()
        assert await inbox.has_pending("ana")
        with pytest.raises(ApiError):
            await watcher.poll_once()
        assert await inbox.get_cursor() is None

        # Timeout numa conversa: não avança o token, o ciclo repete depois.
        client.histories["ana"] = ApiError("UPSTREAM_TIMEOUT", "lento", 504)
        client.updates = [listing([{"user_id": "ana", "is_unread": True}], sync="novo")]
        with pytest.raises(ApiError):
            await watcher.poll_once()
        assert await inbox.get_cursor() is None

    run(scenario())


def test_watcher_loop_stops_calling_while_client_is_paused():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(0, 0, LEASE)
        client.paused = ApiError("BADOO_ACTION_REQUIRED", "captcha", 503)
        sleeps = []

        async def fake_sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) >= 3:
                raise asyncio.CancelledError

        watcher = Watcher(client, inbox, sleep=fake_sleep)
        with pytest.raises(asyncio.CancelledError):
            await watcher.run()
        assert client.calls == []
        assert watcher.status()["state"] == "paused"
        assert watcher.status()["last_error"] == "BADOO_ACTION_REQUIRED"

    run(scenario())


def test_connection_updates_payload_and_registers_ids():
    async def scenario():
        upstream = FakeBadoo()
        settings = Settings(
            access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0
        )
        client = BadooClient(settings, httpx.MockTransport(upstream))
        await client.connection_updates(None)
        await client.connection_updates("sync-token")
        await client.close()
        lists = [
            body["body"][0]["server_get_user_list"]
            for command, body in upstream.calls
            if command == "SERVER_GET_USER_LIST"
        ]
        assert lists[0]["direction"] == 1 and "sync_token" not in lists[0]
        assert lists[1]["direction"] == 2 and lists[1]["sync_token"] == "sync-token"
        assert lists[1]["include_transient"] is False
        assert all(item["folder_id"] == 56 for item in lists)
        assert lists[0]["user_field_filter"]["projection"] == WATCH_PROJECTION
        assert "fixture-connection" in client.connection_ids

    run(scenario())


# Rotas ------------------------------------------------------------------------


@pytest.fixture
def api():
    settings = Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0)
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        yield client


def test_inbox_routes_claim_ack_release(api):
    status = api.get("/api/v1/inbox").json()
    assert status["backend"] == "memory"
    assert status["watcher"]["state"] == "disabled"
    assert api.post("/api/v1/inbox/claim").status_code == 204

    inbox = api.app.state.inbox
    run(inbox.push("ana", "Ana", [msg("1", "olá")], 0))
    pending = api.get("/api/v1/inbox").json()["pending"]
    assert pending[0]["person_id"] == "ana" and pending[0]["messages"] == 1

    job = api.post("/api/v1/inbox/claim").json()
    assert job["messages"][0]["text"] == "olá"
    ref = {"person_id": "ana", "claim_id": job["claim_id"]}
    assert api.post("/api/v1/inbox/release", json={**ref, "retry_in": 0}).json() == {
        "ok": True
    }
    stale = api.post("/api/v1/inbox/ack", json=ref)
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "CLAIM_NOT_FOUND"

    job = api.post("/api/v1/inbox/claim").json()
    assert job["attempts"] == 2
    ack = api.post(
        "/api/v1/inbox/ack", json={"person_id": "ana", "claim_id": job["claim_id"]}
    )
    assert ack.json() == {"ok": True}
    assert api.get("/api/v1/inbox").json()["processing"] == []

    # Nota do juiz: 0 a 10.
    ok = api.post("/api/v1/inbox/priority", json={"person_id": "ana", "score": 8})
    assert ok.json() == {"ok": True} and inbox.priority == {"ana": 8}
    bad = api.post("/api/v1/inbox/priority", json={"person_id": "ana", "score": 11})
    assert bad.status_code == 422


def test_inbox_routes_require_operator(api):
    api.headers.pop("Authorization")
    assert api.get("/api/v1/inbox").status_code == 401
    assert api.post("/api/v1/inbox/claim").status_code == 401


def test_watcher_settings_validation():
    with pytest.raises(ValueError):
        Settings(watcher_poll=5)
    with pytest.raises(ValueError):
        Settings(watcher_debounce=600, watcher_max_wait=300)
    with pytest.raises(ValueError):
        Settings(redis_url="http://localhost")


def test_lifespan_starts_and_stops_watcher():
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        watcher_enabled=True,
    )
    upstream = FakeBadoo()
    with TestClient(create_app(settings, httpx.MockTransport(upstream))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        for _ in range(50):
            if client.get("/api/v1/inbox").json()["watcher"]["polls"]:
                break
            time.sleep(0.05)
        status = client.get("/api/v1/inbox").json()["watcher"]
        assert status["state"] == "running" and status["polls"] == 1
        watcher = client.app.state.watcher
    assert watcher.task is None and watcher.state == "stopped"
    assert "SERVER_GET_CHAT_MESSAGES" in [c for c, _ in upstream.calls]


def test_watcher_backfill_checks_recent_read_conversations():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(0, 0, 60)
        watcher = Watcher(client, inbox, backfill=2)
        # Lida no celular e sem resposta: só a carga inicial encontra.
        client.histories["lida"] = [chat("1", "lida", "oi, sumiu?")]
        client.histories["respondida"] = [chat("2", "resp"), chat("3", "me")]
        client.updates = [
            listing(
                [
                    {"user_id": "lida"},
                    {"user_id": "respondida"},
                    {"user_id": "antiga"},
                ]
            ),
            listing([{"user_id": "lida"}], sync="sync-2"),
        ]
        await watcher.poll_once()
        assert [c for c in client.calls if c[0] == "messages"] == [
            ("messages", "lida"),
            ("messages", "respondida"),
        ]
        assert await inbox.has_pending("lida")
        assert not await inbox.has_pending("respondida")
        # Depois da carga, conversa lida só é relida se tiver job pendente.
        calls = len(client.calls)
        await watcher.poll_once()
        assert client.calls[calls:] == [("updates", "sync-1"), ("messages", "lida")]
        assert watcher.enqueued == 1

    run(scenario())


# Varredura ----------------------------------------------------------------------


class SweepClient(FakeClient):
    """Barra de matches (49) e conversas (56), com histórico por pessoa."""

    def __init__(self, matches, conversations):
        super().__init__()
        self.lists = {49: matches, 56: conversations}

    async def users(self, folder, limit, cursor, offset):
        self.calls.append(("users", folder))
        return listing(self.lists[folder])


def test_sweep_enqueues_openers_and_unanswered_even_if_seen(make_inbox):
    from backend.badoo_api.inbox.sweep import Sweeper

    async def scenario():
        inbox = make_inbox()
        client = SweepClient(
            matches=[{"user_id": "nova", "name": "Nova"}, {"user_id": "ana"}],
            conversations=[
                {"user_id": "ana", "name": "Ana"},
                {"user_id": "bia", "name": "Bia"},
                {"user_id": "caio", "name": "Caio"},
                {"user_id": "duda", "is_deleted": True},
            ],
        )
        client.histories = {
            "nova": [],
            "ana": [chat("1", "me"), chat("2", "ana", "e aí?")],
            "bia": [chat("3", "bia"), chat("4", "me", "respondi")],
            "caio": [chat("5", "caio", "sumiu?")],
        }
        # A mensagem de Ana já tinha sido enfileirada (e o rascunho ignorado).
        await inbox.mark_seen(["2"], 0)
        sweeper = Sweeper(client, inbox)
        sweeper.start(matches=True, unanswered=True, limit=50)
        await sweeper.task
        status = sweeper.status()
        assert status["state"] == "done"
        assert (status["checked"], status["openers"], status["replies"]) == (4, 1, 2)
        assert status["skipped"] == 1  # Bia: a última fala é sua
        assert ("messages", "duda") not in client.calls  # apagada

        jobs = {}
        while job := await inbox.claim(10**14):
            jobs[job["person_id"]] = job
            await inbox.ack(job["person_id"], job["claim_id"])
        assert set(jobs) == {"nova", "ana", "caio"}
        assert jobs["nova"]["messages"] == [] and jobs["nova"]["name"] == "Nova"
        assert [m["id"] for m in jobs["ana"]["messages"]] == ["2"]
        assert [m["text"] for m in jobs["caio"]["messages"]] == ["sumiu?"]

        # Só aberturas; e uma por vez.
        sweeper.start(matches=True, unanswered=False, limit=50)
        with pytest.raises(Exception, match="SWEEP_RUNNING"):
            sweeper.start(matches=True, unanswered=True, limit=50)
        await sweeper.task
        assert (sweeper.status()["openers"], sweeper.status()["replies"]) == (1, 0)
        await inbox.close()

    run(scenario())


def test_sweep_stops_when_client_pauses():
    from backend.badoo_api.inbox.sweep import Sweeper

    async def scenario():
        client = SweepClient([], [{"user_id": "ana"}, {"user_id": "bia"}])
        client.histories = {"ana": [chat("1", "ana")], "bia": [chat("2", "bia")]}
        inbox = MemoryInbox(DEBOUNCE, MAX_WAIT, LEASE)
        sweeper = Sweeper(client, inbox)
        original = client.messages

        async def pause_after_first(person_id, *args, **kwargs):
            result = await original(person_id, *args, **kwargs)
            client.paused = type("Paused", (), {"code": "CAPTCHA_REQUIRED"})()
            return result

        client.messages = pause_after_first
        sweeper.start(matches=False, unanswered=True, limit=50)
        await sweeper.task
        status = sweeper.status()
        assert status["state"] == "stopped" and status["error"] == "CAPTCHA_REQUIRED"
        assert status["checked"] == 1
        with pytest.raises(Exception, match="BADOO_PAUSED"):
            sweeper.start(matches=False, unanswered=True, limit=50)

    run(scenario())


def test_watcher_keeps_opener_job_for_empty_conversation():
    async def scenario():
        client, inbox = FakeClient(), MemoryInbox(60, 120, LEASE)
        watcher = Watcher(client, inbox)
        await inbox.push("nova", "Nova", [], 0)
        client.histories["nova"] = []
        client.updates = [listing([{"user_id": "nova"}])]
        await watcher.poll_once()
        assert await inbox.has_pending("nova")

    run(scenario())


def test_sweep_route(api):
    status = api.get("/api/v1/inbox").json()
    assert status["sweep"]["state"] == "idle"
    bad = api.post("/api/v1/inbox/sweep", json={"limit": 0})
    assert bad.status_code == 422
