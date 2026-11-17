"""Testa React → backend HTTP → transporte fictício. Nunca acessa o Badoo."""

import asyncio
import json
import re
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
        await expect(page.get_by_label("Chave de acesso ao servidor")).to_be_visible()
        await page.get_by_label("Chave de acesso ao servidor").fill("wrong-token")
        await page.get_by_role("button", name="Conectar", exact=True).click()
        await expect(page.get_by_role("alert")).to_contain_text("inválida")
        await page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        await page.get_by_role("button", name="Conectar", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Conta de teste, 29")
        ).to_be_visible()
        await expect(page.get_by_text("Conhecer pessoas", exact=True)).to_be_visible()

        # Lembrar o navegador: recarregar entra direto, sem pedir a chave.
        cookies = await context.cookies()
        session = [c for c in cookies if c["name"] == "badoo_operator"]
        assert session and session[0]["httpOnly"] and session[0]["sameSite"] == "Strict"
        assert TEST_TOKEN not in session[0]["value"]
        await expect(page.locator(".real-page")).to_have_attribute("aria-busy", "false")
        await page.add_init_script("""
            window.dataAnimations = 0;
            const animate = Element.prototype.animate;
            Element.prototype.animate = function(frames, options) {
                if (this.matches('.real-page')) window.dataAnimations++;
                return animate.call(this, frames, options);
            };
        """)
        # Uma recarga respeita o prazo de frescor persistido do Perfil.
        me_requests = sum(url.endswith('/api/v1/me') for _, url in requests)
        await page.reload()
        await expect(page.get_by_role("heading", name="Conta de teste, 29")).to_be_visible()
        await expect(page.locator(".real-page")).to_have_attribute("aria-busy", "false")
        assert sum(url.endswith('/api/v1/me') for _, url in requests) == me_requests
        await page.evaluate("""() => {
            const snapshot = JSON.parse(sessionStorage.getItem('badoo:views:v1'));
            snapshot.me.validated.at = 0;
            sessionStorage.setItem('badoo:views:v1', JSON.stringify(snapshot));
        }""")
        release_profile = asyncio.Event()
        profile_started = asyncio.Event()

        async def slow_profile(route):
            response = await route.fetch()
            body = await response.json()
            profile_started.set()
            await release_profile.wait()
            # A ordem das chaves JSON não representa mudança de conteúdo.
            await route.fulfill(response=response, json=dict(reversed(list(body.items()))))

        await page.route("**/api/v1/me", slow_profile)
        await page.reload()
        await asyncio.wait_for(profile_started.wait(), timeout=10)
        await expect(
            page.get_by_role("heading", name="Conta de teste, 29")
        ).to_be_visible()
        await expect(page.locator(".real-page")).to_have_attribute("aria-busy", "true")
        await expect(page.locator(".loading-placeholders")).to_have_count(0)
        await expect(page.locator(".loading-state")).to_have_count(0)
        initial_animations = await page.evaluate("window.dataAnimations")
        assert initial_animations == 0, "Restaurar o cache não deve disparar animação"
        await page.evaluate("""() => {
            window.visualMutations = [];
            window.visualObserver = new MutationObserver(records => window.visualMutations.push(...records.map(record => record.type)));
            window.visualObserver.observe(document.querySelector('.real-shell'), {
                subtree: true, childList: true, characterData: true, attributes: true,
                attributeFilter: ['class', 'style', 'disabled', 'src', 'hidden']
            });
        }""")
        await page.wait_for_function("document.querySelector('.real-page').getAnimations().length === 0")
        original_top = await page.locator(".real-own-identity").evaluate("el => el.getBoundingClientRect().top")
        release_profile.set()
        await expect(page.locator(".real-page")).to_have_attribute("aria-busy", "false")
        assert await page.evaluate("window.dataAnimations") == initial_animations, "Dados iguais não devem animar novamente"
        assert await page.evaluate("window.visualMutations") == [], "Revalidação sem mudança deve permanecer visualmente silenciosa"
        await page.evaluate("window.visualObserver.disconnect()")
        assert abs(await page.locator(".real-own-identity").evaluate("el => el.getBoundingClientRect().top") - original_top) < 1, "Atualização não deve deslocar o conteúdo"
        await page.unroute("**/api/v1/me", slow_profile)

        async def changed_profile(route):
            response = await route.fetch()
            body = await response.json()
            body["about"] = "Biografia atualizada em segundo plano"
            await route.fulfill(response=response, json=body)

        await page.route("**/api/v1/me", changed_profile)
        await page.get_by_role("button", name="Atualizar dados", exact=True).click()
        await expect(page.get_by_text("Biografia atualizada em segundo plano", exact=True)).to_be_visible()
        assert await page.evaluate("window.dataAnimations") > initial_animations
        await page.unroute("**/api/v1/me", changed_profile)
        await page.route("**/api/v1/me", lambda route: route.fulfill(status=503, json={"error": {"code": "BACKEND_UNAVAILABLE", "message": "Servidor temporariamente indisponível"}}))
        await page.get_by_role("button", name="Atualizar dados", exact=True).click()
        await expect(page.get_by_role("alert")).to_contain_text("temporariamente indisponível")
        await expect(page.get_by_role("heading", name="Conta de teste, 29")).to_be_visible()
        await page.unroute("**/api/v1/me")
        assert not await page.get_by_label("Chave de acesso ao servidor").count()
        await expect(page.get_by_role("heading", name="Minhas fotos")).to_be_visible()
        identity_box = await page.locator(".real-own-identity").bounding_box()
        details_box = await page.locator(".real-own-profile .real-details").bounding_box()
        assert identity_box and details_box
        assert details_box["y"] >= identity_box["y"] + identity_box["height"] - 1, (
            "A biografia deve ficar abaixo do cabeçalho, sem disputar a largura com o avatar."
        )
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

        release_connections = asyncio.Event()

        async def slow_connections(route):
            response = await route.fetch()
            await release_connections.wait()
            await route.fulfill(response=response)

        await page.route("**/api/v1/connections", slow_connections)
        await page.get_by_role("button", name="Conversas", exact=True).click()
        await expect(page.locator(".loading-state-list .loading-placeholder")).to_have_count(4)
        assert await page.locator(".skeleton").first.evaluate("el => getComputedStyle(el, '::after').animationName") == "skeleton-shimmer"
        await page.emulate_media(reduced_motion="reduce")
        assert await page.locator(".skeleton").first.evaluate("el => getComputedStyle(el, '::after').animationName") == "none"
        await page.emulate_media(reduced_motion="no-preference")
        for _ in range(4):
            await page.get_by_role("button", name="Perfil", exact=True).click()
            await page.get_by_role("button", name="Conversas", exact=True).click()
        assert sum(url.endswith('/api/v1/connections') for _, url in requests) == 1, "Trocar abas deve reutilizar a consulta pendente"
        await page.get_by_role("button", name="Perfil", exact=True).click()
        release_connections.set()
        await page.wait_for_function("JSON.parse(sessionStorage.getItem('badoo:views:v1') || '{}').connections?.data.items.length > 0")
        await expect(page.get_by_role("heading", name="Perfil", exact=True)).to_be_visible()
        await expect(page.locator(".conversation-row")).to_have_count(0)
        await page.get_by_role("button", name="Conversas", exact=True).click()
        await expect(
            page.get_by_text("Prévia retornada pela API", exact=True)
        ).to_be_visible()
        await expect(page.locator(".real-page")).to_have_attribute("aria-busy", "false")
        assert sum(url.endswith('/api/v1/connections') for _, url in requests) == 1, "O resultado recém-concluído deve ser reutilizado"
        animations_before_navigation = await page.evaluate("window.dataAnimations")
        for _ in range(3):
            await page.get_by_role("button", name="Perfil", exact=True).click()
            await page.get_by_role("button", name="Conversas", exact=True).click()
        assert await page.evaluate("window.dataAnimations") == animations_before_navigation, "Voltar a dados iguais não deve repetir animações"
        await page.unroute("**/api/v1/connections", slow_connections)
        await page.get_by_role("button", name="Carregar mais", exact=True).click()
        await expect(page.get_by_text("Próxima conexão", exact=True)).to_be_visible()
        await expect(page.get_by_text("Conexão de teste", exact=True)).to_be_visible()
        assert not any("/api/v1/messages?" in url for _, url in requests)
        initial_messages = asyncio.Event()

        async def first_messages(route):
            response = await route.fetch()
            await initial_messages.wait()
            await route.fulfill(response=response)

        await page.route("**/api/v1/messages?*", first_messages)
        await page.locator(".conversation-row").first.click()
        await expect(page.locator(".loading-state-messages")).to_be_visible()
        for _ in range(3):
            await page.get_by_role("button", name="Voltar às conexões", exact=True).click()
            await page.locator(".conversation-row").first.click()
        assert sum('/api/v1/messages?' in url for _, url in requests) == 1
        await page.get_by_role("button", name="Voltar às conexões", exact=True).click()
        initial_messages.set()
        await page.wait_for_function("Object.keys(JSON.parse(sessionStorage.getItem('badoo:views:v1') || '{}')).some(key => key.startsWith('messages:'))")
        await page.locator(".conversation-row").first.click()
        await expect(page.locator(".real-conversation")).to_be_visible()
        await expect(page.locator(".real-conversation")).to_have_attribute("aria-busy", "false")
        assert sum('/api/v1/messages?' in url for _, url in requests) == 1
        await page.unroute("**/api/v1/messages?*", first_messages)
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

        release_messages = asyncio.Event()

        async def slow_messages(route):
            response = await route.fetch()
            await release_messages.wait()
            await route.fulfill(response=response)

        await page.route("**/api/v1/messages?*", slow_messages)
        await page.locator(".conversation-row").first.click()
        await expect(page.locator(".message-row.own").last).to_contain_text("Olá pelo teste")
        await expect(page.locator(".loading-placeholders")).to_have_count(0)
        release_messages.set()
        await expect(page.locator(".real-conversation")).to_have_attribute("aria-busy", "false")
        await page.unroute("**/api/v1/messages?*", slow_messages)
        await page.get_by_role("button", name="Voltar às conexões", exact=True).click()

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
        await expect(nearby_filters.get_by_role("button", name="Mostrar Mulheres", exact=True)).to_be_visible()
        await nearby_filters.get_by_role("button", name="Fechar", exact=True).click()
        await expect(nearby_filters).to_have_count(0)
        await page.get_by_role("button", name="Carregar mais", exact=True).click()
        await expect(
            page.get_by_role("button", name="Ver dados de Próxima conexão")
        ).to_be_visible()
        original_cards = await page.locator('.people-grid .person-card').evaluate_all("cards => cards.map(card => card.getAttribute('aria-label'))")
        original_nearby = await page.evaluate("JSON.parse(sessionStorage.getItem('badoo:views:v1')).nearby.data")
        release_nearby = asyncio.Event()
        nearby_started = asyncio.Event()

        async def replace_nearby(route):
            nearby_started.set()
            await release_nearby.wait()
            await route.fulfill(json={**original_nearby, "items": [{**original_nearby['items'][0], "id": "fixture-new-nearby", "name": "Novo perfil próximo"}], "has_more": True, "next_cursor": "replacement-cursor"})

        await page.route("**/api/v1/nearby", replace_nearby)
        await page.get_by_role("button", name="Atualizar dados", exact=True).click()
        await asyncio.wait_for(nearby_started.wait(), timeout=10)
        await page.get_by_role("button", name="Ver dados de Conexão de teste", exact=True).click()
        release_nearby.set()
        await expect(page.locator('.real-page')).to_have_attribute('aria-busy', 'false')
        await expect(page.get_by_role('dialog', name='Conexão de teste', exact=True)).to_be_visible()
        updated_cards = await page.locator('.people-grid .person-card').evaluate_all("cards => cards.map(card => card.getAttribute('aria-label'))")
        assert updated_cards[:len(original_cards)] == original_cards, 'Atualizar Por perto não pode remover/reordenar perfis já vistos'
        assert updated_cards[-1] == 'Ver dados de Novo perfil próximo'
        await page.keyboard.press('Escape')
        await expect(page.get_by_role('button', name='Carregar mais', exact=True)).to_have_count(0)
        await page.unroute("**/api/v1/nearby", replace_nearby)
        await page.locator('.real-page').evaluate('el => { el.scrollTop = 60 }')
        nearby_scroll = await page.locator('.real-page').evaluate('el => el.scrollTop')

        async def initial_encounters(route):
            response = await route.fetch()
            body = await response.json()
            first = body['items'][0]
            await route.fulfill(response=response, json={**body, 'items': [first, {**first, 'id': 'fixture-focused', 'name': 'Perfil em leitura'}, {**first, 'id': 'fixture-third', 'name': 'Terceiro perfil'}]})

        await page.route('**/api/v1/encounters', initial_encounters)
        await page.get_by_role("button", name="Encontros", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Encontro de teste, 30")
        ).to_be_visible()
        await page.unroute('**/api/v1/encounters', initial_encounters)
        # Votar e pular continuam acessíveis no início e no fim de um perfil.
        # Antes, a foto e a biografia empurravam essas ações para fora da tela.
        for width, height in ((320, 640), (390, 844), (698, 1252), (1440, 1000)):
            await page.set_viewport_size({"width": width, "height": height})
            for position in ("0", "el.scrollHeight"):
                await page.locator(".real-page").evaluate(
                    f"el => {{ el.scrollTop = {position} }}"
                )
                for action in ("Curtir", "Passar", "Anterior", "Pular sem votar"):
                    await expect(
                        page.get_by_role("button", name=action, exact=True)
                    ).to_be_in_viewport(ratio=1)
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.locator(".real-page").evaluate("el => { el.scrollTop = 0 }")
        await page.screenshot(path="/tmp/badoo-connected-encounters.png")
        await page.get_by_role('button', name='Pular sem votar', exact=True).click()
        await expect(page.get_by_role('heading', name='Perfil em leitura, 30', exact=True)).to_be_visible()
        await page.locator('.real-page').evaluate('el => { el.scrollTop = 160 }')
        encounter_scroll = await page.locator('.real-page').evaluate('el => el.scrollTop')
        snapshot_encounters = await page.evaluate("JSON.parse(sessionStorage.getItem('badoo:views:v1')).encounters.data")

        async def replace_encounters(route):
            await route.fulfill(json={**snapshot_encounters, 'items': [{**snapshot_encounters['items'][0], 'id': 'fixture-new-encounter', 'name': 'Novo encontro'}]})

        await page.route('**/api/v1/encounters', replace_encounters)
        await page.get_by_role('button', name='Atualizar dados', exact=True).click()
        await expect(page.locator('.real-page')).to_have_attribute('aria-busy', 'false')
        await expect(page.get_by_role('heading', name='Perfil em leitura, 30', exact=True)).to_be_visible()
        assert abs(await page.locator('.real-page').evaluate('el => el.scrollTop') - encounter_scroll) < 1
        assert await page.evaluate("JSON.parse(sessionStorage.getItem('badoo:views:v1')).encounters.data.items.map(person => person.id)") == ['fixture-encounter', 'fixture-focused', 'fixture-third', 'fixture-new-encounter']
        await page.unroute('**/api/v1/encounters', replace_encounters)
        await page.get_by_role('button', name='Por perto', exact=True).click()
        assert abs(await page.locator('.real-page').evaluate('el => el.scrollTop') - nearby_scroll) < 1
        await page.get_by_role('button', name='Encontros', exact=True).click()
        await expect(page.get_by_role('heading', name='Perfil em leitura, 30', exact=True)).to_be_visible()
        assert abs(await page.locator('.real-page').evaluate('el => el.scrollTop') - encounter_scroll) < 1
        # Filtros de busca server-side (SearchSettings): aplicar grava na conta.
        await page.get_by_role("button", name="Filtros de busca", exact=True).click()
        search_dialog = page.get_by_role("dialog", name="Filtros de busca")
        await expect(search_dialog).to_be_visible()
        # Mudar a localização (SERVER_SAVE_LOCATION): muda a localização real da conta.
        await search_dialog.get_by_role("button", name=re.compile(r"^Localização")).click()
        await expect(search_dialog.get_by_text("· Itaboraí", exact=False)).to_be_visible()
        await search_dialog.get_by_placeholder("Buscar outra cidade").fill("Rio")
        await search_dialog.get_by_role("button", name="Buscar", exact=True).click()
        await search_dialog.get_by_role("button", name="Rio de Janeiro, Brazil", exact=True).click()
        await expect(search_dialog.get_by_text("· Rio de Janeiro", exact=False)).to_be_visible()
        assert any(m == "POST" and u.endswith("/api/v1/location") for m, u in requests)
        await search_dialog.get_by_role("button", name="Definir", exact=True).click()
        await search_dialog.get_by_role("button", name="Mais opções", exact=True).click()
        # As etapas conservam os limites e o mesmo payload do formulário anterior.
        quota = search_dialog.locator(".real-filter-quota")
        await expect(quota).to_have_text("0/3")
        await search_dialog.get_by_role("button", name=re.compile(r"^Cigarros")).click()
        await expect(search_dialog.get_by_role("radio", name="Não fumante", exact=True)).to_be_disabled()
        await search_dialog.get_by_role("button", name="Voltar", exact=True).click()
        await search_dialog.get_by_role("button", name=re.compile(r"^Status de relacionamento")).click()
        await search_dialog.get_by_role("radio", name="Solteiro(a)", exact=True).click()
        await search_dialog.get_by_role("button", name="Definir", exact=True).click()
        await expect(quota).to_have_text("1/3")
        await search_dialog.get_by_role("button", name=re.compile(r"^Altura")).click()
        await search_dialog.get_by_label("Altura: mínimo").select_option("3")
        await search_dialog.get_by_role("button", name="Definir", exact=True).click()
        await expect(quota).to_have_text("2/3")
        await search_dialog.get_by_role("button", name=re.compile(r"^Animais de estimação")).click()
        await search_dialog.get_by_role("button", name="Gato(s)", exact=True).click()
        await search_dialog.get_by_role("button", name="Definir", exact=True).click()
        await expect(quota).to_have_text("3/3")
        await search_dialog.get_by_role("button", name=re.compile(r"^Idioma")).click()
        await expect(search_dialog.get_by_role("radio", name="Inglês", exact=True)).to_be_disabled()
        await search_dialog.get_by_role("button", name="Voltar", exact=True).click()
        await search_dialog.get_by_role("button", name="Voltar", exact=True).click()
        await search_dialog.get_by_role("button", name=re.compile(r"^Mostrar")).click()
        await search_dialog.get_by_role("radio", name="Todos", exact=True).click()
        await search_dialog.get_by_role("button", name="Definir", exact=True).click()
        async with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/search-settings")
        ) as saved_request:
            await search_dialog.get_by_role("button", name="Aplicar filtros", exact=True).click()
        saved = json.loads((await saved_request.value).post_data)
        assert saved["gender"] == "everyone" and saved["distance_km"] == 12, saved
        assert saved["filters"] == {
            "relationship": {"options": ["Single"], "can_relax": True},
            "height": {"options": ["3"], "max_options": ["-1"], "can_relax": True},
            "pet": {"options": ["Cat"], "can_relax": True},
        }, saved
        assert "intention_id" not in saved
        await expect(search_dialog).to_have_count(0)
        assert any(
            m == "POST" and u.endswith("/api/v1/search-settings") for m, u in requests
        )
        await expect(
            page.get_by_role("heading", name="Encontro de teste, 30")
        ).to_be_visible()
        # Uma resposta iniciada antes do voto não pode recolocar o perfil na fila.
        stale_started = asyncio.Event()
        release_stale = asyncio.Event()
        stale_finished = asyncio.Event()

        async def stale_encounters(route):
            response = await route.fetch()
            stale_started.set()
            await release_stale.wait()
            try:
                await route.fulfill(response=response)
            except Exception:
                pass  # O transporte foi cancelado pela confirmação do voto.
            finally:
                stale_finished.set()

        await page.route('**/api/v1/encounters', stale_encounters)
        await page.get_by_role('button', name='Atualizar dados', exact=True).click()
        await asyncio.wait_for(stale_started.wait(), timeout=10)
        await page.get_by_role("button", name="Curtir", exact=True).click()
        await expect(page.get_by_text("Vocês deram match com Encontro de teste!")).to_be_visible()
        await expect(page.get_by_text("Nenhum perfil na fila.", exact=False)).to_be_visible()
        release_stale.set()
        await asyncio.wait_for(stale_finished.wait(), timeout=10)
        assert await page.evaluate("JSON.parse(sessionStorage.getItem('badoo:views:v1')).encounters.data.items.length") == 0
        await expect(page.get_by_text("Nenhum perfil na fila.", exact=False)).to_be_visible()
        await page.unroute('**/api/v1/encounters', stale_encounters)
        await page.get_by_role('button', name='Por perto', exact=True).click()
        await page.get_by_role('button', name='Encontros', exact=True).click()
        await expect(page.locator('.real-page')).to_have_attribute('aria-busy', 'false')
        await expect(page.get_by_text('Nenhum perfil na fila.', exact=False)).to_be_visible()

        await page.get_by_role("button", name="Curtidas", exact=True).click()
        liker = page.get_by_role("button", name="Ver dados de Alex")
        await expect(liker).to_be_visible()
        await expect(liker.locator('.person-card-media')).to_be_visible()
        assert await liker.locator('img').evaluate("image => getComputedStyle(image).filter") == 'none', 'O frontend não deve adicionar blur às fotos recebidas'
        await liker.click()
        await expect(page.get_by_role("dialog")).to_contain_text("Áries")
        await page.keyboard.press("Escape")

        cached = await page.evaluate("sessionStorage.getItem('badoo:views:v1')")
        assert cached and "Conta de teste" in cached and "Alex" in cached
        assert TEST_TOKEN not in cached
        assert "Conta de teste" not in await page.evaluate("JSON.stringify({...localStorage})")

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
        await page.get_by_role("button", name="Conversas", exact=True).click()
        await expect(page.get_by_role("alert")).to_contain_text("sessão Badoo expirou")
        assert not await page.get_by_text("Júlia", exact=True).count()
        await page.unroute("**/api/v1/connections*")

        for width in (320, 390, 768, 1440):
            await page.set_viewport_size({"width": width, "height": 900})
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
        # Expiração da autenticação também limpa os dados antes do logout.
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
        assert await page.evaluate("sessionStorage.getItem('badoo:views:v1')") is None
        await expect(
            page.get_by_role("heading", name="Conecte sua conta", exact=True)
        ).to_be_visible()
        # Desconectar esquece o navegador: recarregar volta à tela de conexão.
        assert not [c for c in await context.cookies() if c["name"] == "badoo_operator"]
        await page.reload()
        await expect(
            page.get_by_role("heading", name="Conecte sua conta", exact=True)
        ).to_be_visible()
        assert not await page.get_by_text("Conta de teste", exact=False).count()
        await expect(page.get_by_label("Chave de acesso ao servidor")).to_be_visible()
        await expect(page.get_by_label("Chave de acesso ao servidor")).to_have_value("")
        assert not errors, errors
        assert not external, external
        assert (
            images
        ), "The fixture CDN must be exercised without external network access"
        writes = sorted(
            u.split("/api/v1/")[1] for m, u in requests if m != "GET"
        )
        assert writes == ["encounters/vote", "location", "messages", "search-settings", "session", "session"], writes
        await browser.close()
        print(
            "PASS: frontend → API HTTP → fixtures, cache com API lenta, atualização sem animação redundante, shimmer e movimento reduzido, fotos, chat, paginação, envio, voto, autenticação e limpeza do cache na expiração/logout; credenciais fora do storage."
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
            env={**os.environ, "BADOO_APP_URL": base_url},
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
