#!/usr/bin/env python3
"""Referência: cálculo do header X-Pingback da API web do Badoo (mwebapi.phtml).

Algoritmo (extraído do bundle JS, módulo webpack 59334 / 53846 em main.*.js):

    X-Pingback = md5_hex( utf8( JSON.stringify(body) + SECRET ) )

onde `body` é exatamente o objeto enviado no corpo do POST (a string JSON
enviada no fio) e SECRET é a constante embutida no front.

Uso:
    python pingback.py '<corpo json exatamente como enviado>'
    echo -n '<corpo>' | python pingback.py -
    python pingback.py --verify captura.jsonl   # confere pares (post, x-pingback)
"""
import hashlib
import json
import sys

# getSecretString(true) em main.*.js (módulo 59334). Quando chamado sem
# argumento a função tenta antes window.$vars.Apification.rt / $s.rt / $vars.rt,
# mas getSecureHeader() sempre chama getSecretString(!0), que devolve a constante.
SECRET = "whitetelevisionbulbelectionroofhorseflying"


def js_stringify(obj) -> str:
    """Equivalente a JSON.stringify(obj) do navegador para os tipos usados aqui
    (dict/list/str/int/bool/None): sem espaços, unicode sem escape, ordem de chaves
    preservada (dict do Python 3.7+ preserva ordem de inserção)."""
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def pingback_from_string(body_str: str, secret: str = SECRET) -> str:
    """Use quando você tem o corpo exatamente como será enviado."""
    return hashlib.md5((body_str + secret).encode("utf-8")).hexdigest()


def pingback(body_obj, secret: str = SECRET) -> str:
    """Use quando você monta o corpo como objeto. Envie depois js_stringify(body_obj)
    como corpo da requisição, para que o hash bata com o que o servidor recebe."""
    return pingback_from_string(js_stringify(body_obj), secret)


def _verify(path: str) -> None:
    ok = bad = 0
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        post = d.get("post")
        real = (d.get("req_headers") or {}).get("x-pingback")
        if not post or not real:
            continue
        calc = pingback_from_string(post)
        # também confere que re-serializar o objeto reproduz o mesmo texto
        same_text = js_stringify(json.loads(post)) == post
        cmd = d["url"].split("?", 1)[-1]
        status = "OK " if calc == real else "BAD"
        ok += calc == real
        bad += calc != real
        print(f"{status} {cmd:40s} reserialize_identico={same_text}")
    print(f"\n{ok} iguais, {bad} diferentes")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify":
        _verify(sys.argv[2])
    elif len(sys.argv) == 2:
        s = sys.stdin.read() if sys.argv[1] == "-" else sys.argv[1]
        print(pingback_from_string(s))
    else:
        print(__doc__)
        sys.exit(1)
