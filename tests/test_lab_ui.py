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
    server, redis_url  # noqa: F811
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

    redis_call(redis_url, seed)
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_role("button", name="Conectar conta", exact=True).click()
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()
        page.get_by_role("button", name="Regerar", exact=True).click()
        page.get_by_text("Ollama · qwen3.5:9b", exact=True).wait_for()

        page.get_by_text("Refazer a análise e a persona do zero").click()
        page.get_by_label("Selecionar todos").check()
        with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/agent/regenerate")
        ) as asked:
            page.get_by_role(
                "button", name="Regerar selecionados (2)", exact=True
            ).click()
        assert json.loads(asked.value.post_data) == {
            "person_ids": ["bia", "ana"],
            "fresh": True,
        }
        page.get_by_text("2 prévias na fila").wait_for()

        page.get_by_role(
            "button", name="Ana Fotógrafa prévia na fila", exact=False
        ).click()
        modal = page.get_by_role("dialog", name="Versões · Ana")
        modal.get_by_text("Oi Ana, que foto linda!").wait_for()
        assert modal.get_by_role("button", name="Prévia na fila…").is_disabled()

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
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(
            path="/tmp/claude-1000/-home-alice-Projects-badoo-bot/73717d00-837c-454b-93e1-62fa86303c42/scratchpad/regen-ui.png"
        )
        browser.close()
