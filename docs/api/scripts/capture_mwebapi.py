"""Captura (somente leitura) do tráfego mwebapi de um Chromium já aberto com CDP.

ATENÇÃO: o arquivo de saída contém SEGREDOS (cookie de sessão, X-Pingback, device id)
e dados pessoais de terceiros. Grave-o fora do repositório (ex.: /tmp) e não o comite.

Pré-requisito: Chromium com o perfil logado do projeto e porta de debug, por exemplo:
    ~/.cache/ms-playwright/chromium-1169/chrome-linux/chrome \
        --user-data-dir=$PWD/.config/chromium --remote-debugging-port=9222 \
        --disable-gpu --ozone-platform=x11

Uso:
    python capture_mwebapi.py /tmp/cap.jsonl https://usc1.badoo.com/en-us/connections scroll3 wait5 \
        'click:[data-qa="connections-sort-options-button"]'

Passos aceitos: URL (navega e espera 8 s), scrollN (rola N vezes), waitN (espera N s),
click:<seletor Playwright>. Só clique em elementos que não mudam estado (filtros de
visualização, abas). Nunca em votar, curtir, enviar, bloquear, denunciar ou comprar.

Formato de cada linha (JSONL): {page, url, method, req_headers, post, status, resp_headers, resp}
ou {console, text} para mensagens de console. É o formato que
`pingback.py --verify` entende.
"""
import asyncio, json, sys, time
from playwright.async_api import async_playwright

OUT = sys.argv[1]
URLS = sys.argv[2:]


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        ctx = browser.contexts[0]
        page = ctx.pages[0]
        f = open(OUT, "a")
        cur = {"url": None}

        def w(obj):
            f.write(json.dumps(obj) + "\n")
            f.flush()

        async def on_finished(req):
            if "mwebapi.phtml" not in req.url:
                return
            try:
                hdrs = await req.all_headers()
            except Exception as e:
                hdrs = {"_err": str(e)}
            resp = await req.response()
            body = None
            status = None
            rh = None
            if resp:
                status = resp.status
                try:
                    rh = await resp.all_headers()
                    body = await resp.text()
                except Exception as e:
                    body = f"_err {e}"
            w({"t": time.time(), "page": cur["url"], "url": req.url, "method": req.method,
               "req_headers": hdrs, "post": req.post_data, "status": status,
               "resp_headers": rh, "resp": body})

        def on_console(msg):
            w({"t": time.time(), "page": cur["url"], "console": msg.type, "text": msg.text[:2000]})

        page.on("requestfinished", lambda r: asyncio.ensure_future(on_finished(r)))
        page.on("console", on_console)
        for u in URLS:
            cur["url"] = u
            if u.startswith("scroll"):
                for _ in range(int(u[6:] or 3)):
                    await page.mouse.wheel(0, 2500)
                    await asyncio.sleep(2.5)
                continue
            if u.startswith("click:"):
                sel = u[6:]
                try:
                    await page.locator(sel).first.click(timeout=8000)
                    w({"t": time.time(), "page": cur["url"], "clicked": sel})
                except Exception as e:
                    w({"t": time.time(), "page": cur["url"], "click_failed": sel, "err": str(e)[:200]})
                await asyncio.sleep(5)
                continue
            if u.startswith("wait"):
                await asyncio.sleep(float(u[4:]))
                continue
            await page.goto(u, wait_until="load")
            await asyncio.sleep(8)
            w({"t": time.time(), "page": u, "final_url": page.url, "title": ""})
        await asyncio.sleep(3)
        f.close()
        # do not close the browser (it is externally owned)


asyncio.run(main())
