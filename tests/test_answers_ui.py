"""Cadastro real no painel, com backend e Redis isolados."""

import pytest

from tests.backend_fixtures import TEST_TOKEN
from tests.test_chatgpt import fake_codex  # noqa: F401
from tests.test_chatgpt_ui import server  # noqa: F401

playwright = pytest.importorskip("playwright.sync_api")


def test_answer_editor_persists_and_removes(server):
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()
        tab = page.get_by_role("button", name="Informações autorizadas", exact=True)
        tab.click()
        page.get_by_label("Começar com").select_option("3")
        page.get_by_role("button", name="Adicionar orientação", exact=True).click()
        page.get_by_label("Informação verdadeira ou preferência sua").fill(
            "chave-teste-123"
        )
        page.get_by_label("Ativada", exact=True).check()
        assert page.get_by_label("Exigir minha revisão antes de enviar").is_disabled()
        assert page.get_by_label("Exigir minha revisão antes de enviar").is_checked()
        page.get_by_role("button", name="Salvar orientações", exact=True).click()
        page.get_by_text("Orientações salvas. Valem na próxima geração.").wait_for()
        page.get_by_role("button", name="Prompts", exact=True).click()
        tab.click()
        page.get_by_label("Título", exact=True).wait_for()
        assert page.get_by_label("Título", exact=True).input_value() == "Pix"
        assert (
            page.get_by_label("Informação verdadeira ou preferência sua").input_value()
            == "chave-teste-123"
        )
        page.get_by_role("button", name="Remover orientação", exact=True).click()
        page.get_by_role("button", name="Salvar orientações", exact=True).click()
        page.get_by_text("Orientações salvas. Valem na próxima geração.").wait_for()
        browser.close()
