"""Laboratório: versões geradas e prévias com o modelo atual (nunca enviadas)."""

import asyncio
import time

import httpx
from redis import asyncio as aioredis
from fastapi.testclient import TestClient

from agent import prompts
from agent.graph import build_graph
from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.lab import LabStore
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo
from tests.test_agent import analyses, env, job  # noqa: F401 - fixture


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
        assert analyses(llm, calls) == []  # mesmo modelo: cache reaproveitado

        await lab.request("ana", True, 2)
        await worker.step()
        systems = analyses(llm, calls)
        assert prompts.PERSON_SYSTEM in systems and prompts.PERSONA_SYSTEM in systems
        assert prompts.JUDGE_SYSTEM in systems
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

        # O que refazer e para onde: prévia ou novo rascunho.
        [scoped] = client.post(
            "/api/v1/agent/regenerate",
            json={"person_ids": ["ana"], "scope": "judge", "target": "draft"},
        ).json()
        assert (scoped["scope"], scoped["target"], scoped["fresh"]) == (
            "judge",
            "draft",
            False,
        )
        client.delete(f"/api/v1/agent/regenerate/{scoped['request_id']}")
        for bad in ({"scope": "tudo"}, {"target": "enviar"}):
            response = client.post(
                "/api/v1/agent/regenerate", json={"person_ids": ["ana"], **bad}
            )
            assert response.status_code == 422

        # Usar uma versão no rascunho pendente: troca o texto, sem enviar.
        drafts = client.app.state.drafts

        async def pending():
            await drafts.publish(
                {
                    "draft_id": "d9",
                    "thread_id": "ana:d9",
                    "person_id": "ana",
                    "text": "antigo",
                    "flag": "attention",
                    "reason": "x",
                    "created_at": 1,
                }
            )

        client.portal.call(pending)
        replaced = client.post(
            "/api/v1/drafts/replace",
            json={
                "person_id": "ana",
                "draft_id": "d9",
                "text": "versão escolhida",
                "why": "do laboratório",
            },
        ).json()
        assert replaced["text"] == "versão escolhida" and replaced["flag"] == "ok"
        assert replaced["why"] == "do laboratório" and replaced["status"] == "pending"
        stale = client.post(
            "/api/v1/drafts/replace",
            json={"person_id": "ana", "draft_id": "outro", "text": "x"},
        )
        assert stale.status_code == 409

        versions = client.get("/api/v1/agent/people/ana/versions").json()
        assert versions[0]["model"] == "m1" and versions[0]["kind"] == "draft"
        assert client.delete("/api/v1/agent/people/ana/versions").json() == {"ok": True}
        assert client.get("/api/v1/agent/people/ana/versions").json() == []


def test_preview_does_not_touch_conversation_state_or_priority(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        api.jobs.append(job("c1"))
        await worker.step()
        saved = await worker.deps.profiler.conversation_state("ana")
        api.priorities.clear()

        llm.reading.update(fase="esfriando")
        await lab.request("ana", False, 1)
        await worker.step()
        preview = (await lab.versions("ana"))[0]
        assert preview["kind"] == "preview" and preview["mode"] == "recuo"
        assert await worker.deps.profiler.conversation_state("ana") == saved
        assert api.priorities == {}

        # Do zero: o estado da conversa também é apagado.
        await lab.request("ana", True, 2)
        await worker.step()
        assert await worker.deps.profiler.conversation_state("ana") is None
        await redis.aclose()

    asyncio.run(scenario())


def test_preview_is_reported_as_activity(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        api.jobs.append(job("c1"))
        await worker.step()
        await lab.request("ana", True, 1)
        await worker.step()
        preview = (await worker.deps.activity.store.recent())[0]
        assert preview["kind"] == "preview" and preview["outcome"] == "preview"
        assert preview["name"] == "Ana" and preview["fresh"] is True
        assert preview["stage"] == "record_preview"
        await redis.aclose()

    asyncio.run(scenario())


def test_each_scope_redoes_only_what_it_says(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        api.jobs.append(job("c1"))
        await worker.step()

        async def regen(scope):
            calls = len(llm.structured_calls)
            await lab.request("ana", False, 1, scope)
            await worker.step()
            preview = (await lab.versions("ana"))[0]
            assert preview["kind"] == "preview" and preview["scope"] == scope
            return [s for s, _, _ in llm.structured_calls[calls:]]

        # Só a resposta: nenhuma análise, nem o leitor (usa a última leitura).
        assert await regen("draft") == []
        # Leitura: só o leitor, sem o estado anterior.
        assert await regen("reading") == [prompts.READER_SYSTEM]
        reader_prompt = [p for s, p in llm.prompts if s == prompts.READER_SYSTEM][-1]
        assert "nenhum (primeira leitura)" in reader_prompt
        assert await regen("judge") == [prompts.JUDGE_SYSTEM, prompts.READER_SYSTEM]
        assert await regen("persona") == [
            prompts.PERSONA_SYSTEM,
            prompts.READER_SYSTEM,
        ]
        assert await regen("analysis") == [
            prompts.PERSON_SYSTEM,
            prompts.JUDGE_SYSTEM,
            prompts.PERSONA_SYSTEM,
            prompts.READER_SYSTEM,
        ]
        # Nada disso apagou o que ela já contou; "tudo" apaga.
        assert await worker.deps.profiler.conversation_state("ana") is not None
        everything = await regen("all")
        assert prompts.PERSON_SYSTEM in everything
        assert await worker.deps.profiler.conversation_state("ana") is None
        assert api.sent == []
        await redis.aclose()

    asyncio.run(scenario())


def test_regenerate_as_new_pending_draft_never_auto_sends(env):  # noqa: F811
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        lab = with_lab(worker, redis)
        api.jobs.append(job("c1"))
        await worker.step()
        first = await drafts.get("ana")

        await worker.deps.agent_store.update({"review_mode": "auto"})
        llm.reply = "Outra resposta melhor\n[POR_QUE: teste]"
        request = await lab.request("ana", False, 1, "draft", "draft")
        await worker.step()
        [pending] = await drafts.pending()
        assert pending["draft_id"] == f"regen-{request['request_id']}"
        assert pending["draft_id"] != first["draft_id"]
        assert pending["text"] == "Outra resposta melhor"
        assert pending["status"] == "pending" and api.sent == []
        assert worker.sleeps == []  # não entrou no envio automático
        version = (await lab.versions("ana"))[0]
        assert (version["kind"], version["scope"], version["target"]) == (
            "draft",
            "draft",
            "draft",
        )
        done = (await worker.deps.activity.store.recent())[0]
        assert (done["kind"], done["outcome"], done["target"]) == (
            "job",
            "draft",
            "draft",
        )

        # O rascunho antigo foi substituído; o novo, aprovado, é enviado.
        assert not await drafts.decide("ana", first["draft_id"], "approve", None, 1)
        assert await drafts.decide("ana", pending["draft_id"], "approve", None, 1)
        await worker.step()
        assert api.sent == [("ana", "Outra resposta melhor")]
        await redis.aclose()

    asyncio.run(scenario())


def test_requests_for_same_person_merge_to_the_deeper_scope(redis_url):
    from backend.badoo_api.inbox.lab import merge_scope

    assert merge_scope("draft", "judge") == "judge"
    assert merge_scope("judge", "persona") == "analysis"
    assert merge_scope("analysis", "reading") == "analysis"
    assert merge_scope(None, "draft") == "draft"

    async def scenario():
        redis = aioredis.from_url(redis_url, decode_responses=True)
        lab = LabStore(redis, prefix=f"test-lab:{time.time_ns()}:")
        first = await lab.request("ana", False, 1, "draft")
        same = await lab.request("ana", False, 2, "persona")
        assert same["request_id"] == first["request_id"] and same["scope"] == "persona"
        # Destino diferente é outro pedido.
        other = await lab.request("ana", False, 3, "draft", "draft")
        assert other["request_id"] != first["request_id"]
        assert (await lab.request("bia", True, 4))["scope"] == "all"
        await redis.aclose()

    asyncio.run(scenario())


def test_another_answer_sees_what_was_already_suggested(env):  # noqa: F811
    """Regressão: "Outra resposta" devolvia uma paráfrase da sugestão anterior
    (mesma entrada e, no ChatGPT, sem temperatura) e repetia a pergunta que o
    dono já tinha feito e o match ignorou."""

    async def scenario():
        worker, api, llm, drafts, redis = await env(
            reply="Boa noite! Você é de levar susto fácil com terror?"
        )
        lab = with_lab(worker, redis)
        llm.reading["pergunta_do_dono_pendente"] = (
            "qual filme de terror te deu mais medo?"
        )
        api.jobs.append(job("c1"))
        await worker.step()
        system = llm.chats[-1][0]["content"]
        assert (
            "Sua pergunta que ela ainda não respondeu: qual filme de terror" in system
        )
        assert "não repita nem reformule" in system
        assert "SUGESTÕES QUE O DONO JÁ VIU" not in system

        # Prévia: mesma entrada (comparação justa), sem as sugestões vistas.
        await lab.request("ana", False, 1, "draft")
        await worker.step()
        assert "SUGESTÕES QUE O DONO JÁ VIU" not in llm.chats[-1][0]["content"]

        llm.reply = "Boa noite! Bora falar de outra coisa: como foi seu dia?"
        await lab.request("ana", False, 2, "draft", "draft")
        await worker.step()
        system = llm.chats[-1][0]["content"]
        assert '- "Boa noite! Você é de levar susto fácil com terror?"' in system
        assert "Não parafraseie" in system

        # Segunda troca: as duas anteriores aparecem.
        llm.reply = "Terceira opção"
        await lab.request("ana", False, 3, "draft", "draft")
        await worker.step()
        system = llm.chats[-1][0]["content"]
        assert "susto fácil" in system and "como foi seu dia" in system
        assert (await drafts.get("ana"))["previous_texts"] == [
            "Boa noite! Você é de levar susto fácil com terror?",
            "Boa noite! Bora falar de outra coisa: como foi seu dia?",
        ]
        await redis.aclose()

    asyncio.run(scenario())
