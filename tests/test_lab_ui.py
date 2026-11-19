"""Aba Agente → Regerar no navegador (agente simulado consumindo a fila)."""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from redis import asyncio as aioredis

from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.lab import LabStore
from tests.backend_fixtures import TEST_TOKEN
from tests.test_chatgpt import fake_codex  # noqa: F401 - fixture
from tests.test_chatgpt_ui import server  # noqa: F401 - fixture

playwright = pytest.importorskip("playwright.sync_api")


def redis_call(url, action):
    """Roda numa thread própria: o Playwright síncrono já ocupa o event loop."""

    async def run():
        redis = aioredis.from_url(url, decode_responses=True)
        try:
            return await action(redis)
        finally:
            await redis.aclose()

    with ThreadPoolExecutor(1) as pool:
        return pool.submit(asyncio.run, run()).result()


def test_regenerate_tab_queues_preview_and_shows_versions(
    server, redis_url, tmp_path  # noqa: F811
):
    async def seed(redis):
        await redis.flushdb()
        await AgentStore(redis).index_person(
            "ana",
            {
                "name": "Ana",
                "summary": "Fotógrafa",
                "updated_at": 1,
                "model": "qwen3.5:9b",
            },
        )
        await AgentStore(redis).index_person(
            "bia",
            {
                "name": "Bia",
                "summary": "Trilheira",
                "updated_at": 2,
                "model": "qwen3.5:9b",
            },
        )
        await LabStore(redis).add_version(
            "ana",
            {
                "kind": "draft",
                "provider": "ollama",
                "model": "qwen3.5:9b",
                "text": "Oi Ana, que foto linda!",
                "created_at": 1,
                "duration_ms": 9000,
            },
        )

    async def pending_draft(redis):
        from backend.badoo_api.inbox.drafts import DraftStore

        await DraftStore(redis).publish(
            {
                "draft_id": "d1",
                "thread_id": "ana:d1",
                "person_id": "ana",
                "name": "Ana",
                "text": "Oi Ana, que foto linda!",
                "flag": "ok",
                "created_at": 1,
            }
        )

    redis_call(redis_url, seed)
    redis_call(redis_url, pending_draft)
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()
        page.get_by_role("button", name="Regerar", exact=True).click()
        page.get_by_text("Ollama · qwen3.5:9b", exact=True).wait_for()

        # Padrão: só a resposta, como prévia. O resumo acompanha a escolha.
        bar = page.locator(".agent-regen-bar")
        page.wait_for_timeout(500)
        page.screenshot(path=str(tmp_path / "regen-start.png"), full_page=True)
        bar.get_by_text("Só a resposta · prévia · 1 chamada").wait_for()
        page.get_by_text("Rascunho pendente: “Oi Ana, que foto linda!”").wait_for()
        page.locator("label.agent-scope", has_text="Analisar o perfil de novo").click()
        page.locator("label.agent-scope", has_text="Novo rascunho para aprovar").click()
        page.get_by_label("Selecionar todos").check()
        bar.get_by_text("2 selecionadas").wait_for()
        page.screenshot(path=str(tmp_path / "regen-options.png"), full_page=True)
        page.locator(".agent-regen-row").last.scroll_into_view_if_needed()
        page.screenshot(path=str(tmp_path / "regen-people.png"))
        with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/agent/regenerate")
        ) as asked:
            bar.get_by_role("button", name="Regerar selecionados", exact=True).click()
        assert json.loads(asked.value.post_data) == {
            "person_ids": ["bia", "ana"],
            "scope": "analysis",
            "target": "draft",
        }
        page.get_by_text("2 pedidos na fila").wait_for()
        page.get_by_text("Ana · análise do perfil · novo rascunho · na fila").wait_for()
        page.get_by_role("button", name="Cancelar pedido").first.click()
        page.get_by_text("1 pedido na fila").wait_for()

        # Uma pessoa só, como prévia e só a resposta.
        page.locator("label.agent-scope", has_text="Só a resposta").click()
        page.locator("label.agent-scope", has_text="Prévia para comparar").click()
        page.get_by_role("button", name="Versões de Ana", exact=True).click()
        modal = page.get_by_role("dialog", name="Versões · Ana")
        modal.get_by_text("Oi Ana, que foto linda!", exact=True).wait_for()
        modal.get_by_text("No rascunho pendente").wait_for()
        assert modal.get_by_role("button", name="Pedido na fila…").is_disabled()

        async def agent_runs(redis):  # o agente processa a prévia da Ana
            lab = LabStore(redis)
            while True:
                request = await lab.next_request()
                if request["person_id"] == "ana":
                    break
            await lab.add_version(
                "ana",
                {
                    "kind": "preview",
                    "provider": "chatgpt_browser",
                    "model": "gpt-teste",
                    "effort": "high",
                    "text": "E aí, Ana! Essa luz foi de fim de tarde?",
                    "persona": "Curiosa por fotografia",
                    "created_at": 2,
                    "duration_ms": 4200,
                    "request_id": request["request_id"],
                },
            )
            await lab.finish(request["request_id"])

        redis_call(redis_url, agent_runs)
        modal.get_by_text("E aí, Ana! Essa luz foi de fim de tarde?").wait_for(
            timeout=10000
        )
        modal.get_by_text("ChatGPT · gpt-teste · raciocínio alto").wait_for()
        assert modal.locator(".agent-version").count() == 2
        assert modal.locator(".agent-version-kind").all_text_contents() == [
            "Prévia",
            "Rascunho",
        ]
        # A prévia nova pode substituir o texto do rascunho pendente.
        with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/drafts/replace")
        ) as replaced:
            modal.get_by_role("button", name="Usar no rascunho", exact=True).click()
        assert json.loads(replaced.value.post_data)["text"] == (
            "E aí, Ana! Essa luz foi de fim de tarde?"
        )
        # O rascunho pendente é recarregado depois da troca; até lá a versão
        # antiga ainda aparece como atual.
        playwright.expect(modal.get_by_text("No rascunho pendente")).to_have_count(1)
        page.screenshot(path=str(tmp_path / "regen-versions.png"), full_page=True)
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()
