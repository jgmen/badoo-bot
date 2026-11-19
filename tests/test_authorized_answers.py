"""Integração das orientações com seleção, redação, revisão e revogação."""

import asyncio

import httpx
import pytest
from fastapi.testclient import TestClient

from agent import answers, prompts
from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.answers import AuthorizedAnswer
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo
from tests.test_agent import env, job  # noqa: F401 - fixture compartilhada


def card(key="city", **changes):
    return AuthorizedAnswer(
        **{
            "id": key,
            "title": key,
            "situation": "Perguntam de onde sou",
            "information": "Moro em Recife",
            "conditions": "Não informar endereço",
            "review": False,
            **changes,
        }
    ).model_dump()


def test_answers_routes_validation_and_auth(redis_url):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        assert client.get("/api/v1/agent/answers").status_code == 401
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        assert client.put("/api/v1/agent/answers", json={"items": []}).is_success
        items = [card(), card("pix", kind="exact", information="secret-key")]
        assert (
            client.put("/api/v1/agent/answers", json={"items": items}).json()["items"]
            == items
        )
        assert client.get("/api/v1/agent/answers").json()["items"] == items
        assert (
            client.put(
                "/api/v1/agent/answers", json={"items": [card(), card()]}
            ).status_code
            == 422
        )
        assert (
            client.put(
                "/api/v1/agent/answers", json={"items": [{**card(), "title": " "}]}
            ).status_code
            == 422
        )
        assert (
            client.put(
                "/api/v1/agent/answers", json={"items": [{**card(), "id": "BAD ID"}]}
            ).status_code
            == 422
        )
        # Erro de validação não altera o catálogo salvo.
        assert client.get("/api/v1/agent/answers").json()["items"] == items
        assert client.put("/api/v1/agent/answers", json={"items": []}).is_success


def test_contextual_selection_exact_values_and_revocation(env):
    async def run():
        worker, api, llm, drafts, redis = await env(
            "Sou de Recife. Meu Pix é {{authorized:pix}}. Vamos conversar mais antes kk\n[POR_QUE: respondeu às perguntas]"
        )
        store = worker.deps.agent_store
        cards = [
            card(),
            card("pix", kind="exact", information="key-with-$-and-\\"),
            card("meet", information="Prefiro conversar mais antes de sair"),
            card("off", enabled=False, information="DISABLED-SECRET"),
        ]
        await store.save_authorized_answers(cards)
        llm.reading["authorized_topics"] = ["city", "pix", "meet"]
        # Mesmo em automático, valor exato precisa de revisão.
        await store.update({"review_mode": "auto"})
        api.jobs.append(job())
        await worker.step()
        draft = await drafts.get("ana")
        assert draft["flag"] == "attention" and draft["status"] == "pending"
        assert api.sent == []
        assert "key-with-$-and-\\" in draft["text"]
        assert [a["id"] for a in draft["authorized_answers"]] == ["city", "pix", "meet"]
        system = llm.chats[-1][0]["content"]
        assert "{{authorized:pix}}" in system
        assert "key-with-$-and-\\" not in system and "DISABLED-SECRET" not in system
        reader_prompt = next(p for s, p in llm.prompts if s == prompts.READER_SYSTEM)
        assert "authorized_topics" in reader_prompt
        assert "key-with-$-and-\\" not in reader_prompt
        assert (
            len([s for s, _, _ in llm.structured_calls if s == prompts.READER_SYSTEM])
            == 1
        )
        # Revogar após criar o rascunho impede envio do dado antigo mesmo se aprovado.
        await store.save_authorized_answers([])
        await drafts.decide("ana", "c1", "approve", None, 1)
        await worker.step()
        assert api.sent == []
        assert (await drafts.get("ana"))["status"] == "superseded"
        await redis.aclose()

    asyncio.run(run())


@pytest.mark.parametrize("topics", [["invented"], None, "city"])
def test_invalid_selection_never_auto_sends(env, topics):
    async def run():
        worker, api, llm, drafts, redis = await env()
        await worker.deps.agent_store.save_authorized_answers([card()])
        await worker.deps.agent_store.update({"review_mode": "auto"})
        if topics is not None:
            llm.reading["authorized_topics"] = topics
        api.jobs.append(job())
        await worker.step()
        assert (await drafts.get("ana"))["flag"] == "attention"
        assert api.sent == []
        await redis.aclose()

    asyncio.run(run())


def test_guidance_can_use_existing_auto_flow(env):
    async def run():
        worker, api, llm, drafts, redis = await env("Sou de Recife, e você?")
        await worker.deps.agent_store.save_authorized_answers([card()])
        await worker.deps.agent_store.update({"review_mode": "auto"})
        llm.reading["authorized_topics"] = ["city"]
        api.jobs.append(job())
        await worker.step()
        assert api.sent == [("ana", "Sou de Recife, e você?")]
        assert (await drafts.get("ana"))["status"] == "sent"
        await redis.aclose()

    asyncio.run(run())


def test_photo_review_and_untrusted_exact_tokens():
    assert answers.finalize("Aqui está {{authorized:unknown}}", [card()])[0] == ""
    assert answers.finalize("{{authorized:pix", [card()])[0] == ""
    photo = card("photo", kind="photo_request")
    assert "manualmente" in answers.finalize("Vou escolher uma foto", [photo])[1]
    assert "nunca afirme" in answers.context([photo])
    text, reason, _ = answers.finalize(
        "{{authorized:pix}}", [card("pix", kind="exact", information="x" * 1001)]
    )
    assert text == "" and reason


def test_lab_cannot_apply_version_with_revoked_information(redis_url):
    from backend.badoo_api.inbox.lab import LabStore

    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        store = client.app.state.drafts
        lab = LabStore(store.redis)
        client.put("/api/v1/agent/answers", json={"items": [card()]})
        client.portal.call(
            store.publish,
            {
                "person_id": "ana",
                "draft_id": "v1",
                "thread_id": "thread",
                "text": "Rascunho anterior",
                "created_at": 1,
            },
        )
        source = client.portal.call(
            lab.add_version,
            "ana",
            {
                "kind": "preview",
                "text": "Moro em Recife",
                "created_at": 1,
                "answers_version": answers.version([card()]),
                "authorized_answers": [{"id": "city", "title": "city"}],
            },
        )
        payload = {
            "person_id": "ana",
            "draft_id": "v1",
            "version_id": source["version_id"],
            "text": "texto do cliente",
        }
        applied = client.post("/api/v1/drafts/replace", json=payload)
        assert applied.is_success
        assert applied.json()["text"] == "Moro em Recife"
        assert applied.json()["authorized_answers"][0]["id"] == "city"
        client.put("/api/v1/agent/answers", json={"items": []})
        assert client.post("/api/v1/drafts/replace", json=payload).status_code == 409
