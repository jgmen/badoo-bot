"""Fotos autorizadas: catálogo, análise, escolha pelo redator e envio no chat."""

import asyncio
import io
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from agent import answers
from agent.photos import analyze
from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.photos import PhotoLibrary, digest
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo
from tests.test_agent import env, job  # noqa: F401 - fixture compartilhada
from tests.test_authorized_answers import card


def jpeg(color="red") -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (40, 30), color).save(out, "JPEG")
    return out.getvalue()


def library(tmp_path, **entries) -> PhotoLibrary:
    lib = PhotoLibrary(tmp_path)
    items = []
    for key, (color, enabled) in entries.items():
        data = jpeg(color)
        (tmp_path / f"{key}.jpg").write_bytes(data)
        items.append(
            {
                "id": key,
                "file": f"{key}.jpg",
                "sha256": digest(data),
                "description": f"Foto {key}",
                "enabled": enabled,
            }
        )
    lib.save(items)
    return lib


@pytest.fixture
def api(tmp_path):
    upstream = FakeBadoo()
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        photos_dir=str(tmp_path),
    )
    with TestClient(create_app(settings, httpx.MockTransport(upstream))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        yield client, upstream


def test_send_photo_uploads_then_sends_multimedia_message(api, tmp_path):
    client, upstream = api
    library(tmp_path, praia=("blue", True), off=("red", False))
    payload = {"person_id": "fixture-connection", "photo_id": "praia"}
    assert client.post("/api/v1/messages/photo", json=payload).status_code == 404
    client.get("/api/v1/connections")
    result = client.post("/api/v1/messages/photo", json=payload)
    assert result.is_success, result.text
    assert result.json()["kind"] == 19
    assert len(upstream.uploads) == 1 and jpeg("blue") in upstream.uploads[0]
    # Só o endpoint tipo 5 de host Badoo, promovido a HTTPS.
    endpoints = client.app.state.badoo.endpoints
    assert endpoints[5] == "https://usc1.badoo.com/upload/chat-photo.phtml"
    assert 9 not in endpoints

    for photo_id, code in (
        ("off", "PHOTO_NOT_AUTHORIZED"),
        ("nada", "PHOTO_NOT_AUTHORIZED"),
    ):
        answer = client.post(
            "/api/v1/messages/photo",
            json={"person_id": "fixture-connection", "photo_id": photo_id},
        )
        assert answer.status_code == 409 and answer.json()["error"]["code"] == code
    # Arquivo trocado depois da análise não sai.
    (tmp_path / "praia.jpg").write_bytes(jpeg("green"))
    changed = client.post("/api/v1/messages/photo", json=payload)
    assert changed.json()["error"]["code"] == "PHOTO_CHANGED"
    assert len(upstream.uploads) == 1
    bad = client.post(
        "/api/v1/messages/photo",
        json={"person_id": "fixture-connection", "photo_id": "../x"},
    )
    assert bad.status_code == 422


def test_photo_library_routes(api, tmp_path):
    client, _ = api
    library(tmp_path, praia=("blue", True))
    (tmp_path / "nova.png").write_bytes(jpeg())
    (tmp_path / "notas.txt").write_text("x")
    view = client.get("/api/v1/agent/photos").json()
    assert [i["id"] for i in view["items"]] == ["praia"]
    assert view["pending"] == ["nova.png"]
    image = client.get("/api/v1/agent/photos/praia/image")
    assert image.headers["content-type"] == "image/jpeg"
    assert image.content == jpeg("blue")
    assert client.get("/api/v1/agent/photos/nada/image").status_code == 404
    edited = client.patch(
        "/api/v1/agent/photos/praia",
        json={"enabled": False, "description": "Na praia de dia"},
    ).json()
    assert edited["items"][0]["enabled"] is False
    assert PhotoLibrary(tmp_path).get("praia")["description"] == "Na praia de dia"
    # Desativada ainda aparece para o operador, mas não é enviada.
    assert client.get("/api/v1/agent/photos/praia/image").is_success


def test_analyze_describes_new_files_and_keeps_existing(tmp_path):
    lib = library(tmp_path, praia=("blue", True))
    lib.save([{**lib.get("praia"), "enabled": False, "description": "Editada"}])
    (tmp_path / "Selfie Espelho.PNG").write_bytes(jpeg("white"))

    class Vision:
        provider, vision_model = "ollama", "visao:1b"
        calls = []

        async def structured(self, system, prompt, schema, images, temperature):
            self.calls.append(prompt)
            return {"descricao": " Selfie no espelho  ", "etiquetas": ["Selfie", " "]}

    vision = Vision()
    result = asyncio.run(analyze(lib, vision, 64))
    assert result["analyzed"] == ["Selfie Espelho.PNG"] and result["kept"] == 1
    new = lib.get("selfie-espelho")
    assert new["description"] == "Selfie no espelho" and new["tags"] == ["selfie"]
    assert new["enabled"] and new["analyzed_by"] == "ollama:visao:1b"
    # A descrição editada e a escolha de desativar ficam.
    assert lib.get("praia")["description"] == "Editada"
    assert not lib.get("praia")["enabled"]
    (tmp_path / "praia.jpg").unlink()
    result = asyncio.run(analyze(lib, vision, 64, force=True))
    assert result["removed"] == ["praia.jpg"] and len(vision.calls) == 2


def test_allowed_photos_and_markers():
    lib = [
        {"id": "praia", "description": "Na praia", "enabled": True},
        {"id": "pet", "description": "Com o cachorro", "enabled": True},
        {"id": "off", "description": "x", "enabled": False},
    ]
    request = card("foto", kind="photo_request")
    dog = card("dog", photos=["pet", "off"])
    assert [p["id"] for p in answers.allowed_photos([request], lib)] == ["praia", "pet"]
    assert [p["id"] for p in answers.allowed_photos([dog], lib)] == ["pet"]
    assert answers.allowed_photos([card()], lib) == []
    # Orientações salvas antes do campo photos continuam valendo.
    legacy = {k: v for k, v in card().items() if k != "photos"}
    assert answers.allowed_photos([legacy], lib) == []

    options = answers.allowed_photos([dog], lib)
    text, reason, photos = answers.finalize(
        "Esse é o Thor {{photo:pet}}", [dog], options
    )
    assert text == "Esse é o Thor" and reason is None
    assert photos == [{"id": "pet", "description": "Com o cachorro"}]
    for bad in ("{{photo:praia}}", "{{photo:off}}", "{{photo:pet"):
        assert answers.finalize(f"Olha {bad}", [dog], options)[:2][0] == ""
    many = answers.allowed_photos([request], lib)
    assert (
        answers.finalize("{{photo:praia}} {{photo:pet}}", [request], many, 1)[0] == ""
    )
    assert "nenhuma foto" in answers.finalize("Depois mando", [request], [])[1]
    assert "sem foto" in answers.finalize("Depois mando", [request], many)[1]
    context = answers.photo_context(options, {"pet"}, 2)
    assert '"ja_enviada_a_esta_pessoa": true' in context and "{{photo:ID}}" in context


def test_agent_attaches_and_sends_authorized_photo(env, tmp_path):  # noqa: F811
    async def run():
        worker, api, llm, drafts, redis = await env(
            "Claro! Esse é o Thor {{photo:pet}}\n[POR_QUE: pediu foto do cachorro]"
        )
        lib = library(tmp_path, pet=("brown", True), praia=("blue", True))
        lib.save([{**i, "description": f"Descrição {i['id']}"} for i in lib.items()])
        worker.deps.settings = replace(worker.deps.settings, photos_dir=str(tmp_path))
        store = worker.deps.agent_store
        await store.save_authorized_answers([card("dog", photos=["pet"])])
        await store.update({"review_mode": "auto"})
        llm.reading["authorized_topics"] = ["dog"]
        api.jobs.append(job())
        await worker.step()

        system = llm.chats[-1][0]["content"]
        assert "Descrição pet" in system and "Descrição praia" not in system
        draft = await drafts.get("ana")
        assert draft["status"] == "sent", draft
        assert api.sent == [("ana", "Claro! Esse é o Thor")]
        assert api.photos == [("ana", "pet")]
        assert await store.photos_sent("ana") == ["pet"]
        await redis.aclose()

    asyncio.run(run())


def test_operator_can_drop_photo_and_failures_are_reported(env, tmp_path):  # noqa: F811
    async def run():
        worker, api, llm, drafts, redis = await env(
            "Tenho sim {{photo:praia}}\n[POR_QUE: pediu foto]"
        )
        library(tmp_path, praia=("blue", True))
        worker.deps.settings = replace(worker.deps.settings, photos_dir=str(tmp_path))
        store = worker.deps.agent_store
        await store.save_authorized_answers(
            [card("foto", kind="photo_request", review=True)]
        )
        llm.reading["authorized_topics"] = ["foto"]
        api.jobs.append(job())
        await worker.step()
        draft = await drafts.get("ana")
        assert draft["flag"] == "attention" and "confira a foto" in draft["reason"]
        assert draft["photos"] == [{"id": "praia", "description": "Foto praia"}]

        # Aprovar sem a foto: só o texto sai.
        await drafts.decide("ana", "c1", "approve", None, 1, photos=[])
        await worker.step()
        assert api.sent == [("ana", "Tenho sim")] and api.photos == []

        # Nova rodada: a foto falha no backend e o status conta isso.
        api.fail_photos.add("praia")
        api.jobs.append(job("c2"))
        await worker.step()
        draft = await drafts.get("ana")
        await drafts.decide("ana", draft["draft_id"], "approve", None, 2)
        await worker.step()
        draft = await drafts.get("ana")
        assert draft["status"] == "sent" and "PHOTO_CHANGED" in draft["detail"]
        assert await store.photos_sent("ana") == []
        await redis.aclose()

    asyncio.run(run())
