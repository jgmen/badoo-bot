"""Formato de SearchSettings usado pelo cliente web oficial (sessão 6, 2026-11-17).

O save leva em ``settings`` só ``age``, ``distance``, ``gender`` e
``location_id`` e, em ``extended_settings.filters``, só os filtros ativos com
as opções escolhidas. Essa lista substitui a anterior: o que não vai nela fica
desativado. Ver docs/api/commands/SERVER_SAVE_SEARCH_SETTINGS.md.
"""

# Limite de filtros ativos: só existe quando o GET traz extended_settings.max_filters
# (depende da sessão). Nesse caso o servidor guarda os primeiros max_filters do
# request e descarta o resto sem erro; sem o campo, guarda e aplica todos (medido
# em 2026-11-17 com 5 e 6 filtros).


def base_settings(raw: dict) -> dict:
    """SearchSettingsValues mínimo, no formato do cliente oficial."""
    current = raw.get("current_settings") or {}
    settings: dict = {}
    age = current.get("age") or {}
    if age.get("start") is not None or age.get("end") is not None:
        settings["age"] = {
            key: age[key] for key in ("start", "end") if age.get(key) is not None
        }
    distance = current.get("distance") or {}
    if distance.get("end") is not None:
        settings["distance"] = {"start": 1, "end": int(distance["end"])}
    elif distance.get("fixed_end"):
        # Formulário legado (sem MinorFeature 39).
        settings["distance"] = {"fixed_end": distance["fixed_end"]}
    if current.get("gender"):
        settings["gender"] = list(current["gender"])
    if current.get("location_id") is not None:
        settings["location_id"] = current["location_id"]
    return settings


def _selected(options) -> list[dict]:
    return [
        {"id": str(option["id"]), "selected": True}
        for option in options or []
        if option.get("selected") and option.get("id") is not None
    ]


def active_filters(raw: dict) -> list[dict]:
    """Filtros estendidos ativos, prontos para reenviar num save."""
    filters = []
    for group in (raw.get("extended_settings") or {}).get("filters") or []:
        chosen = _selected(group.get("options"))
        extra = _selected(group.get("additional_options"))
        if not chosen and not extra:
            continue
        item = {"id": str(group.get("id")), "options": chosen}
        if extra:
            item["additional_options"] = extra
        item["can_relax"] = group.get("can_relax", True) is not False
        filters.append(item)
    return filters


def normalized(filters: list[dict]) -> list[tuple]:
    """Forma comparável de uma lista de filtros (ordem e $gpb irrelevantes)."""
    return sorted(
        (
            str(item.get("id")),
            tuple(sorted(str(o.get("id")) for o in item.get("options") or [])),
            tuple(
                sorted(str(o.get("id")) for o in item.get("additional_options") or [])
            ),
            item.get("can_relax", True) is not False,
        )
        for item in filters
    )
