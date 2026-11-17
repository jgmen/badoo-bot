"""Verifica a entrada direta na conexão; nunca acessa a conta real."""
import asyncio
import os
from urllib.parse import urlsplit
from playwright.async_api import async_playwright, expect

BASE_URL = os.environ.get('BADOO_APP_URL', 'http://127.0.0.1:5173')


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 390, 'height': 844}, locale='pt-BR')
        page = await context.new_page()
        errors, external = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda req: external.append(req.url) if urlsplit(req.url).hostname not in (urlsplit(BASE_URL).hostname, None) else None)

        async def status_failure(route):
            await route.fulfill(status=401, json={'error': {'code': 'UNAUTHORIZED', 'message': 'Chave inválida.'}})

        await page.route('**/api/v1/status', status_failure)
        await page.goto(BASE_URL)
        await expect(page.get_by_role('heading', name='Conecte sua conta', exact=True)).to_be_visible()
        await expect(page.get_by_label('Chave de acesso ao servidor')).to_have_value('')
        await expect(page.get_by_role('button', name='Conectar', exact=True)).to_be_disabled()
        await expect(page.locator('.bottom-nav')).to_have_count(0)
        await expect(page.get_by_text('Voltar à demonstração', exact=True)).to_have_count(0)
        await page.get_by_label('Chave de acesso ao servidor').fill('invalid-key')
        await page.get_by_role('button', name='Conectar', exact=True).click()
        await expect(page.get_by_role('alert')).to_contain_text('inválida')
        await expect(page.locator('.bottom-nav')).to_have_count(0)

        # Falha de rede não pode exibir uma demonstração ou dados em cache.
        await page.unroute('**/api/v1/status', status_failure)
        await page.route('**/api/v1/status', lambda route: route.abort())
        await page.reload()
        await expect(page.get_by_role('heading', name='Conecte sua conta', exact=True)).to_be_visible()
        await expect(page.get_by_label('Chave de acesso ao servidor')).to_have_value('')
        for width, height in [(320, 640), (390, 844), (768, 1024), (1440, 1000)]:
            await page.set_viewport_size({'width': width, 'height': height})
            assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            await page.get_by_role('button', name='Conectar', exact=True).scroll_into_view_if_needed()
            await expect(page.get_by_role('button', name='Conectar', exact=True)).to_be_in_viewport()
        assert not errors, errors
        assert not external, external
        await browser.close()
        print('PASS: conexão direta, chave inválida, falha de rede e responsividade; sem demonstração ou chamadas externas.')


if __name__ == '__main__':
    asyncio.run(main())
