"""Laboratório: versões geradas e prévias com o modelo atual (nunca enviadas)."""

import asyncio
import time

import httpx
from fastapi.testclient import TestClient

from agent import prompts
from agent.graph import build_graph
from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.lab import LabStore
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo
from tests.test_agent import env, job  # noqa: F401 - fixture


def with_lab(worker, redis):
    prefix = worker.deps.drafts.prefix
    worker.deps.lab = LabStore(redis, prefix=prefix)
    worker.preview_graph = build_graph(worker.deps, None, preview=True)
    return worker.deps.lab


def test_preview_records_version_without_touching_draft_or_sending(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        store = worker.deps.agent_store
        api.jobs.append(job("c1"))
        await worker.step()
        pending = await drafts.get("ana")
        [first] = await lab.versions("ana")
        assert first["kind"] == "draft" and first["text"] == pending["text"]
        assert (
            first["provider"] == "ollama"
            and first["model"] == worker.deps.settings.model
        )
        assert first["persona"] == "Leve, curioso sobre fotografia"

        # Modo automático ligado e outro modelo: a prévia continua sem envio.
        await store.update({"review_mode": "auto", "model": "outro:7b"})
        llm.reply = "Versão do outro modelo"
        request = await lab.request("ana", False, int(time.time() * 1000))
        assert (await lab.request("ana", True, 1))["request_id"] == request[
            "request_id"
        ]
        assert (await lab.pending())[0]["fresh"] is True  # pedidos se juntam
        assert await worker.step() is True
        preview, original = await lab.versions("ana")
        assert preview["kind"] == "preview" and preview["model"] == "outro:7b"
        assert preview["text"] == "Versão do outro modelo"
        assert preview["request_id"] == request["request_id"]
        assert original["version_id"] == first["version_id"]
        assert api.sent == []
        after = await drafts.get("ana")
        assert after["draft_id"] == pending["draft_id"] and after["status"] == "pending"
        assert await lab.pending() == []
        await redis.aclose()

    asyncio.run(scenario())


def test_fresh_preview_redoes_analysis_and_failures_are_recorded(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        api.jobs.append(job("c1"))
        await worker.step()
        calls = len(llm.structured_calls)

        await lab.request("ana", False, 1)
        await worker.step()
        assert len(llm.structured_calls) == calls  # mesmo modelo: cache reaproveitado

        await lab.request("ana", True, 2)
        await worker.step()
        systems = [s for s, _, _ in llm.structured_calls[calls:]]
        assert prompts.PERSON_SYSTEM in systems and prompts.PERSONA_SYSTEM in systems
        assert prompts.OWNER_SYSTEM not in systems  # só o cache da pessoa é apagado

        api.fail_profile = True
        await lab.request("ana", False, 3)
        await worker.step()
        failed = (await lab.versions("ana"))[0]
        assert failed["kind"] == "preview" and failed["text"] is None
        assert failed["error"] == "RuntimeError"
        assert await lab.pending() == []

        # Cancelar só vale para pedidos ainda na fila.
        queued = await lab.request("ana", False, 4)
        assert await lab.cancel(queued["request_id"]) is True
        assert await lab.next_request() is None
        await redis.aclose()

    asyncio.run(scenario())


def test_lab_routes(redis_url):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        redis = client.app.state.drafts.redis
        client.portal.call(redis.flushdb)
        store, lab = AgentStore(redis), LabStore(redis)
        client.portal.call(store.index_person, "ana", {"name": "Ana", "updated_at": 1})
        client.portal.call(
            lab.add_version,
            "ana",
            {"kind": "draft", "model": "m1", "text": "oi", "created_at": 1},
        )

        refused = client.post("/api/v1/agent/regenerate", json={"person_ids": ["zoe"]})
        assert refused.json()["error"]["code"] == "PERSON_NOT_ANALYZED"
        assert (
            client.post("/api/v1/agent/regenerate", json={"person_ids": []}).status_code
            == 422
        )

        queued = client.post(
            "/api/v1/agent/regenerate",
            json={"person_ids": ["ana", "ana"], "fresh": True},
        ).json()
        assert (
            len(queued) == 1
            and queued[0]["state"] == "queued"
            and queued[0]["fresh"] is True
        )
        assert [
            r["person_id"] for r in client.get("/api/v1/agent/regenerate").json()
        ] == ["ana"]
        rid = queued[0]["request_id"]
        assert client.delete(f"/api/v1/agent/regenerate/{rid}").json() == {"ok": True}
        assert client.delete(f"/api/v1/agent/regenerate/{rid}").status_code == 404
        assert client.get("/api/v1/agent/regenerate").json() == []

        versions = client.get("/api/v1/agent/people/ana/versions").json()
        assert versions[0]["model"] == "m1" and versions[0]["kind"] == "draft"
        assert client.delete("/api/v1/agent/people/ana/versions").json() == {"ok": True}
        assert client.get("/api/v1/agent/people/ana/versions").json() == []
