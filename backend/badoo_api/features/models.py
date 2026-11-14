import re
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

from ..errors import ApiError


def distance_km(text: str | None) -> int | None:
    """Número de distância que vem embutido no texto (ex.: "~20 km away").

    O texto é localizado e pode estar em km ou milhas; serve para ordenar e
    filtrar na interface, não como medida exata.
    """
    if not isinstance(text, str):
        return None
    match = re.search(r"\d+", text.replace(",", ""))
    return int(match.group()) if match else None


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class ConnectionStatus(BaseModel):
    configured: bool
    paused: bool
    read_only: bool = False


class Detail(BaseModel):
    name: str
    value: str


class Photo(BaseModel):
    id: str
    url: str


class Person(BaseModel):
    id: str
    name: str
    age: int | None = None
    city: str | None = None
    image_url: str | None = None
    verified: bool | None = None
    status: str | None = None
    about: str | None = None
    intention: str | None = None
    distance: str | None = None
    distance_km: int | None = None
    online: bool = False
    languages: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    unread: bool = False
    last_message: str | None = None
    photos: list[Photo] = Field(default_factory=list)
    details: list[Detail] = Field(default_factory=list)
    favourite: bool | None = None
    match: bool | None = None
    liked_you: bool = False
    blurred: bool = False


class ChatMessage(BaseModel):
    id: str
    text: str | None = None
    own: bool
    created_at: int | None = None
    kind: int = 1
    image_url: str | None = None
    deleted: bool = False
    system: bool = False
    read: bool | None = None


class SendMessage(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    text: str = Field(min_length=1, max_length=1000)


class MarkRead(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    timestamp: int = Field(ge=1, le=9223372036854775807)


class Vote(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    vote: Literal["like", "pass"]


class VoteResult(BaseModel):
    result: Literal["accepted", "match", "quota_reached", "action_required", "message"]
    message: str | None = None
    can_chat: bool = False


class Favourite(BaseModel):
    person_id: str = Field(min_length=1, max_length=512)
    favourite: bool


class Done(BaseModel):
    ok: Literal[True] = True


GENDER_BY_CHOICE = {"men": [1], "women": [2], "everyone": [1, 2]}
GenderChoice = Literal["men", "women", "everyone"]


class DistanceOption(BaseModel):
    value: str
    label: str
    position: int


class IntentionOption(BaseModel):
    id: int
    label: str


class FilterOption(BaseModel):
    id: str
    label: str
    selected: bool = False


class FilterGroup(BaseModel):
    id: str
    title: str
    multi: bool
    locked: bool = False
    options: list[FilterOption] = Field(default_factory=list)


class SearchSettings(BaseModel):
    gender: GenderChoice
    age_min: int
    age_max: int
    age_start: int
    age_end: int
    age_min_range: int = 1
    distances: list[DistanceOption] = Field(default_factory=list)
    distance_value: str | None = None
    intentions: list[IntentionOption] = Field(default_factory=list)
    intention_id: int | None = None
    filters: list[FilterGroup] = Field(default_factory=list)
    location_name: str | None = None
    location_id: int | None = None


class LocationResult(BaseModel):
    city_id: int
    name: str
    region: str | None = None
    country: str | None = None
    label: str


class LocationResults(BaseModel):
    items: list[LocationResult] = Field(default_factory=list)


class SetLocation(BaseModel):
    city_id: int = Field(ge=1, le=2147483647)


class SearchEdits(BaseModel):
    gender: GenderChoice | None = None
    age_start: int | None = Field(default=None, ge=18, le=120)
    age_end: int | None = Field(default=None, ge=18, le=120)
    distance_value: str | None = Field(default=None, max_length=128)
    intention_id: int | None = Field(default=None, ge=0, le=2147483647)
    filters: dict[str, list[str]] | None = None


def gender_choice(values: list) -> GenderChoice:
    unique = {int(v) for v in values or [] if isinstance(v, (int, float))}
    if unique == {1}:
        return "men"
    if unique == {2}:
        return "women"
    return "everyone"


def search_settings(raw: dict) -> SearchSettings:
    current = raw.get("current_settings") or {}
    form = raw.get("settings_form") or {}
    age = current.get("age") or {}
    age_slider = form.get("age_slider_settings") or {}
    distance = current.get("distance") or {}
    dist_slider = form.get("distance_slider_settings") or {}
    distances = [
        DistanceOption(
            value=str(item.get("value")),
            label=str(item.get("name") or item.get("value")),
            position=int(item.get("position") or 0),
        )
        for item in dist_slider.get("fixed_values") or []
        if item.get("value")
    ]
    intentions = [
        IntentionOption(
            id=int(item["tiw_phrase_id"]),
            label=str(item.get("tiw_phrase") or item["tiw_phrase_id"]),
        )
        for item in form.get("tiw_ideas") or []
        if item.get("tiw_phrase_id") is not None
    ]
    groups = []
    for group in (raw.get("extended_settings") or {}).get("filters") or []:
        options = [
            FilterOption(
                id=str(option.get("id")),
                label=str(option.get("display_text") or option.get("id")),
                selected=bool(option.get("selected")),
            )
            for option in group.get("options") or []
            if option.get("id") is not None
        ]
        groups.append(
            FilterGroup(
                id=str(group.get("id")),
                title=str(
                    group.get("title") or group.get("display_text") or group.get("id")
                ),
                multi=group.get("select_type") != 2,
                locked=bool(group.get("is_locked")),
                options=options,
            )
        )
    age_min = int(age_slider.get("min_value") or 18)
    age_max = int(age_slider.get("max_value") or 99)
    return SearchSettings(
        gender=gender_choice(current.get("gender")),
        age_min=age_min,
        age_max=age_max,
        age_start=int(age.get("start") or age_min),
        age_end=int(age.get("end") or age_max),
        age_min_range=int(age_slider.get("min_range") or 1),
        distances=distances,
        distance_value=distance.get("fixed_end")
        or (str(distance["end"]) if distance.get("end") is not None else None),
        intentions=intentions,
        intention_id=current.get("tiw_phrase_id"),
        filters=groups,
        location_name=form.get("location_name"),
        location_id=current.get("location_id"),
    )


def location_results(locations: list[dict]) -> LocationResults:
    items = []
    for location in locations:
        city = location.get("city") or {}
        if not city.get("id") or not city.get("name"):
            continue
        region = (location.get("region") or {}).get("name")
        country = (location.get("country") or {}).get("name")
        parts = [city["name"]] + [
            p for p in (region, country) if p and p != city["name"]
        ]
        items.append(
            LocationResult(
                city_id=int(city["id"]),
                name=str(city["name"]),
                region=region,
                country=country,
                label=", ".join(dict.fromkeys(parts)),
            )
        )
    return LocationResults(items=items)


def apply_search_edits(raw: dict, edits: SearchEdits) -> tuple[dict, dict | None]:
    """Aplica as alterações sobre a estrutura crua do servidor (ida e volta).

    Preserva os objetos originais e só mexe no que o operador mudou. Valida
    contra o formulário para rejeitar valores fora do catálogo ou filtros
    bloqueados, sem chegar a gravar.
    """
    import copy

    view = search_settings(raw)
    settings = copy.deepcopy(raw.get("current_settings") or {})
    extended = (
        copy.deepcopy(raw.get("extended_settings"))
        if raw.get("extended_settings")
        else None
    )

    if edits.gender is not None:
        settings["gender"] = GENDER_BY_CHOICE[edits.gender]
    start = edits.age_start if edits.age_start is not None else view.age_start
    end = edits.age_end if edits.age_end is not None else view.age_end
    if edits.age_start is not None or edits.age_end is not None:
        if (
            not (view.age_min <= start <= end <= view.age_max)
            or end - start < view.age_min_range
        ):
            raise ApiError("INVALID_PARAMETERS", "Faixa etária fora do permitido.", 422)
        settings.setdefault("age", {})
        settings["age"]["start"] = start
        settings["age"]["end"] = end
    if edits.distance_value is not None:
        if edits.distance_value not in {option.value for option in view.distances}:
            raise ApiError(
                "INVALID_PARAMETERS", "Distância fora das opções disponíveis.", 422
            )
        settings.setdefault("distance", {})
        settings["distance"].pop("end", None)
        settings["distance"]["fixed_end"] = edits.distance_value
    if edits.intention_id is not None:
        if edits.intention_id and edits.intention_id not in {
            item.id for item in view.intentions
        }:
            raise ApiError(
                "INVALID_PARAMETERS", "Intenção fora das opções disponíveis.", 422
            )
        settings["tiw_phrase_id"] = edits.intention_id
    if edits.filters:
        groups = {group.id: group for group in view.filters}
        raw_groups = {
            str(g.get("id")): g for g in (extended or {}).get("filters") or []
        }
        for filter_id, option_ids in edits.filters.items():
            group = groups.get(filter_id)
            if group is None or filter_id not in raw_groups:
                raise ApiError("INVALID_PARAMETERS", "Filtro desconhecido.", 422)
            if group.locked:
                raise ApiError(
                    "FILTER_LOCKED", f"O filtro “{group.title}” exige premium.", 422
                )
            valid = {option.id for option in group.options}
            chosen = set(option_ids)
            if not chosen <= valid:
                raise ApiError("INVALID_PARAMETERS", "Opção de filtro inválida.", 422)
            if not group.multi and len(chosen) > 1:
                raise ApiError(
                    "INVALID_PARAMETERS", "Este filtro aceita uma opção.", 422
                )
            for option in raw_groups[filter_id].get("options") or []:
                option["selected"] = str(option.get("id")) in chosen
    return settings, extended


class MessagesPage(BaseModel):
    items: list[ChatMessage]
    has_more: bool = False
    next_cursor: str | None = None
    next_before: int | None = None


class PeoplePage(BaseModel):
    items: list[Person]
    next_cursor: str | None = None
    next_offset: int | None = None
    has_more: bool = False
    likes_remaining: int | None = None


def photo_url(value: str | None) -> str | None:
    if not isinstance(value, str):
        return None
    if value.startswith("//") and not value.startswith("///"):
        value = "https:" + value
    try:
        parsed = urlsplit(value)
        port = parsed.port
        host = parsed.hostname or ""
    except ValueError:
        return None
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or port not in (None, 443)
    ):
        return None
    if not any(
        host == suffix or host.endswith("." + suffix)
        for suffix in ("badoocdn.com", "badoo.com")
    ):
        return None
    return value


def person(raw: dict, blurred: bool = False) -> Person:
    photo = raw.get("profile_photo") or {}
    city = raw.get("city") or {}
    intention = raw.get("tiw_idea") or {}
    message = raw.get("last_message") or {}
    photos = {}
    candidates = [photo]
    for album in raw.get("albums") or []:
        candidates.extend(album.get("photos") or [])
    for candidate in candidates:
        url = next(
            (
                safe
                for key in ("large_url", "preview_url", "square_face_url")
                if (safe := photo_url(candidate.get(key)))
            ),
            None,
        )
        if url:
            key = str(candidate.get("id") or url)
            photos[key] = Photo(id=key, url=url)
    name = raw.get("name")
    if not name:
        for album in raw.get("albums") or []:
            title = album.get("name") or ""
            if title.startswith("Photos of "):
                name = title.removeprefix("Photos of ").strip()
                break
    details = []
    for field in raw.get("profile_fields") or []:
        label, value = field.get("name"), field.get("display_value") or field.get(
            "value"
        )
        if isinstance(label, str) and isinstance(value, str) and label and value:
            details.append(Detail(name=label, value=value))
    badges = raw.get("system_badges") or []
    liked = raw.get("their_vote") in (2, 7) or any(
        isinstance(b, dict) and b.get("type") == 6 for b in badges
    )
    distance_text = raw.get("distance_long") or raw.get("distance_short")
    languages = [
        item["name"] for item in raw.get("spoken_languages") or [] if item.get("name")
    ]
    return Person(
        id=str(raw["user_id"]),
        name=name or "Perfil sem nome",
        age=raw.get("age"),
        city=city.get("name"),
        image_url=next(iter(photos.values())).url if photos else None,
        photos=list(photos.values()),
        verified=raw.get("is_verified"),
        status=raw.get("online_status_text"),
        about="\n".join(raw.get("displayed_about_me") or []) or None,
        intention=intention.get("tiw_phrase"),
        distance=distance_text,
        distance_km=distance_km(distance_text),
        online=raw.get("online_status") == 1,
        languages=languages,
        interests=[
            item["name"] for item in raw.get("interests", []) if item.get("name")
        ],
        unread=bool(raw.get("is_unread") or raw.get("unread_messages_count")),
        last_message=message.get("mssg")
        or message.get("display_message")
        or raw.get("display_message"),
        details=details,
        favourite=raw.get("is_favourite"),
        match=raw.get("is_match"),
        liked_you=liked,
        # blurred vem do chamador: só a folder 6 sem premium devolve foto
        # censurada, e isso não dá para detectar pela URL (toda foto usa /hidden).
        blurred=blurred,
    )


def people_page(
    raw: dict, offset: int | None = None, limit: int = 20, blurred: bool = False
) -> PeoplePage:
    sections = raw.get("section") or []
    users = [user for section in sections for user in section.get("users", [])]
    unique = {
        str(user["user_id"]): person(user, blurred)
        for user in users
        if user.get("user_id")
    }
    cursor = raw.get("page_token") or next(
        (s["page_token"] for s in sections if s.get("page_token")), None
    )
    has_more = (
        bool(cursor)
        if offset is None
        else bool(users) and not all(s.get("last_block", False) for s in sections)
    )
    return PeoplePage(
        items=list(unique.values()),
        next_cursor=cursor if offset is None else None,
        next_offset=offset + limit if offset is not None and has_more else None,
        has_more=has_more,
    )


def messages_page(raw: dict, person_id: str) -> MessagesPage:
    instance = raw.get("chat_instance") or {}
    peer = str(instance.get("uid") or person_id)
    items = []
    for message in raw.get("messages") or []:
        if not message.get("uid"):
            continue
        kind = message.get("message_type", 1)
        system = kind == 22 and message.get("allow_reply") is False
        deleted = bool(message.get("deleted"))
        items.append(
            ChatMessage(
                id=str(message["uid"]),
                text=(
                    None
                    if deleted
                    else message.get("mssg") or message.get("display_message") or None
                ),
                own=not system
                and bool(message.get("from_person_id"))
                and str(message["from_person_id"]) != peer,
                created_at=message.get("date_created") or message.get("date_modified"),
                kind=kind,
                image_url=None if deleted else photo_url(message.get("image_url")),
                deleted=deleted,
                system=system,
                read=message.get("read"),
            )
        )
    items.sort(
        key=lambda item: (
            item.created_at or 0,
            int(item.id) if item.id.isdecimal() else 0,
        )
    )
    has_more = bool(raw.get("has_more"))
    cursor = raw.get("prev_page_token")
    oldest = next(
        (
            int(item.id)
            for item in items
            if item.id.isdecimal() and 0 < int(item.id) <= 9223372036854775807
        ),
        None,
    )
    return MessagesPage(
        items=items,
        has_more=has_more and bool(cursor or oldest),
        next_cursor=cursor if has_more else None,
        next_before=oldest if has_more else None,
    )


def chat_message(raw: dict, person_id: str) -> ChatMessage:
    page = messages_page(
        {"messages": [raw], "chat_instance": {"uid": person_id}}, person_id
    )
    if not page.items:
        raise KeyError("uid")
    return page.items[0]


def vote_result(raw: dict) -> VoteResult:
    kind = raw.get("vote_response_type")
    message = raw.get("message") or None
    if kind == 3:
        return VoteResult(
            result="match",
            message=message,
            can_chat=raw.get("can_chat", True) is not False,
        )
    if kind == 5:
        action = (raw.get("feature") or {}).get("required_action")
        return VoteResult(
            result="quota_reached" if action in (4, 9) else "action_required",
            message=message,
        )
    if kind == 6:
        return VoteResult(result="message", message=message)
    return VoteResult(result="accepted", message=message)
