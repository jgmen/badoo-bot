"""Revisão Playwright de foco, modais, composição de texto e estados do Agente.
Usa servidor/transportes fictícios. Nunca acessa a conta Badoo real.
"""
import asyncio
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.backend_fixtures import TEST_TOKEN


async def scenario(base):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 390, 'height': 844})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        settings_fail = False
        sent = []
        settings = {
            'review_mode': 'manual', 'provider': 'ollama', 'model': 'fixture-model',
            'vision_model': 'fixture-model', 'chatgpt_model': None,
            'chatgpt_vision_model': None, 'chatgpt_effort': None,
            'auto_delay_min': 10, 'auto_delay_max': 20, 'auto_max_per_hour': 3,
            'providers': [{'id': 'ollama', 'label': 'Ollama', 'available': True}, {'id': 'chatgpt_browser', 'label': 'ChatGPT', 'available': True}],
        }
        person = {'person_id': 'review-person', 'name': 'Pessoa de teste', 'photo_url': '/images/avatar.jpg',
                  'updated_at': int(time.time() * 1000), 'model': 'fixture-model', 'summary': 'Resumo de teste.'}
        draft = {'draft_id': 'review-draft', 'person_id': 'review-person', 'name': 'Pessoa de teste',
                 'text': 'Sugestão de teste', 'flag': 'ok', 'reason': None, 'incoming': [],
                 'persona': None, 'created_at': int(time.time() * 1000), 'status': 'pending', 'detail': None}
        version = {'version_id': 'version-1', 'kind': 'preview', 'provider': 'ollama',
                   'model': 'modelo-com-um-identificador-muito-longo-para-a-tela-do-celular',
                   'vision_model': None, 'effort': None, 'text': 'Prévia de teste.', 'flag': 'ok',
                   'reason': None, 'persona': None, 'approach': None, 'voice': None,
                   'created_at': int(time.time() * 1000), 'duration_ms': 100, 'request_id': None, 'error': None}

        async def agent(route):
            path = urlsplit(route.request.url).path.split('/api/v1/')[1]
            if path == 'agent/settings':
                if settings_fail:
                    await route.fulfill(status=503, json={'error': {'code': 'REVIEW_UNAVAILABLE', 'message': 'Configurações indisponíveis no teste.'}})
                    return
                data = settings
            elif path == 'agent/models':
                data = [{'name': 'fixture-model', 'size_gb': 1, 'parameters': '1B', 'vision': True, 'tools': True}]
            elif path == 'agent/chatgpt':
                data = {'installed': True, 'logged_in': True, 'auth_type': 'oauth', 'plan': 'plus', 'email': 'fixture@example.invalid', 'login': {'state': 'idle', 'auth_url': None, 'error': None}}
            elif path == 'agent/chatgpt/models':
                data = [{'id': 'fixture-chatgpt', 'label': 'Modelo de teste', 'default': True, 'vision': True, 'efforts': ['low', 'medium'], 'default_effort': 'medium'}]
            elif path == 'agent/people':
                data = [person]
            elif path.endswith('/versions'):
                if route.request.method == 'DELETE':
                    await route.fulfill(status=503, json={'error': {'code': 'REVIEW_UNAVAILABLE', 'message': 'Falha de teste ao limpar histórico.'}})
                    return
                data = [version]
            elif path == 'agent/prompts':
                data = [{'key': 'reply', 'title': 'Resposta', 'description': 'Prompt de teste', 'text': 'Texto', 'default': 'Texto', 'edited': False}]
            else:
                data = []
            await route.fulfill(json=data)

        await page.route('**/api/v1/agent/**', agent)
        await page.route('**/api/v1/drafts', lambda route: route.fulfill(json=[draft]))
        await page.route('**/api/v1/drafts/recent', lambda route: route.fulfill(json=[]))
        await page.route('https://**/*', lambda route: route.fulfill(content_type='image/jpeg', body=(ROOT/'frontend/public/images/avatar.jpg').read_bytes()))

        async def nearby(route):
            response = await route.fetch()
            data = await response.json()
            first = data['items'][0]
            first['photos'] = [{'id': 'one', 'url': '/images/ana.jpg'}, {'id': 'two', 'url': '/images/julia.jpg'}]
            await route.fulfill(response=response, json=data)

        await page.route('**/api/v1/nearby', nearby)
        await page.goto(base)
        await page.get_by_label('Chave de acesso ao servidor').fill(TEST_TOKEN)
        await page.get_by_role('button', name='Conectar', exact=True).click()
        await expect(page.get_by_role('button', name='Agente', exact=True)).to_have_attribute('aria-describedby', 'agent-pending-description')
        await page.get_by_role('button', name='Por perto', exact=True).click()
        await page.locator('.person-card').first.click()
        profile = page.locator('.real-person-modal')
        photo = profile.locator('.profile-card-photo')
        await photo.click()
        await expect(page.locator('[role=dialog]')).to_have_count(2)
        await page.keyboard.press('Escape')
        await expect(page.locator('[role=dialog]')).to_have_count(1)
        await expect(profile).to_be_visible()
        await expect(photo).to_be_focused()
        assert await page.locator('.bottom-nav').evaluate('e=>e.inert')
        await page.keyboard.press('Escape')
        await expect(page.locator('[role=dialog]')).to_have_count(0)
        assert not await page.locator('.bottom-nav').evaluate('e=>e.inert')

        await page.get_by_role('button', name='Filtros de busca', exact=True).click()
        await page.get_by_role('button', name='Faixa etária', exact=False).click()
        await page.get_by_role('button', name='Voltar', exact=True).click()
        sheet = page.locator('.filter-sheet')
        await expect(sheet.locator('h2')).to_be_focused()
        await page.keyboard.press('Shift+Tab')
        await expect(sheet.get_by_role('button', name='Restaurar', exact=True)).to_be_focused()
        await page.keyboard.press('Tab')
        await expect(sheet.get_by_role('button', name='Fechar', exact=True)).to_be_focused()
        await page.keyboard.press('Escape')
        await page.get_by_role('button', name='Conversas', exact=True).click()
        await page.locator('.conversation-row').first.click()
        await expect(page.locator('.real-conversation')).to_have_attribute('aria-busy', 'false')

        async def send(route):
            if route.request.method != 'POST':
                await route.continue_()
                return
            data = json.loads(route.request.post_data)
            sent.append(data['text'])
            await route.fulfill(json={'id': 'review-message', 'own': True, 'text': data['text'], 'created_at': time.time(), 'image_url': None, 'deleted': False, 'system': False, 'kind': 1})

        await page.route('**/api/v1/messages', send)
        field = page.get_by_role('textbox', name='Mensagem', exact=True)
        await field.fill('Texto em composição')
        await field.dispatch_event('keydown', {'key': 'Enter', 'code': 'Enter', 'isComposing': True, 'bubbles': True})
        await page.wait_for_timeout(100)
        assert sent == []
        await expect(field).to_have_value('Texto em composição')
        await field.press('Enter')
        await expect(field).to_have_value('')
        assert sent == ['Texto em composição']

        await page.get_by_role('button', name='Agente', exact=True).click()
        for label in ['Rascunhos', 'Revisão', 'Modelo', 'Prompts', 'Pessoas', 'Regerar']:
            await page.get_by_role('button', name=label, exact=True).click()
            await page.wait_for_timeout(100)
            if label == 'Modelo':
                await page.get_by_label('Provedor', exact=True).select_option('chatgpt_browser')
                fields = page.locator('.agent-chatgpt>label')
                await expect(fields).to_have_count(3)
                for width in [320, 390, 1440]:
                    await page.set_viewport_size({'width': width, 'height': 844})
                    for model_field in await fields.all():
                        caption = await model_field.locator('span').first.bounding_box()
                        control = await model_field.locator('select').bounding_box()
                        assert caption and control and caption['y'] + caption['height'] <= control['y'], 'Nome do campo e select precisam ficar empilhados'
                    assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                await page.set_viewport_size({'width': 390, 'height': 844})
            assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        await page.locator('.agent-regen .agent-person').first.click()
        versions = page.get_by_role('dialog', name='Versões · Pessoa de teste', exact=True)
        await expect(versions.locator('.agent-version')).to_have_count(1)
        await page.set_viewport_size({'width': 320, 'height': 640})
        assert await versions.evaluate('e=>e.scrollWidth<=e.clientWidth'), 'Histórico não pode transbordar no celular'
        await versions.get_by_role('button', name='Limpar histórico', exact=True).click()
        await expect(versions.get_by_role('alert')).to_contain_text('Falha de teste')
        await expect(versions.locator('.agent-version')).to_have_count(1)
        await expect(versions.get_by_role('button', name='Limpar histórico', exact=True)).to_be_enabled()
        await page.keyboard.press('Escape')

        settings_fail = True
        await page.evaluate("sessionStorage.removeItem('badoo:views:v1')")
        await page.reload()
        await page.get_by_role('button', name='Agente', exact=True).click()
        await page.get_by_role('button', name='Regerar', exact=True).click()
        await expect(page.get_by_role('alert')).to_contain_text('Configurações indisponíveis')
        settings_fail = False
        await page.get_by_role('button', name='Tentar novamente', exact=True).click()
        await expect(page.locator('.agent-regen')).to_be_visible()
        assert not errors, errors
        await browser.close()
        print('PASS: galeria empilhada, Escape/foco, Shift+Tab nos filtros, Enter/IME, navegação com badge, overflow e recuperação de erros no Agente.')


def main():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        port = listener.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    server = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'tests.fixture_server:create_fixture_app', '--factory', '--host', '127.0.0.1', '--port', str(port), '--no-access-log'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                with urlopen(base+'/api/health', timeout=.5):
                    break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError('O servidor fictício não iniciou.')
        asyncio.run(scenario(base))
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == '__main__':
    main()
