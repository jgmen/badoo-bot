"""Testa React → backend HTTP → transporte fictício. Nunca acessa o Badoo."""

import asyncio
import base64
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen
from urllib.parse import urlsplit

from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.backend_fixtures import TEST_TOKEN

IMAGE = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aO1cAAAAASUVORK5CYII="
)


async def scenario(base_url):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 390, "height": 844})
        page = await context.new_page()
        errors, external, requests, images = [], [], [], []

        async def local_or_fixture(route):
            url = route.request.url
            if url.startswith(base_url + "/"):
                await route.continue_()
                return
            parsed = urlsplit(url)
            if (
                parsed.scheme == "https"
                and parsed.hostname == "usc1.ecdn2.badoocdn.com"
                and parsed.path.startswith("/fixture/")
                and parsed.path.endswith(".jpg")
            ):
                assert "authorization" not in route.request.headers
                assert "referer" not in route.request.headers
                images.append(url)
                await route.fulfill(content_type="image/png", body=IMAGE)
                return
            external.append(url)
            await route.abort()

        await page.route("**/*", local_or_fixture)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "request",
            lambda req: (
                requests.append((req.method, req.url))
                if "/api/v1/" in req.url
                else None
            ),
        )
        await page.goto(base_url)
        await page.get_by_role("button", name="Conectar conta", exact=True).click()
        await page.get_by_label("Chave de acesso ao servidor").fill("wrong-token")
        await page.get_by_role("button", name="Conectar", exact=True).click()
        await expect(page.get_by_role("alert")).to_contain_text("inválida")
        await page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        await page.get_by_role("button", name="Conectar", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Conta de teste, 29")
        ).to_be_visible()
        await expect(page.get_by_text("Conhecer pessoas", exact=True)).to_be_visible()
        await expect(page.get_by_role("heading", name="Minhas fotos")).to_be_visible()
        await expect(page.locator(".real-photo-grid button")).to_have_count(3)
        await page.wait_for_function(
            "Array.from(document.querySelectorAll('.real-photo-grid img')).length === 3 && "
            "Array.from(document.querySelectorAll('.real-photo-grid img')).every(image => image.complete && image.naturalWidth > 0)"
        )
        assert await page.locator(".own-photo-wrap img").evaluate(
            "image => image.complete && image.naturalWidth > 0"
        )
        thumbnail = page.get_by_role("button", name="Abrir minha foto 1", exact=True)
        await thumbnail.click()
        gallery = page.get_by_role("dialog", name="Galeria de fotos")
        await expect(gallery).to_be_visible()
        await expect(gallery.get_by_role("img", name="Foto 1 de 3")).to_be_visible()
        await expect(
            gallery.get_by_role("button", name="Fechar", exact=True)
        ).to_be_focused()
        await page.keyboard.press("Shift+Tab")
        await expect(
            gallery.get_by_role("button", name="Próxima", exact=True)
        ).to_be_focused()
        await page.keyboard.press("Tab")
        await expect(
            gallery.get_by_role("button", name="Fechar", exact=True)
        ).to_be_focused()
        await gallery.get_by_role("button", name="Próxima", exact=True).click()
        await expect(gallery.get_by_role("img", name="Foto 2 de 3")).to_be_visible()
        await page.keyboard.press("ArrowLeft")
        await expect(gallery.get_by_role("img", name="Foto 1 de 3")).to_be_visible()
        await page.keyboard.press("Escape")
        await expect(gallery).to_have_count(0)
        await expect(thumbnail).to_be_focused()
        await page.screenshot(path="/tmp/badoo-connected-profile.png")

        await page.get_by_role("button", name="Conexões", exact=True).click()
        await expect(
            page.get_by_text("Prévia retornada pela API", exact=True)
        ).to_be_visible()
        await page.get_by_role("button", name="Carregar mais", exact=True).click()
        await expect(page.get_by_text("Próxima conexão", exact=True)).to_be_visible()
        await expect(page.get_by_text("Conexão de teste", exact=True)).to_be_visible()
        assert not any("/api/v1/messages?" in url for _, url in requests)
        await page.locator(".conversation-row").first.click()
        await expect(page.locator(".real-conversation")).to_be_visible()
        bubbles = page.locator(".message-bubble > p")
        await expect(bubbles).to_have_text(
            [
                "Mensagem recebida pelo backend",
                "Resposta enviada anteriormente",
                "Vocês deram match",
                "Mensagem removida",
            ]
        )
        await expect(page.locator(".message-row.own")).to_have_count(1)
        await expect(page.locator(".message-row.own")).to_contain_text(
            "Resposta enviada anteriormente"
        )
        await expect(page.locator(".real-system-message")).to_contain_text(
            "Vocês deram match"
        )
        await page.wait_for_function(
            "document.querySelector('.real-message-image')?.naturalWidth > 0"
        )
        await page.get_by_role(
            "button", name="Carregar mensagens anteriores", exact=True
        ).click()
        await expect(bubbles).to_have_text(
            [
                "Mensagem anterior da conversa",
                "Mensagem recebida pelo backend",
                "Resposta enviada anteriormente",
                "Vocês deram match",
                "Mensagem removida",
            ]
        )
        await expect(
            page.get_by_role("button", name="Carregar mensagens anteriores", exact=True)
        ).to_have_count(0)
        assert any("cursor=fixture-chat-page-2" in url for _, url in requests)
        composer = page.get_by_role("textbox", name="Mensagem", exact=True)
        await composer.fill("Olá pelo teste")
        await page.get_by_role("button", name="Enviar mensagem", exact=True).click()
        await expect(page.locator(".message-row.own").last).to_contain_text(
            "Olá pelo teste"
        )
        await expect(composer).to_have_value("")
        assert any(m == "POST" and u.endswith("/api/v1/messages") for m, u in requests)
        before = len(requests)
        await page.locator("button.chat-heading").click()
        await expect(page.get_by_role("dialog")).to_be_visible()
        await page.keyboard.press("Escape")
        assert (
            len(requests) == before
        ), "Viewing cached profile details must not query another profile or chat"
        for width in (320, 390, 768, 1440):
            await page.set_viewport_size({"width": width, "height": 900})
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.screenshot(path="/tmp/badoo-connected-messages.png")
        await page.get_by_role("button", name="Voltar às conexões", exact=True).click()
        await expect(page.get_by_text("Próxima conexão", exact=True)).to_be_visible()
        await page.get_by_label("Buscar uma conexão").fill("no-such-person")
        await expect(page.get_by_text("Nenhuma conexão com esse nome.")).to_be_visible()
        await page.get_by_label("Buscar uma conexão").fill("")

        await page.get_by_role("button", name="Por perto", exact=True).click()
        await expect(
            page.get_by_role("button", name="Ver dados de Conexão de teste")
        ).to_be_visible()
        await page.wait_for_function(
            "Array.from(document.querySelectorAll('.people-grid img')).length > 0 && "
            "Array.from(document.querySelectorAll('.people-grid img')).every(image => image.complete && image.naturalWidth > 0)"
        )
        # O filtro do Por perto abre o editor server-side de SearchSettings
        # (as mesmas opções dos Encontros; valem no servidor para os dois feeds).
        await expect(page.get_by_role("button", name="Ver dados de Marina Teste")).to_be_visible()
        await page.get_by_role("button", name="Filtros de busca", exact=True).click()
        nearby_filters = page.get_by_role("dialog", name="Filtros de busca")
        await expect(nearby_filters).to_be_visible()
        await expect(nearby_filters.get_by_text("Mostrar", exact=True)).to_be_visible()
        await expect(nearby_filters.get_by_role("button", name="Mulheres", exact=True)).to_be_visible()
        await nearby_filters.get_by_role("button", name="Fechar", exact=True).click()
        await expect(nearby_filters).to_have_count(0)
        await page.get_by_role("button", name="Carregar mais", exact=True).click()
        await expect(
            page.get_by_role("button", name="Ver dados de Próxima conexão")
        ).to_be_visible()
        await page.get_by_role("button", name="Encontros", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Encontro de teste, 30")
        ).to_be_visible()
        await page.screenshot(path="/tmp/badoo-connected-encounters.png")
        # Filtros de busca server-side (SearchSettings): aplicar grava na conta.
        await page.get_by_role("button", name="Filtros de busca", exact=True).click()
        search_dialog = page.get_by_role("dialog", name="Filtros de busca")
        await expect(search_dialog).to_be_visible()
        # Mudar a localização (SERVER_SAVE_LOCATION): muda a localização real da conta.
        await expect(search_dialog.get_by_text("· Itaboraí", exact=False)).to_be_visible()
        await search_dialog.get_by_placeholder("Buscar outra cidade").fill("Rio")
        await search_dialog.get_by_role("button", name="Buscar", exact=True).click()
        await search_dialog.get_by_role("button", name="Rio de Janeiro, Brazil", exact=True).click()
        await expect(search_dialog.get_by_text("· Rio de Janeiro", exact=False)).to_be_visible()
        assert any(m == "POST" and u.endswith("/api/v1/location") for m, u in requests)
        # Filtros avançados ficam na seção premium, desabilitados (não filtram no grátis).
        await expect(search_dialog.get_by_text("Badoo Premium", exact=False)).to_be_visible()
        await expect(
            search_dialog.get_by_role("button", name="Não fumante", exact=True)
        ).to_be_disabled()
        await expect(
            search_dialog.get_by_role("button", name="Solteiro(a)", exact=True)
        ).to_be_disabled()
        await search_dialog.get_by_role("button", name="Todos", exact=True).click()
        await search_dialog.get_by_role("button", name="Aplicar e buscar", exact=True).click()
        await expect(search_dialog).to_have_count(0)
        assert any(
            m == "POST" and u.endswith("/api/v1/search-settings") for m, u in requests
        )
        await expect(
            page.get_by_role("heading", name="Encontro de teste, 30")
        ).to_be_visible()
        await page.get_by_role("button", name="Curtir", exact=True).click()
        await expect(page.get_by_text("Vocês deram match com Encontro de teste!")).to_be_visible()
        await expect(page.get_by_text("Nenhum perfil na fila.", exact=False)).to_be_visible()

        await page.get_by_role("button", name="Curtidas", exact=True).click()
        liker = page.get_by_role("button", name="Ver dados de Alex")
        await expect(liker).to_be_visible()
        await expect(page.locator(".person-card.real-blurred")).to_have_count(1)
        await liker.click()
        await expect(page.get_by_role("dialog")).to_contain_text("Áries")
        await page.keyboard.press("Escape")

        # Falha explícita sem substituir dados reais por personagens da demonstração.
        await page.route(
            "**/api/v1/connections*",
            lambda route: route.fulfill(
                status=503,
                json={
                    "error": {
                        "code": "BADOO_SESSION_EXPIRED",
                        "message": "A sessão Badoo expirou. Atualize-a no servidor.",
                    },
                },
            ),
        )
        await page.get_by_role("button", name="Conexões", exact=True).click()
        await expect(page.get_by_role("alert")).to_contain_text("sessão Badoo expirou")
        assert not await page.get_by_text("Júlia", exact=True).count()
        await page.unroute("**/api/v1/connections*")

        for width in (320, 390, 768, 1440):
            await page.set_viewport_size({"width": width, "height": 900})
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
        stored = await page.evaluate(
            "JSON.stringify({local: {...localStorage}, session: {...sessionStorage}})"
        )
        assert (
            TEST_TOKEN not in stored
            and "Conta de teste" not in stored
            and "Conexão de teste" not in stored
            and "Mensagem recebida pelo backend" not in stored
        )
        await page.get_by_role("button", name="Desconectar", exact=True).click()
        await expect(
            page.get_by_role("button", name="Conectar conta", exact=True)
        ).to_be_visible()
        assert not await page.get_by_text("Conta de teste", exact=False).count()
        await page.get_by_role("button", name="Conectar conta", exact=True).click()
        await expect(page.get_by_label("Chave de acesso ao servidor")).to_have_value("")
        assert not errors, errors
        assert not external, external
        assert (
            images
        ), "The fixture CDN must be exercised without external network access"
        writes = sorted(
            u.split("/api/v1/")[1] for m, u in requests if m != "GET"
        )
        assert writes == ["encounters/vote", "location", "messages", "search-settings"], writes
        await browser.close()
        print(
            "PASS: frontend → API HTTP → transporte fictício, fotos e galeria, histórico, paginação, envio de mensagem, voto com match, curtidas, autenticação, falha de sessão, desconexão e sem persistência de credenciais/dados reais."
        )


def main():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    base_url = f"http://127.0.0.1:{port}"
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "tests.fixture_server:create_fixture_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-access-log",
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("O servidor de teste encerrou antes de iniciar.")
            try:
                with urlopen(base_url + "/api/health", timeout=0.5) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("O servidor de teste não iniciou.")
        asyncio.run(scenario(base_url))
        subprocess.run(
            [sys.executable, str(ROOT / "frontend/tests/smoke.py")],
            cwd=ROOT,
            env={**os.environ, "BADOO_DEMO_URL": base_url},
            check=True,
        )
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


if __name__ == "__main__":
    main()
