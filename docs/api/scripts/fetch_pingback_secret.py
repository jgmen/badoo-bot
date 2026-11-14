#!/usr/bin/env python3
"""Extrai automaticamente a constante do X-Pingback do front atual do Badoo.

Não usa cookie nem sessão: baixa uma página pública, acha o `main.<hash>.js`
nos <script> e procura o literal devolvido por `getSecretString(!0)`.

Uso:
    python fetch_pingback_secret.py            # imprime a constante
    python fetch_pingback_secret.py --json     # {"secret", "main_js", "build"}

Saída != 0 se não achar (sinal de que o front mudou de forma e é preciso
revisar à mão; veja ../x-pingback.md §5).
"""
import json
import re
import sys

import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36")
# /signin e /encounters servem o main.js mesmo sem login; a home só traz o external-startup.
PAGES = ["https://badoo.com/en-us/signin", "https://badoo.com/en-us/encounters"]
MAIN_RE = re.compile(r"https://[^\"' ]+/main\.[0-9a-f]+\.js")
# getSecretString=function(t){...if(t)return"<secret>"
SECRET_RES = [
    re.compile(r'getSecretString=function\(\w+\)\{[^}]*?if\(\w+\)return"([^"]+)"'),
    re.compile(r'\|\|"([a-z]{16,})"\};\w+\.setSecureString'),
]
BUILD_RE = re.compile(r'"(\d+\.\d{3,5}\.\d+)"')


def find_main_js(session: requests.Session) -> str:
    for url in PAGES:
        html = session.get(url, timeout=30).text
        m = MAIN_RE.search(html)
        if m:
            return m.group(0)
    raise SystemExit("main.*.js não encontrado nas páginas públicas")


def extract(js: str) -> str:
    for rx in SECRET_RES:
        m = rx.search(js)
        if m:
            return m.group(1)
    raise SystemExit("constante do pingback não encontrada no main.js")


def main() -> None:
    s = requests.Session()
    s.headers["User-Agent"] = UA
    main_js = find_main_js(s)
    js = s.get(main_js, timeout=60).text
    secret = extract(js)
    if "--json" in sys.argv:
        b = BUILD_RE.search(js)
        print(json.dumps({"secret": secret, "main_js": main_js, "build": b.group(1) if b else None}))
    else:
        print(secret)


if __name__ == "__main__":
    main()
