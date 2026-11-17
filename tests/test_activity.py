"""Atividade do agente: o que ele está fazendo, a fila e as últimas tarefas."""

import time

import httpx
from fastapi.testclient import TestClient

from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.activity import (
    ONLINE_MS,
    ActivityReporter,
    ActivityStore,
)
from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.lab import LabStore
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo


def now():
    return int(time.time() * 1000)


def test_activity_route_shows_current_task_queue_and_recent(redis_url):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        redis = client.app.state.drafts.redis
        inbox = client.app.state.inbox

        async def empty():
            await redis.flushdb()

        client.portal.call(empty)
        idle = client.get("/api/v1/agent/activity").json()
        assert idle["agent"]["online"] is False
        assert idle["current"] is None and idle["queue"] == []
        assert idle["sweep"]["state"] == "idle" and idle["recent"] == []
        assert idle["stages"]["write_draft"] == "Escrevendo o rascunho"

        reporter = ActivityReporter(ActivityStore(redis), now, {"model": "gpt-sol"})

        async def seed():
            await AgentStore(redis).index_person("bia", {"name": "Bia"})
            await reporter.begin("preview", "bia", "Bia", fresh=True)
            await reporter.stage("record_preview")
            await reporter.finish("preview")
            await reporter.begin("job", "ana", "Ana", messages=2)
            await reporter.stage("write_draft")
            await inbox.push("caio", "Caio", [{"id": "m1", "text": "oi"}], now())
            await inbox.push("nova", "Nova", [], now() - 60_000)
            await LabStore(redis).request("bia", False, now())

        client.portal.call(seed)
        busy = client.get("/api/v1/agent/activity").json()
        assert busy["agent"]["online"] is True and busy["agent"]["model"] == "gpt-sol"
        current = busy["current"]
        assert (current["kind"], current["name"], current["stage"]) == (
            "job",
            "Ana",
            "write_draft",
        )
        assert current["stage_label"] == "Escrevendo o rascunho"
        queue = {item["person_id"]: item for item in busy["queue"]}
        assert queue["caio"]["state"] == "waiting" and queue["caio"]["messages"] == 1
        assert queue["nova"]["messages"] == 0
        assert queue["bia"]["kind"] == "preview" and queue["bia"]["name"] == "Bia"
        [done] = busy["recent"]
        assert (done["kind"], done["outcome"], done["fresh"]) == (
            "preview",
            "preview",
            True,
        )

        # Sem batimento recente, o agente aparece parado e sem tarefa atual.
        async def stale():
            state = await reporter.store.read()
            state["heartbeat_at"] = now() - ONLINE_MS - 1000
            await reporter.store.write(state)

        client.portal.call(stale)
        offline = client.get("/api/v1/agent/activity").json()
        assert offline["agent"]["online"] is False and offline["current"] is None
        assert len(offline["queue"]) == 3

        client.headers.pop("Authorization")
        assert client.get("/api/v1/agent/activity").status_code == 401
