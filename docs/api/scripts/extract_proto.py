#!/usr/bin/env python3
"""Extrai do bundle JS do Badoo (mobile web) as definições de protobuf e a
tabela de message_type, e gera a referência em Markdown.

Os bundles são públicos (CDN, sem cookies). Baixe-os antes, por exemplo:

    https://<host>.ecdn2.badoocdn.com/i/aco/<host>.badoo.com/v2/-/mobileweb/webdist/js/es5/proto.<hash>.js
    https://<host>.ecdn2.badoocdn.com/.../es5/4449.<hash>.js   (tabela de message_type, módulo 98726)

Os nomes com hash mudam a cada deploy. Para achar os arquivos certos:
  * proto: o arquivo que contém `(0,i.zR)(o,"BadooMessage"` (ou qualquer
    `(0,X.zR)("badoo.bma"...`); hoje é `proto.*.js`.
  * tabela de message_type: o arquivo que contém `["SERVER_APP_STARTUP","server_app_startup"]`.

Uso:
    python -I extract_proto.py --proto proto.js --mt 4449.js --out ../reference

Formato de cada campo no bundle: [label, tipo, nome, (tipo_referenciado), ({default:..})]
  label: 1=optional, 2=required, 3=repeated
  tipo (FieldDescriptorProto.Type): 1 double, 2 float, 3 int64, 4 uint64, 5 int32,
       8 bool, 9 string, 11 message, 12 bytes, 13 uint32, 14 enum
Os números de campo do protobuf NÃO estão no bundle (o transporte web usa JSON
com nomes de campo), por isso a ordem listada é só a ordem de declaração.
"""
import argparse
import json
import os
import re

LABEL = {1: "optional", 2: "required", 3: "repeated"}
TYPE = {1: "double", 2: "float", 3: "int64", 4: "uint64", 5: "int32", 6: "fixed64",
        7: "fixed32", 8: "bool", 9: "string", 11: "message", 12: "bytes", 13: "uint32",
        14: "enum", 15: "sfixed32", 16: "sfixed64", 17: "sint32", 18: "sint64"}


def parse_messages(src: str) -> dict:
    msgs = {}
    for m in re.finditer(r'\(0,\w+\.zR\)\(\w+,"(\w+)",\{raw:(\[.*?\])\}\)', src):
        raw = re.sub(r"\{(\w+):", r'{"\1":', m.group(2)).replace("!0", "true").replace("!1", "false")
        try:
            msgs[m.group(1)] = json.loads(raw)
        except json.JSONDecodeError:
            msgs[m.group(1)] = None
    return msgs


def parse_message_types(src: str) -> dict:
    out = {}
    for m in re.finditer(r'\b\w\[(\d+)\]=\["([A-Z0-9_]+)"(?:,"([a-z0-9_]+)")?\]', src):
        out[int(m.group(1))] = (m.group(2), m.group(3))
    return out


def fmt_field(f):
    label, typ, name = f[0], f[1], f[2]
    ref = f[3] if len(f) > 3 and isinstance(f[3], str) else ""
    default = f[-1] if isinstance(f[-1], dict) else None
    t = TYPE.get(typ, str(typ))
    if ref:
        t = f"{t} `{ref}`"
    d = f" (default {default.get('default')})" if default else ""
    return f"| `{name}` | {LABEL.get(label, label)} | {t}{d} |"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proto", required=True)
    ap.add_argument("--mt", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    msgs = parse_messages(open(a.proto, encoding="utf-8").read())
    mts = parse_message_types(open(a.mt, encoding="utf-8").read())
    body_field_type = {f[2]: (f[3] if len(f) > 3 and isinstance(f[3], str) else None)
                       for f in (msgs.get("MessageBody") or [])}
    os.makedirs(a.out, exist_ok=True)

    with open(os.path.join(a.out, "message-types.md"), "w", encoding="utf-8") as fh:
        fh.write("# Tabela completa de `message_type` (gerada)\n\n")
        fh.write("Gerada por `scripts/extract_proto.py` a partir do bundle JS (módulo webpack 98726). "
                 "**Origem: estática (bundle)**. A coluna *campo no body* é a chave usada dentro de "
                 "`body[i]` (`MessageBody`); *tipo protobuf* é a mensagem desse campo.\n\n")
        fh.write(f"Total: {len(mts)} tipos.\n\n")
        fh.write("| message_type | nome | campo no body | tipo protobuf |\n|---:|---|---|---|\n")
        for k in sorted(mts):
            name, field = mts[k]
            ptype = body_field_type.get(field) if field else None
            fh.write(f"| {k} | `{name}` | {('`'+field+'`') if field else '—'} | {('`'+ptype+'`') if ptype else '—'} |\n")

    with open(os.path.join(a.out, "proto-messages.md"), "w", encoding="utf-8") as fh:
        fh.write("# Mensagens protobuf `badoo.bma.*` (geradas)\n\n")
        fh.write("Gerado por `scripts/extract_proto.py` a partir de `proto.*.js`. **Origem: estática (bundle)**. "
                 "Números de campo não estão no bundle; a ordem é a de declaração. Os enums aparecem só "
                 "pelo nome do tipo (os valores numéricos não são publicados no bundle — veja `../enums.md`).\n\n")
        fh.write(f"Total: {len(msgs)} mensagens.\n\n")
        for name in sorted(msgs):
            fh.write(f"## {name}\n\n")
            fields = msgs[name]
            if not fields:
                fh.write("_(sem campos ou não interpretado)_\n\n")
                continue
            fh.write("| campo | label | tipo |\n|---|---|---|\n")
            for f in fields:
                fh.write(fmt_field(f) + "\n")
            fh.write("\n")
    print(f"{len(mts)} message types, {len(msgs)} mensagens -> {a.out}")


if __name__ == "__main__":
    main()
