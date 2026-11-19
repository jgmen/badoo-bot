"""Fotos autorizadas no painel: pasta, escolha por orientação e rascunho."""

import json

import pytest

from backend.badoo_api.inbox.drafts import DraftStore
from tests.backend_fixtures import TEST_TOKEN
from tests.test_chatgpt import fake_codex  # noqa: F401
from tests.test_chatgpt_ui import server  # noqa: F401
from tests.test_lab_ui import redis_call
from tests.test_photo_library import library

playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture
def photos_dir(tmp_path, monkeypatch):
    folder = tmp_path / "photos"
    folder.mkdir()
    lib = library(folder, praia=("royalblue", True), pet=("sienna", True))
    lib.save(
        [
            {**lib.get("praia"), "description": "Selfie na praia ao pôr do sol"},
            {
                **lib.get("pet"),
                "description": "Com o cachorro no parque",
                "enabled": False,
            },
        ]
    )
    (folder / "nova.jpg").write_bytes(b"\xff\xd8 ainda sem analise")
    monkeypatch.setenv("TEST_PHOTOS_DIR", str(folder))
    return folder


def test_photo_library_answers_and_draft(
    photos_dir, server, redis_url, tmp_path
):  # noqa: F811
    async def seed(redis):
        await redis.flushdb()
        await DraftStore(redis).publish(
            {
                "draft_id": "d1",
                "thread_id": "ana:d1",
                "person_id": "ana",
                "name": "Ana",
                "text": "Olha essa, foi no fim de semana",
                "flag": "attention",
                "reason": "confira a foto e a resposta antes de enviar",
                "authorized_answers": [{"id": "fotos", "title": "Mais fotos"}],
                "photos": [
                    {"id": "praia", "description": "Selfie na praia ao pôr do sol"}
                ],
                "incoming": [],
                "created_at": 1_800_000_000_000,
            }
        )

    redis_call(redis_url, seed)
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()

        # Rascunho com foto: dá para tirar a foto antes de aprovar.
        card = page.locator(".agent-draft").first
        card.get_by_text("Fotos anexadas · vão depois do texto").wait_for()
        card.locator("img.agent-draft-photo-image").wait_for()
        send = card.get_by_role("button", name="Aprovar e enviar + 1 foto")
        send.wait_for()
        card.screenshot(path=str(tmp_path / "draft-photo.png"))
        card.get_by_label("Selfie na praia ao pôr do sol").uncheck()
        with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/drafts/decide")
        ) as decided:
            card.get_by_role("button", name="Aprovar e enviar", exact=True).click()
        assert json.loads(decided.value.post_data)["photos"] == []

        page.get_by_role("button", name="Informações autorizadas", exact=True).click()
        library_box = page.locator(".photo-library")
        library_box.get_by_text("Fotos autorizadas · 1 ativadas").wait_for()
        library_box.get_by_text("nova.jpg. Rode", exact=False).wait_for()
        assert library_box.locator("img.library-photo-image").count() == 2
        library_box.screenshot(path=str(tmp_path / "library.png"))
        # Desativar e corrigir a descrição salvam no photos.json.
        pet = library_box.locator(".library-photo", has_text="pet.jpg")
        pet.get_by_label("Pode ser enviada").click()  # salva e depois marca
        library_box.get_by_text("Fotos autorizadas · 2 ativadas").wait_for()
        pet.get_by_label("Descrição que o agente vê").fill("Com o Thor no parque")
        pet.get_by_role("button", name="Salvar descrição").click()
        pet.get_by_role("button", name="Salvar descrição").wait_for(state="detached")
        saved = json.loads((photos_dir / "photos.json").read_text())["items"]
        assert {i["id"]: (i["enabled"], i["description"]) for i in saved}["pet"] == (
            True,
            "Com o Thor no parque",
        )

        # Pedido de foto escolhendo só a foto do pet.
        page.get_by_label("Começar com").select_option("1")
        page.get_by_role("button", name="Adicionar orientação", exact=True).click()
        answer = page.locator(".agent-answer:not(.photo-library)").last
        answer.get_by_text(
            "Nenhuma marcada: pode usar qualquer foto ativada"
        ).wait_for()
        answer.get_by_label("Com o Thor no parque").check()
        answer.get_by_label("Informação verdadeira ou preferência sua").fill(
            "Mando fotos da pasta"
        )
        assert answer.get_by_label("Exigir minha revisão antes de enviar").is_enabled()
        with page.expect_request(
            lambda r: r.method == "PUT" and r.url.endswith("/api/v1/agent/answers")
        ) as saved_answers:
            page.get_by_role("button", name="Salvar orientações", exact=True).click()
        [item] = json.loads(saved_answers.value.post_data)["items"]
        assert item["kind"] == "photo_request" and item["photos"] == ["pet"]
        page.get_by_text("Orientações salvas. Valem na próxima geração.").wait_for()
        page.screenshot(path=str(tmp_path / "answers-photos.png"), full_page=True)
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()
