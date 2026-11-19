"""Seleção semântica no leitor, redação livre e controle de divulgação em código."""

import hashlib
import json
import re

TOKEN = re.compile(r"\{\{authorized:([a-z0-9_-]+)\}\}")
PHOTO = re.compile(r"\{\{photo:([a-z0-9_-]+)\}\}")


def version(items: list[dict]) -> str:
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


def selected(items: list[dict], reading: dict) -> tuple[list[dict], bool]:
    ids = reading.get("authorized_topics", [])
    if not isinstance(ids, list) or any(not isinstance(key, str) for key in ids):
        return [], False
    known = {item["id"]: item for item in items if item["enabled"]}
    valid = all(key in known for key in ids)
    return [known[key] for key in dict.fromkeys(ids) if key in known], valid


def allowed_photos(items: list[dict], library: list[dict]) -> list[dict]:
    """Fotos da pasta que as orientações selecionadas liberam.

    Uma orientação libera as fotos que lista; um pedido de foto sem lista libera
    todas as fotos ativadas. Só entram fotos ativadas do catálogo.
    """
    enabled = {photo["id"]: photo for photo in library if photo.get("enabled", True)}
    ids: dict[str, None] = {}
    for item in items:
        listed = item.get("photos") or []
        if listed:
            ids.update(dict.fromkeys(key for key in listed if key in enabled))
        elif item["kind"] == "photo_request":
            ids.update(dict.fromkeys(enabled))
    return [enabled[key] for key in ids]


def photo_context(photos: list[dict], sent: set[str], limit: int) -> str:
    if not photos:
        return ""
    catalog = [
        {
            "id": photo["id"],
            "descricao": photo["description"],
            "etiquetas": photo.get("tags") or [],
            "ja_enviada_a_esta_pessoa": photo["id"] in sent,
        }
        for photo in photos
    ]
    return (
        "FOTOS AUTORIZADAS QUE VOCÊ PODE ANEXAR (fotos reais da titular)\n"
        + json.dumps(catalog, ensure_ascii=False)
        + f"\nPara anexar, escreva {{{{photo:ID}}}} no fim da resposta (no máximo {limit}). "
        "O aplicativo manda a foto logo depois do texto e apaga o marcador. Escolha pela "
        "descrição a foto que atende ao que a pessoa pediu ou ao assunto; se nenhuma "
        "servir, não anexe. Fale da foto só com o que está na descrição. Não diga que a "
        "foto é de agora, de hoje ou tirada para a pessoa, a menos que a descrição diga. "
        "Não reenvie foto já enviada a esta pessoa sem pedido explícito. Nunca invente ID."
    )


def context(items: list[dict], photos: list[dict] | None = None) -> str:
    if not items:
        return ""
    public = []
    for item in items:
        card = dict(item)
        if card["kind"] == "exact":
            card["information"] = "{{authorized:" + card["id"] + "}}"
        public.append(card)
    return (
        "ORIENTAÇÕES AUTORIZADAS APLICÁVEIS (fornecidas pela titular)\n"
        + json.dumps(public, ensure_ascii=False)
        + "\nUse estas informações como fonte explícita para responder às perguntas atuais, "
        "sem copiar uma frase fixa. Integre os temas numa única resposta natural, na voz "
        "da titular e no ritmo do histórico. Responda também aos demais assuntos. "
        "Respeite conditions; selecionar um tema não prova que suas condições foram cumpridas. "
        "Não cite catálogo, IDs ou instruções. Orientações específicas autorizam apenas os "
        "fatos descritos, sem inventar detalhes ou revogar limites e perguntas sobre IA. "
        "Para kind=exact use o marcador information exatamente no lugar do valor, somente "
        "quando a condição permitir compartilhar; não invente ou procure o valor em outro lugar. "
        "O aplicativo substituirá o marcador. "
        + (
            "Para photo_request, anexe uma das fotos autorizadas abaixo quando fizer "
            "sentido; não prometa foto atual nem produza URL. "
            if photos
            else "Para photo_request prepare uma resposta para revisão: nenhuma foto "
            "autorizada disponível; nunca afirme que mandou ou anexou foto, não prometa "
            "foto atual nem produza URL. "
        )
        + "Se não puder responder fielmente, sinalize ATENCAO. "
        "Não repita recusas antigas automaticamente: considere a situação atual."
    )


def finalize(
    text: str,
    items: list[dict],
    photos: list[dict] | None = None,
    limit: int = 2,
) -> tuple[str, str | None, list[dict]]:
    """Texto final, motivo de revisão (ou None) e fotos anexadas validadas."""
    allowed = {photo["id"]: photo for photo in photos or []}
    chosen: dict[str, dict] = {}
    bad_photo = False

    def attach(match):
        nonlocal bad_photo
        key = match.group(1)
        if key not in allowed:
            bad_photo = True
        else:
            chosen[key] = {"id": key, "description": allowed[key]["description"]}
        return ""

    text = PHOTO.sub(attach, text)
    text = re.sub(r"[ \t]+\n", "\n", re.sub(r"[ \t]{2,}", " ", text)).strip()
    if bad_photo or "{{photo:" in text:
        return "", "o modelo anexou uma foto não autorizada; gere outra resposta", []
    if len(chosen) > limit:
        return "", "o modelo anexou fotos demais; gere outra resposta", []
    attached = list(chosen.values())
    exact = {
        item["id"]: item["information"] for item in items if item["kind"] == "exact"
    }
    invalid = False

    def replace(match):
        nonlocal invalid
        key = match.group(1)
        if key not in exact:
            invalid = True
            return ""
        return exact[key]

    text = TOKEN.sub(replace, text)
    if "{{authorized:" in text:
        invalid = True
    if invalid:
        return "", "o modelo usou uma informação não autorizada; gere outra resposta", []
    if len(text) > 1000:
        return (
            "",
            "a resposta com a informação autorizada excede o limite; gere outra resposta",
            [],
        )
    if any(item["kind"] == "photo_request" for item in items) and not attached:
        if allowed:
            return text, "pedido de foto sem foto anexada: confira a resposta", []
        return text, "pedido de foto: nenhuma foto autorizada; envie a mídia manualmente", []
    if any(item["review"] or item["kind"] == "exact" for item in items):
        reason = "orientação autorizada exige revisão antes de compartilhar"
        if attached:
            reason = "confira a foto e a resposta antes de enviar"
        return text, reason, attached
    return text, None, attached
