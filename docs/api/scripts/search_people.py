#!/usr/bin/env python3
"""Localiza usuários específicos no feed de busca (encounters + people-nearby),
onde as FOTOS SÃO REAIS (ao contrário da folder 6 "Curtiu você", que censura).

Técnica (ver `../liked-you-photo-bypass.md`): a censura da foto do liked-you é
específica daquele contexto. A MESMA pessoa, achada pela busca normal, vem com a
foto nítida. Então, de posse do `user_id`/id numérico e dos atributos vazados
(gênero, cidade), adapta-se temporariamente as SearchSettings da própria conta
para o alvo, varre o feed cruzando pelo id numérico e baixa a foto real.

SEGURANÇA / REVERSIBILIDADE:
- Lê as SearchSettings atuais AO VIVO (502) e usa como backup; restaura no fim
  (bloco finally), mesmo se der erro, e verifica campo a campo. Nada hardcoded.
- Só leitura + alteração reversível das próprias configs de busca. Não vota,
  não abre chat, não registra visita evitável.
- Respeite o anti-bot: intervalo entre chamadas (ver `../anti-bot.md`).

Pré-requisito: Chromium do projeto logado em :9222 (ver `capture_mwebapi.py`).
Dependências: requests, websocket-client, Pillow (para a métrica de nitidez).

Uso:
    python search_people.py --ids 123456789,987654321 \\
        --gender 1 --age 18-80 --distance 161 [--location-id <id_da_cidade>] \\
        [--download /tmp/found] [--enc-batches 8] [--nearby-pages 7]

Dica para pegar os ids/atributos dos likers: `python liked_you.py`.
O id numérico é o decodificado do token (ver `../enums.md#user-id-token`).
"""
import argparse, base64, hashlib, io, json, re, statistics, time
import requests
from websocket import create_connection

SECRET = "whitetelevisionbulbelectionroofhorseflying"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36")


def session_cookie(cdp):
    ver = requests.get(f"{cdp}/json/version", timeout=5).json()
    ws = create_connection(ver["webSocketDebuggerUrl"], timeout=10, suppress_origin=True)
    try:
        ws.send(json.dumps({"id": 1, "method": "Storage.getCookies"}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == 1:
                break
    finally:
        ws.close()
    for c in msg["result"]["cookies"]:
        if c["name"] == "session" and "badoo" in c.get("domain", ""):
            return c["value"]
    raise SystemExit("cookie `session` do badoo não encontrado")


def call(sess, host, mt, cmd, field, payload):
    body = {"$gpb": "badoo.bma.BadooMessage", "body": [{"message_type": mt, field: payload}],
            "message_id": 9, "message_type": mt, "version": 1, "is_background": False}
    s = json.dumps(body, separators=(",", ":"), ensure_ascii=False)
    h = {"Content-Type": "application/json", "X-Pingback": hashlib.md5((s + SECRET).encode()).hexdigest(),
         "X-Use-Session-Cookie": "1", "X-Message-type": str(mt),
         "X-User-Agent": UA, "User-Agent": UA, "Origin": f"https://{host}"}
    return requests.post(f"https://{host}/mwebapi.phtml?{cmd}", data=s.encode(),
                         headers=h, cookies={"session": sess}, timeout=30).json()


def numeric_id(tok):
    try:
        raw = base64.urlsafe_b64decode(tok[1:] + "=" * (-(len(tok) - 1) % 4))
    except Exception:
        return None
    m = re.search(rb"\d{5,}", raw)
    return m.group().decode() if m else None


def get_settings(sess, host):
    r = call(sess, host, 502, "SERVER_GET_SEARCH_SETTINGS", "server_get_search_settings",
             {"$gpb": "badoo.bma.ServerGetSearchSettings", "context_type": 1})
    for b in r.get("body", []):
        css = b.get("client_search_settings")
        if css:
            return css["current_settings"]
    raise SystemExit("não consegui ler SearchSettings: " + json.dumps(r)[:200])


def save_settings(sess, host, values, label):
    r = call(sess, host, 503, "SERVER_SAVE_SEARCH_SETTINGS", "server_save_search_settings",
             {"$gpb": "badoo.bma.ServerSaveSearchSettings", "context_type": 1, "settings": values})
    err = [b["server_error_message"] for b in r.get("body", []) if "server_error_message" in b]
    print(f"[{label}] save -> {'ERRO ' + json.dumps(err, ensure_ascii=False)[:150] if err else 'ok'}")
    return not err


def users_from(resp):
    for b in resp.get("body", []):
        cul = b.get("client_user_list")
        if cul:
            for s in cul.get("section", []):
                yield from s.get("users", [])
        enc = b.get("client_encounters")
        if enc:
            for sr in enc.get("results", []):
                if sr.get("user"):
                    yield sr["user"]


def photo_is_real(img_bytes):
    """True se a imagem tem detalhe fino (foto real); False se chapada (censurada)."""
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(io.BytesIO(img_bytes)).convert("L")
    w, h = im.size
    base = list(im.getdata())
    sm = im.resize((max(1, w // 4), max(1, h // 4)), Image.BOX).resize((w, h), Image.NEAREST)
    resid = statistics.fmean([(a - c) ** 2 for a, c in zip(base, list(sm.getdata()))])
    return resid > 8  # limiar empírico; real ~15-300, censurada ~0-3


def check(u, targets, seen, host, download):
    n = numeric_id(u.get("user_id", ""))
    if n:
        seen.add(n)
    if n not in targets:
        return False
    pp = u.get("profile_photo", {}).get("large_url", "")
    nm = u.get("name") or next((a.get("name") for a in u.get("albums", []) if a.get("name")), None)
    print(f"  *** MATCH id={n} name={nm!r} photo_path={pp.split('?')[0]}")
    if pp and download:
        import os
        os.makedirs(download, exist_ok=True)
        full = ("https:" + pp) if pp.startswith("//") else pp
        img = requests.get(full, headers={"User-Agent": UA, "Referer": f"https://{host}/"}, timeout=20).content
        fn = os.path.join(download, f"found_{n}.jpg")
        with open(fn, "wb") as f:
            f.write(img)
        real = photo_is_real(img)
        print(f"      -> {fn} ({len(img)//1024} KB) foto_real={real}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="ids numéricos alvo, separados por vírgula")
    ap.add_argument("--gender", type=int, help="gênero procurado (1 ou 2); omitir mantém o atual")
    ap.add_argument("--age", help="faixa, ex. 18-80")
    ap.add_argument("--distance", type=int, help="raio (unidade da conta; máx ~161)")
    ap.add_argument("--location-id", type=int, help="centro da busca (resolva via SERVER_SEARCH_LOCATIONS)")
    ap.add_argument("--download", help="pasta para salvar as fotos encontradas")
    ap.add_argument("--enc-batches", type=int, default=8)
    ap.add_argument("--nearby-pages", type=int, default=7)
    ap.add_argument("--cdp", default="http://127.0.0.1:9222")
    ap.add_argument("--host", default="usc1.badoo.com")
    ap.add_argument("--delay", type=float, default=3.8)
    a = ap.parse_args()
    targets = set(a.ids.split(","))
    sess = session_cookie(a.cdp)

    backup = get_settings(sess, a.host)       # backup AO VIVO
    modified = json.loads(json.dumps(backup))  # cópia
    if a.gender is not None:
        modified["gender"] = [a.gender]
    if a.age:
        s, e = a.age.split("-")
        modified.setdefault("age", {"$gpb": "badoo.bma.SliderValue"}).update({"start": int(s), "end": int(e)})
    if a.distance is not None:
        modified.setdefault("distance", {"$gpb": "badoo.bma.SliderValue"})["end"] = a.distance
    if a.location_id is not None:
        modified["location_id"] = a.location_id

    seen, hits = set(), 0
    try:
        if not save_settings(sess, a.host, modified, "modificado"):
            return
        time.sleep(a.delay)
        proj = [200, 210, 340, 370]
        last = None
        for i in range(a.enc_batches):
            ge = {"$gpb": "badoo.bma.ServerGetEncounters", "context": 1, "number": 20,
                  "user_field_filter": {"projection": proj, "profile_photo_request": {"return_large_url": True}}}
            if last:
                ge["last_person_id"] = last
            r = call(sess, a.host, 81, "SERVER_GET_ENCOUNTERS", "server_get_encounters", ge)
            us = list(users_from(r))
            if not us:
                print(f"[enc {i}] vazio"); break
            for u in us:
                hits += check(u, targets, seen, a.host, a.download)
            last = us[-1].get("user_id")
            print(f"[enc {i}] n={len(us)} vistos={len(seen)} achados={[t for t in targets if t in seen]}")
            time.sleep(a.delay)
        for off in range(0, a.nearby_pages * 90, 90):
            r = call(sess, a.host, 245, "SERVER_GET_USER_LIST", "server_get_user_list",
                     {"folder_id": 10, "source": 117, "preferred_count": 90, "offset": off,
                      "user_field_filter": {"projection": proj, "profile_photo_request": {"return_large_url": True}}})
            us = list(users_from(r))
            if not us:
                print(f"[nearby {off}] vazio"); break
            for u in us:
                hits += check(u, targets, seen, a.host, a.download)
            print(f"[nearby {off}] n={len(us)} vistos={len(seen)} achados={[t for t in targets if t in seen]}")
            time.sleep(a.delay)
    finally:
        print("--- restaurando SearchSettings originais ---")
        save_settings(sess, a.host, backup, "restauro")
        now = get_settings(sess, a.host)
        same = (now.get("gender") == backup.get("gender")
                and now.get("age", {}).get("end") == backup.get("age", {}).get("end")
                and now.get("distance", {}).get("end") == backup.get("distance", {}).get("end")
                and now.get("location_id") == backup.get("location_id"))
        print(f"verificação restauro: {'OK IDÊNTICO' if same else 'DIVERGENTE — conferir manualmente!'}")
    print(f"\n=== vistos {len(seen)} ids; achados={sorted(t for t in targets if t in seen)} ===")


if __name__ == "__main__":
    main()
