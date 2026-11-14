"""Browser smoke tests for the local replica. Never connects to Badoo.

Run the frontend first, then: python3 frontend/tests/smoke.py
Uses the Playwright dependency already provided by the Python project.
"""
import asyncio
import os
import re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright, expect

BASE_URL = os.environ.get('BADOO_DEMO_URL', 'http://127.0.0.1:5173')


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='pt-BR')
        page = await context.new_page()
        errors, external_requests = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        allowed_host = urlsplit(BASE_URL).hostname
        page.on('request', lambda request: external_requests.append(request.url) if urlsplit(request.url).hostname not in (allowed_host, None) else None)
        await page.goto(BASE_URL)
        await expect(page.get_by_role('heading', name='Encontros', exact=True)).to_be_visible()
        await expect(page.locator('.encounter-person')).to_contain_text('Ana, 26')
        assert await page.locator('.app-shell').evaluate('(el) => el.offsetWidth') == 640
        await page.wait_for_timeout(350)
        await page.screenshot(path='/tmp/badoo-react-desktop.png')

        # Like creates a simulated match, and the resulting message persists.
        await page.get_by_role('button', name='Curtir', exact=True).click()
        await expect(page.get_by_role('dialog', name='É um match!')).to_be_visible()
        await page.get_by_role('button', name='Enviar uma mensagem', exact=True).click()
        await page.get_by_role('textbox', name='Mensagem', exact=True).fill('Olá! Mensagem somente na demonstração.')
        await page.get_by_role('button', name='Enviar mensagem', exact=True).click()
        await expect(page.locator('.message-bubble').last).to_contain_text('Mensagem somente na demonstração.')
        await page.reload()
        await page.locator('.conversation-row').filter(has_text=re.compile(r'^Ana')).click()
        await expect(page.locator('.message-bubble').last).to_contain_text('Mensagem somente na demonstração.')

        # Phone layout, modal focus handling, and a real empty-filter condition.
        await page.set_viewport_size({'width': 390, 'height': 844})
        await page.get_by_role('button', name='Por perto', exact=True).click()
        await page.get_by_role('button', name='Filtrar pessoas').click()
        await expect(page.get_by_role('dialog')).to_be_visible()
        await page.get_by_role('slider', name='Distância máxima em quilômetros').fill('1')
        await page.get_by_role('button', name='Aplicar filtros').click()
        await expect(page.get_by_role('heading', name='Ninguém por aqui ainda')).to_be_visible()
        await page.get_by_role('button', name='Ajustar filtros').click()
        await page.get_by_role('button', name='Restaurar preferências').click()
        await page.get_by_role('button', name='Aplicar filtros').click()
        await expect(page.locator('.person-card')).to_have_count(7)
        await page.get_by_role('button', name='Fechar aviso').click()
        await page.screenshot(path='/tmp/badoo-react-mobile-nearby.png')
        await page.get_by_role('button', name='Ver perfil de Júlia', exact=True).click()
        await expect(page.get_by_role('dialog', name='Júlia, 24')).to_be_visible()
        await page.keyboard.press('Escape')
        await expect(page.get_by_role('dialog')).to_have_count(0)

        # Editing persists across reload, settings switches remain browser-local.
        await page.get_by_role('button', name='Perfil', exact=True).click()
        await page.get_by_role('button', name='Conhecer Extra').click()
        await expect(page.get_by_role('dialog', name='Badoo Extra')).to_be_visible()
        await page.get_by_role('button', name='Entendi', exact=True).click()
        await page.get_by_role('button', name='Segurança', exact=True).click()
        await expect(page.get_by_role('heading', name='Conheça pessoas com mais tranquilidade')).to_be_visible()
        await page.get_by_role('button', name='Editar perfil', exact=True).click()
        await page.get_by_label('Nome', exact=True).fill('Visitante')
        await page.get_by_role('button', name='Salvar alterações').click()
        await page.reload()
        await expect(page.locator('.own-profile h2')).to_contain_text('Visitante, 27')
        await page.get_by_role('button', name='Configurações', exact=True).click()
        await page.get_by_role('switch', name='Status online', exact=False).uncheck()
        await page.reload()
        await expect(page.get_by_role('switch', name='Status online', exact=False)).not_to_be_checked()
        await page.get_by_role('button', name='Restaurar demonstração').click()
        await page.get_by_role('button', name='Encontros', exact=True).click()
        await expect(page.locator('.encounter-person')).to_contain_text('Ana, 26')
        await page.get_by_role('button', name='Não tenho interesse').click()
        await expect(page.locator('.encounter-person')).to_contain_text('Júlia, 24')
        await page.get_by_role('button', name='Desfazer última ação').click()
        await expect(page.locator('.encounter-person')).to_contain_text('Ana, 26')
        await page.get_by_role('button', name='Fechar aviso').click()
        await page.wait_for_timeout(350)
        await page.screenshot(path='/tmp/badoo-react-mobile.png')
        for width, height in [(320, 640), (390, 844), (768, 1024), (1440, 1000)]:
            await page.set_viewport_size({'width': width, 'height': height})
            assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}'
            nav = await page.locator('.bottom-nav').bounding_box()
            assert nav and nav['y'] + nav['height'] <= height, f'Navigation clipped at {width}'
        assert not errors, errors
        assert not external_requests, external_requests
        broken = await page.locator('img').evaluate_all('(images) => images.filter(img => !img.complete || img.naturalWidth === 0).map(img => img.src)')
        assert not broken, broken
        await browser.close()
        print('PASS: desktop/mobile, match, chat persistence, filters, profile, settings, reset, no external requests or runtime errors.')


if __name__ == '__main__':
    asyncio.run(main())
