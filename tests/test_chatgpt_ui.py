"""Aba Agente → Modelo com o provedor ChatGPT, no navegador (Codex falso, sem rede)."""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import pytest

from tests.backend_fixtures import TEST_TOKEN
from tests.test_chatgpt import fake_codex  # noqa: F401 - fixture

ROOT = Path(__file__).resolve().parents[1]
playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture
def server(fake_codex, redis_url):  # noqa: F811
    if not (ROOT / "frontend" / "dist" / "index.html").is_file():
        pytest.skip("rode `make build` antes (frontend/dist ausente)")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {
        **os.environ,
        "TEST_REDIS_URL": redis_url,
        "TEST_CODEX_HOME": str(fake_codex),
    }
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "tests.fixture_server:create_agent_fixture_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-access-log",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                with urlopen(base + "/api/health", timeout=0.5):
                    break
            except OSError:
                time.sleep(0.1)
        yield base
    finally:
        process.terminate()
        process.wait(timeout=5)


def test_chatgpt_login_and_model_choice_in_agent_tab(server, fake_codex):  # noqa: F811
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.context.route(
            "https://auth.example/**", lambda route: route.fulfill(body="ok")
        )
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()
        page.get_by_role("button", name="Modelo", exact=True).click()
        page.get_by_label("Provedor", exact=True).select_option("chatgpt_browser")

        with page.expect_popup() as popup:
            page.get_by_role("button", name="Entrar com o ChatGPT", exact=True).click()
        popup.value.wait_for_load_state()
        assert popup.value.url.startswith("https://auth.example/oauth")
        popup.value.close()
        page.get_by_text("Conectado ao ChatGPT", exact=True).wait_for(timeout=10000)
        page.get_by_text("Plano plus · d***@example.com").wait_for()

        page.get_by_label("Modelo da conversa", exact=True).select_option("gpt-teste")
        effort = page.get_by_label("Raciocínio", exact=True)
        assert [o for o in effort.locator("option").all_inner_texts()] == [
            "Padrão do modelo (baixo)",
            "baixo",
            "alto",
        ]
        effort.select_option("high")
        vision = page.get_by_label("Modelo de visão (fotos)", exact=True)
        assert (
            "GPT Texto" not in vision.locator("option").all_inner_texts()
        )  # sem imagem
        with page.expect_request(
            lambda r: r.method == "PUT" and r.url.endswith("/api/v1/agent/settings")
        ) as saved:
            page.get_by_role("button", name="Salvar", exact=True).click()
        body = json.loads(saved.value.post_data)
        assert body == {
            "provider": "chatgpt_browser",
            "chatgpt_model": "gpt-teste",
            "chatgpt_effort": "high",
            "stages": {},
        }
        page.get_by_text("Salvo. Vale a partir do próximo job do agente.").wait_for()

        config_path = Path(os.environ["AGENT_MODELS_FILE"])
        config = {
            "stages": {
                "draft": {
                    "provider": "chatgpt_browser",
                    "model": "gpt-teste",
                    "effort": "low",
                }
            }
        }
        config_path.write_text(json.dumps(config), encoding="utf-8")
        reasoning = page.locator('select[aria-label^="Raciocínio:"]')
        playwright.expect(reasoning).to_have_value("low", timeout=12000)
        reasoning.select_option("high")
        with page.expect_response(
            lambda r: r.request.method == "PUT"
            and r.url.endswith("/api/v1/agent/settings")
        ) as saved_stage:
            page.get_by_role("button", name="Salvar", exact=True).click()
        assert saved_stage.value.ok
        assert json.loads(config_path.read_text())["stages"]["draft"]["effort"] == "high"

        page.get_by_role("button", name="Sair", exact=True).click()
        page.get_by_role("button", name="Entrar com o ChatGPT", exact=True).wait_for()
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()
