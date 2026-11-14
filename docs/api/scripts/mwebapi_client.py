#!/usr/bin/env python3
"""Cliente mínimo, SÓ DE LEITURA, para a API web do Badoo (mwebapi.phtml).

Valida o que está documentado em ../x-pingback.md: dá para chamar a API fora do
navegador com o cookie `session`, `X-Use-Session-Cookie: 1`, um User-Agent de
navegador e o X-Pingback calculado.

Configuração via variáveis de ambiente (NUNCA comite os valores):
    BADOO_SESSION   valor do cookie `session` (pegue do perfil logado)
    BADOO_HOST      host regional, ex.: usc1.badoo.com (padrão)
    BADOO_UA        User-Agent de navegador (padrão: Chrome 136 Linux)

Exemplos:
    python mwebapi_client.py SERVER_GET_USER_LIST '{"folder_id":49,"source":127,"preferred_count":50,"direction":1,"section_requests":[{"section_type":1}],"user_field_filter":{"projection":[200,230,340,580]}}'
    python mwebapi_client.py SERVER_REQUEST_PERSON_NOTICE '{"folder_id":[8,0,6,4],"person_notice_type":[1]}' --field folder_request
    python mwebapi_client.py SERVER_GET_APP_SETTINGS

Por segurança, só os comandos de READ_ONLY são aceitos. Use com parcimônia: uma
chamada por vez, sem loops.
"""
import argparse
import hashlib
import json
import os
import sys

import requests

SECRET = "whitetelevisionbulbelectionroofhorseflying"

# comando -> (message_type, campo no body ou None)
READ_ONLY = {
    "SERVER_GET_USER_LIST": (245, "server_get_user_list"),
    "SERVER_GET_USER": (403, "server_get_user"),
    "SERVER_GET_ENCOUNTERS": (81, "server_get_encounters"),
    "SERVER_REQUEST_PERSON_NOTICE": (157, "folder_request"),
    "SERVER_CHECK_BALANCE": (573, "server_check_balance"),
    "SERVER_GET_APP_SETTINGS": (34, None),
    "SERVER_GET_COMMON_SETTINGS": (398, None),
    "SERVER_GET_POPULARITY": (418, None),
    "SERVER_GET_SEARCH_SETTINGS": (502, "server_get_search_settings"),
    "SERVER_GET_PERSON_PROFILE_EDIT_FORM": (377, "server_person_profile_edit_form"),
    "SERVER_GET_PROMO_BLOCKS": (583, "server_get_promo_blocks"),
    "SERVER_GET_NEXT_PROMO_BLOCKS": (460, "server_get_next_promo_blocks"),
    "SERVER_GET_RESOURCES": (667, "server_get_resources"),
    "SERVER_GET_PAYMENT_SETTINGS": (182, None),
}


def pingback(body_str: str) -> str:
    return hashlib.md5((body_str + SECRET).encode("utf-8")).hexdigest()


def build(cmd: str, payload: dict | None, message_id: int = 1, field: str | None = None) -> str:
    mt, default_field = READ_ONLY[cmd]
    field = field or default_field
    item = {"message_type": mt}
    if field and payload is not None:
        item[field] = payload
    msg = {"$gpb": "badoo.bma.BadooMessage", "body": [item], "message_id": message_id,
           "message_type": mt, "version": 1, "is_background": False}
    return json.dumps(msg, separators=(",", ":"), ensure_ascii=False)


def call(cmd: str, payload: dict | None = None, message_id: int = 1, field: str | None = None) -> dict:
    if cmd not in READ_ONLY:
        raise SystemExit(f"{cmd} não está na lista de comandos de leitura permitidos")
    session = os.environ.get("BADOO_SESSION")
    if not session:
        raise SystemExit("defina BADOO_SESSION com o valor do cookie `session`")
    host = os.environ.get("BADOO_HOST", "usc1.badoo.com")
    ua = os.environ.get("BADOO_UA", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                    "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36")
    body = build(cmd, payload, message_id, field)
    headers = {
        "Content-Type": "application/json",
        "X-Pingback": pingback(body),
        "X-Use-Session-Cookie": "1",
        "X-Message-type": str(READ_ONLY[cmd][0]),
        "X-User-Agent": ua,
        "User-Agent": ua,
        "Origin": f"https://{host}",
    }
    r = requests.post(f"https://{host}/mwebapi.phtml?{cmd}", data=body.encode("utf-8"),
                      headers=headers, cookies={"session": session}, timeout=30)
    r.raise_for_status()
    return r.json()


def errors(resp: dict) -> list:
    """Devolve os ServerErrorMessage presentes na resposta (lista vazia se OK)."""
    return [b["server_error_message"] for b in resp.get("body", []) if "server_error_message" in b]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=sorted(READ_ONLY))
    ap.add_argument("payload", nargs="?", help="JSON do campo do body (sem o envelope)")
    ap.add_argument("--field", help="sobrescreve o nome do campo no body")
    a = ap.parse_args()
    resp = call(a.command, json.loads(a.payload) if a.payload else None, field=a.field)
    err = errors(resp)
    if err:
        print("ERRO:", json.dumps(err, ensure_ascii=False), file=sys.stderr)
    print(json.dumps(resp, indent=1, ensure_ascii=False))
