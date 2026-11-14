import asyncio
import base64
import hashlib
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.badoo_api.badoo.client import BadooClient
from backend.badoo_api.badoo.protocol import PINGBACK_CONSTANT, serialize
from backend.badoo_api.config import Settings
from backend.badoo_api.errors import ApiError
from backend.badoo_api.features.models import photo_url
from backend.badoo_api.main import create_app
from tests.backend_fixtures import FakeBadoo, TEST_SESSION, TEST_TOKEN, envelope


def settings(**overrides):
    return Settings(
        **{
            "access_token": TEST_TOKEN,
            "session": TEST_SESSION,
            "min_interval": 0,
            **overrides,
        }
    )


@pytest.fixture
def api():
    upstream = FakeBadoo()
    with TestClient(create_app(settings(), httpx.MockTransport(upstream))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        yield client, upstream


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/status",
        "/api/v1/me",
        "/api/v1/connections",
        "/api/v1/messages?person_id=fixture-connection",
        "/api/v1/nearby",
        "/api/v1/encounters",
        "/api/docs",
        "/api/openapi.json",
    ],
)
def test_authentication_required(api, path):
    client, upstream = api
    client.headers.pop("Authorization")
    response = client.get(path)
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    assert not upstream.calls


def test_health_and_configuration_do_not_call_badoo(api):
    client, upstream = api
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/api/v1/status").json() == {
        "configured": True,
        "paused": False,
        "read_only": False,
    }
    assert not upstream.calls


def test_own_profile_minimizes_data_and_reuses_identity(api):
    client, upstream = api
    response = client.get("/api/v1/me")
    assert response.status_code == 200
    assert response.json()["name"] == "Conta de teste"
    assert response.json()["intention"] == "Conhecer pessoas"
    assert (
        response.json()["image_url"]
        == "https://usc1.ecdn2.badoocdn.com/fixture/own-1.jpg"
    )
    assert [photo["id"] for photo in response.json()["photos"]] == [
        "fixture-own-photo-1",
        "fixture-own-photo-2",
        "fixture-own-photo-3",
    ]
    assert all(
        photo["url"].startswith("https://usc1.ecdn2.badoocdn.com/")
        for photo in response.json()["photos"]
    )
    assert "untrusted.invalid" not in response.text
    assert "private-" not in response.text and "email" not in response.json()
    assert "set-cookie" not in response.headers
    assert client.get("/api/v1/me").status_code == 200
    assert [command for command, _ in upstream.calls].count("SERVER_APP_STARTUP") == 1
    assert client.cookies.get("session") is None
    requests = [
        body for command, body in upstream.calls if command == "SERVER_GET_USER"
    ]
    for body in requests:
        requested = body["body"][0]["server_get_user"]["user_field_filter"]
        assert 370 in requested["projection"]
        assert {album["album_type"] for album in requested["request_albums"]} == {2, 7}


def test_connections_pagination_and_no_chat_side_effects(api):
    client, upstream = api
    first = client.get("/api/v1/connections?limit=2").json()
    assert first["items"][0]["last_message"] == "Prévia retornada pela API"
    assert first["items"][0]["unread"] is True
    assert (
        first["items"][0]["image_url"]
        == "https://usc1.ecdn2.badoocdn.com/fixture/peer.jpg"
    )
    assert first["next_cursor"] == "fixture-page-2"
    second = client.get("/api/v1/connections?cursor=fixture-page-2&limit=2").json()
    assert second["items"][0]["name"] == "Próxima conexão"
    assert not second["has_more"]
    assert [command for command, _ in upstream.calls] == [
        "SERVER_APP_STARTUP",
        "SERVER_GET_USER_LIST",
        "SERVER_GET_USER_LIST",
    ]


def test_nearby_and_encounters(api):
    client, upstream = api
    first = client.get("/api/v1/nearby?limit=2").json()
    assert first["next_offset"] == 2
    assert first["next_cursor"] is None
    assert client.get("/api/v1/nearby?offset=2&limit=2").json()["has_more"] is False
    result = client.get("/api/v1/encounters").json()
    assert result["likes_remaining"] == 12
    assert result["next_cursor"] == "fixture-encounter"
    assert not any(command == "SERVER_ENCOUNTERS_VOTE" for command, _ in upstream.calls)
    assert [command for command, _ in upstream.calls].count("SERVER_APP_STARTUP") == 1


def test_nearby_exposes_filterable_fields(api):
    client, upstream = api
    items = client.get("/api/v1/nearby?limit=20").json()["items"]
    by_id = {p["id"]: p for p in items}
    assert {"fixture-connection", "fixture-nb2", "fixture-nb3"} <= set(by_id)
    near = by_id["fixture-connection"]
    assert near["online"] is True
    assert near["distance_km"] == 5
    assert near["languages"] == ["Português"]
    far = by_id["fixture-nb2"]
    assert far["online"] is False and far["distance_km"] == 40
    assert far["verified"] is False
    assert by_id["fixture-nb3"]["languages"] == ["Português", "Espanhol"]
    sent = upstream.calls[-1][1]["body"][0]["server_get_user_list"]["user_field_filter"]
    # Os ids de projeção que a folder 10 realmente popula (probe 2026-11-13).
    assert {210, 230, 93, 540, 420, 330, 480, 290} <= set(sent["projection"])


def test_location_search_resolves_cities(api):
    client, upstream = api
    data = client.get("/api/v1/locations?q=Rio").json()
    labels = {item["city_id"]: item["label"] for item in data["items"]}
    assert labels[908419] == "Rio de Janeiro, Brazil"
    assert all("Rio" in item["name"] for item in data["items"])


def test_set_location_changes_account_and_is_reflected(api):
    client, upstream = api
    assert client.get("/api/v1/search-settings").json()["location_id"] == 922540
    moved = client.post("/api/v1/location", json={"city_id": 908419}).json()
    assert moved["location_id"] == 908419 and moved["location_name"] == "Rio de Janeiro"
    value = next(call for c, call in upstream.calls if c == "SERVER_SAVE_LOCATION")[
        "body"
    ][0]["p_integer"]["value"]
    assert value == 908419
    # A GET posterior reflete a nova localização.
    assert client.get("/api/v1/search-settings").json()["location_id"] == 908419
    back = client.post("/api/v1/location", json={"city_id": 922540}).json()
    assert back["location_name"] == "Itaboraí"


@pytest.mark.parametrize(
    "query",
    ["/api/v1/locations", "/api/v1/locations?q=", "/api/v1/locations?q=Rio&limit=0"],
)
def test_location_search_validates_query(api, query):
    client, upstream = api
    assert client.get(query).status_code == 422
    assert not any(c == "SERVER_SEARCH_LOCATIONS" for c, _ in upstream.calls)


def test_set_location_validates_city_id(api):
    client, upstream = api
    assert client.post("/api/v1/location", json={"city_id": 0}).status_code == 422
    assert client.post("/api/v1/location", json={}).status_code == 422
    assert not any(c == "SERVER_SAVE_LOCATION" for c, _ in upstream.calls)


def test_search_settings_read_normalizes_form(api):
    client, upstream = api
    data = client.get("/api/v1/search-settings").json()
    assert data["gender"] == "women"
    assert (data["age_min"], data["age_max"], data["age_start"], data["age_end"]) == (
        18,
        80,
        18,
        40,
    )
    assert data["distance_value"] == "d_50" and len(data["distances"]) == 3
    assert data["intention_id"] == 10003 and {o["id"] for o in data["intentions"]} == {
        10003,
        10002,
    }
    groups = {g["id"]: g for g in data["filters"]}
    assert (
        groups["relationship"]["locked"] is False
        and groups["smoking"]["locked"] is True
    )


def test_search_settings_save_applies_only_sent_edits(api):
    client, upstream = api
    result = client.post(
        "/api/v1/search-settings",
        json={
            "gender": "everyone",
            "age_end": 41,
            "distance_value": "d_100",
            "intention_id": 10002,
            "filters": {"relationship": ["Single"]},
        },
    ).json()
    assert result["gender"] == "everyone" and result["age_end"] == 41
    assert result["distance_value"] == "d_100" and result["intention_id"] == 10002
    rel = next(g for g in result["filters"] if g["id"] == "relationship")
    assert [o["id"] for o in rel["options"] if o["selected"]] == ["Single"]
    sent = upstream.calls[-1][1]["body"][0]["server_save_search_settings"]["settings"]
    assert sent["gender"] == [1, 2] and sent["age"]["end"] == 41
    assert sent["distance"]["fixed_end"] == "d_100" and sent["tiw_phrase_id"] == 10002


def test_search_settings_reject_locked_filter_before_saving(api):
    client, upstream = api
    response = client.post(
        "/api/v1/search-settings", json={"filters": {"smoking": ["Non-smoker"]}}
    )
    assert response.status_code == 422
    assert not any(c == "SERVER_SAVE_SEARCH_SETTINGS" for c, _ in upstream.calls)


@pytest.mark.parametrize(
    "payload",
    [
        {"distance_value": "d_nonexistent"},
        {"age_start": 50, "age_end": 40},
        {"age_end": 41, "age_start": 40},
        {"filters": {"relationship": ["Married"]}},
        {"filters": {"unknown": ["x"]}},
        {"intention_id": 99999},
    ],
)
def test_search_settings_invalid_edits_are_rejected(api, payload):
    client, upstream = api
    assert client.post("/api/v1/search-settings", json=payload).status_code == 422
    assert not any(c == "SERVER_SAVE_SEARCH_SETTINGS" for c, _ in upstream.calls)


def test_matches_and_likes_feed(api):
    client, upstream = api
    matches = client.get("/api/v1/matches?limit=2").json()
    assert matches["items"] and all(not p["blurred"] for p in matches["items"])
    folders = [
        call["body"][0]["server_get_user_list"]["folder_id"]
        for command, call in upstream.calls
        if command == "SERVER_GET_USER_LIST"
    ]
    assert folders == [49]
    likes = client.get("/api/v1/likes?limit=2").json()
    assert all(p["blurred"] for p in likes["items"])
    assert all(p["liked_you"] for p in likes["items"])


def test_profile_requires_a_listed_person_and_omits_visiting_source(api):
    client, upstream = api
    assert client.get("/api/v1/profile?person_id=fixture-connection").status_code == 404
    client.get("/api/v1/connections")
    profile = client.get("/api/v1/profile?person_id=fixture-connection").json()
    assert profile["age"] == 27
    assert profile["match"] is True
    assert {d["name"] for d in profile["details"]} == {"Altura"}
    sent = upstream.calls[-1][1]["body"][0]["server_get_user"]
    assert "visiting_source" not in sent


def test_send_message_delivers_and_returns_the_saved_message(api):
    client, upstream = api
    assert (
        client.post(
            "/api/v1/messages",
            json={"person_id": "fixture-connection", "text": "oi"},
        ).status_code
        == 404
    )
    client.get("/api/v1/connections")
    result = client.post(
        "/api/v1/messages",
        json={"person_id": "fixture-connection", "text": "  oi, tudo bem?  "},
    ).json()
    assert result["id"] == "9000000001"
    assert result["own"] is True
    assert result["text"] == "oi, tudo bem?"
    sent = upstream.calls[-1][1]["body"][0]["chat_message"]
    assert sent["mssg"] == "oi, tudo bem?"


def test_mark_read_and_favourite_require_a_known_person(api):
    client, upstream = api
    assert (
        client.post(
            "/api/v1/messages/read",
            json={"person_id": "fixture-connection", "timestamp": 1700000000},
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/api/v1/favourites",
            json={"person_id": "fixture-connection", "favourite": True},
        ).status_code
        == 404
    )
    client.get("/api/v1/connections")
    assert client.post(
        "/api/v1/messages/read",
        json={"person_id": "fixture-connection", "timestamp": 1700000000},
    ).json() == {"ok": True}
    assert client.post(
        "/api/v1/favourites",
        json={"person_id": "fixture-connection", "favourite": True},
    ).json() == {"ok": True}
    assert client.post(
        "/api/v1/favourites",
        json={"person_id": "fixture-connection", "favourite": False},
    ).json() == {"ok": True}
    assert upstream.calls[-2][0] == "SERVER_ADD_PERSON_TO_FOLDER"
    assert upstream.calls[-1][0] == "SERVER_REMOVE_PERSON_FROM_FOLDER"


def test_vote_requires_a_queued_profile_and_reports_match(api):
    client, upstream = api
    assert (
        client.post(
            "/api/v1/encounters/vote",
            json={"person_id": "fixture-encounter", "vote": "like"},
        ).status_code
        == 404
    )
    client.get("/api/v1/encounters")
    like = client.post(
        "/api/v1/encounters/vote",
        json={"person_id": "fixture-encounter", "vote": "like"},
    ).json()
    assert like["result"] == "match" and like["can_chat"] is True
    # O mesmo id não pode ser votado de novo sem reaparecer na fila.
    assert (
        client.post(
            "/api/v1/encounters/vote",
            json={"person_id": "fixture-encounter", "vote": "pass"},
        ).status_code
        == 404
    )


@pytest.mark.parametrize(
    "endpoint,payload",
    [
        ("/api/v1/messages", {"person_id": "fixture-connection", "text": ""}),
        ("/api/v1/messages", {"person_id": "fixture-connection", "text": "x" * 1001}),
        ("/api/v1/messages", {"person_id": "", "text": "oi"}),
        ("/api/v1/messages/read", {"person_id": "fixture-connection", "timestamp": 0}),
        ("/api/v1/encounters/vote", {"person_id": "fixture-encounter", "vote": "nope"}),
        ("/api/v1/favourites", {"person_id": "fixture-connection"}),
    ],
)
def test_write_payloads_are_validated_before_reaching_badoo(api, endpoint, payload):
    client, upstream = api
    assert client.post(endpoint, json=payload).status_code == 422
    assert not upstream.calls


@pytest.mark.parametrize(
    "query",
    [
        "connections?limit=51",
        "connections?limit=0",
        "connections?cursor=",
        "nearby?offset=-1",
        "nearby?offset=10001",
        "messages?person_id=fixture-connection&limit=51",
        "messages?person_id=fixture-connection&limit=0",
        "messages?person_id=fixture-connection&before=0",
        "messages?person_id=fixture-connection&before=9223372036854775808",
        "messages?person_id=fixture-connection&cursor=",
        "messages?person_id=",
        "messages",
    ],
)
def test_invalid_parameters_do_not_reach_badoo(api, query):
    client, upstream = api
    assert client.get("/api/v1/" + query).status_code == 422
    assert not upstream.calls


@pytest.mark.parametrize(
    "message_type,kind,code",
    [
        (124, 1, "BADOO_SESSION_EXPIRED"),
        (1, 15, "BADOO_ACTION_REQUIRED"),
        (1, 51, "BADOO_ACTION_REQUIRED"),
        (1, 25, "BADOO_ACTION_REQUIRED"),
        (1, 72, "BADOO_ACTION_REQUIRED"),
        (1, 9012, "BADOO_SIGNATURE_REJECTED"),
    ],
)
def test_envelope_errors_pause_future_requests(message_type, kind, code):
    calls = []

    def fail(request):
        calls.append(request)
        return httpx.Response(
            200,
            json={
                "message_type": 6004,
                "body": [
                    {"message_type": 246, "client_user_list": {}},
                    {
                        "message_type": message_type,
                        "server_error_message": {
                            "type": kind,
                            "error_message": "private-upstream-detail",
                        },
                    },
                ],
            },
        )

    with TestClient(create_app(settings(), httpx.MockTransport(fail))) as client:
        headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
        for _ in range(2):
            response = client.get("/api/v1/connections", headers=headers)
            assert response.status_code == 503
            assert response.json()["error"]["code"] == code
            assert "private" not in response.text
        assert len(calls) == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"body": None},
        {"body": [None]},
        envelope(
            246,
            "client_user_list",
            {"section": [{"users": [{"user_id": "x", "age": "not-a-number"}]}]},
        ),
    ],
)
def test_malformed_response_is_sanitized(payload):
    upstream = FakeBadoo()

    def malformed_after_startup(request):
        if request.url.query.decode() == "SERVER_APP_STARTUP":
            return upstream(request)
        return httpx.Response(200, json=payload)

    with TestClient(
        create_app(
            settings(),
            httpx.MockTransport(malformed_after_startup),
        )
    ) as client:
        result = client.get(
            "/api/v1/connections", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert result.status_code == 502
        assert result.json()["error"]["code"] == "UPSTREAM_PROTOCOL_ERROR"


def test_redirect_is_not_followed_and_timeout_is_mapped():
    calls = []

    def redirect(request):
        calls.append(request)
        return httpx.Response(307, headers={"Location": "https://untrusted.invalid/"})

    with TestClient(create_app(settings(), httpx.MockTransport(redirect))) as client:
        assert (
            client.get(
                "/api/v1/connections", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
            ).status_code
            == 502
        )
        assert len(calls) == 1

    def timeout(request):
        raise httpx.ReadTimeout("private-cookie", request=request)

    with TestClient(create_app(settings(), httpx.MockTransport(timeout))) as client:
        response = client.get(
            "/api/v1/connections", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert response.status_code == 504
        assert "private-cookie" not in response.text


def test_missing_session_and_missing_app_token_fail_closed():
    for configuration, expected in [
        (settings(session=""), "BADOO_NOT_CONFIGURED"),
        (settings(access_token=""), "APP_NOT_CONFIGURED"),
    ]:
        with TestClient(create_app(configuration)) as client:
            response = client.get(
                "/api/v1/me", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
            )
            assert response.status_code == 503
            assert response.json()["error"]["code"] == expected


def test_documentation_uses_basic_auth_and_declares_contracts(api):
    client, upstream = api
    client.headers["Authorization"] = (
        "Basic " + base64.b64encode(f"operator:{TEST_TOKEN}".encode()).decode()
    )
    assert client.get("/api/docs").status_code == 200
    document = client.get("/api/openapi.json").json()
    assert "/api/v1/me" in document["paths"]
    assert "Person" in document["components"]["schemas"]
    assert "MessagesPage" in document["components"]["schemas"]
    assert "/api/v1/messages" in document["paths"]
    assert document["paths"]["/api/v1/me"]["get"]["responses"]["503"]["content"][
        "application/json"
    ]["schema"]["$ref"].endswith("/ErrorResponse")
    assert "OperatorToken" in document["components"]["securitySchemes"]
    assert not upstream.calls


@pytest.mark.parametrize(
    "host",
    [
        "localhost",
        "127.0.0.1",
        "badoo.com.evil.invalid",
        "https://usc1.badoo.com",
        "usc1.badoo.com:443",
        "user@badoo.com",
    ],
)
def test_only_badoo_hosts_are_accepted(host):
    with pytest.raises(ValueError):
        settings(host=host)


@pytest.mark.parametrize(
    "url",
    [
        "http://images.badoocdn.com/a.jpg",
        "https://badoocdn.com.evil.invalid/a",
        "https://localhost/a",
        "javascript:alert(1)",
        "https://a.badoocdn.com:bad/a",
        "https://user:secret@a.badoocdn.com/a",
    ],
)
def test_untrusted_photo_urls_are_removed(url):
    assert photo_url(url) is None


@pytest.mark.parametrize(
    "url",
    [
        "//untrusted.invalid/photo.jpg",
        "///usc1.ecdn2.badoocdn.com/photo.jpg",
        "//user:secret@usc1.ecdn2.badoocdn.com/photo.jpg",
        "//usc1.ecdn2.badoocdn.com:bad/photo.jpg",
    ],
)
def test_protocol_relative_photos_keep_domain_and_transport_restrictions(url):
    assert photo_url(url) is None


def test_protocol_relative_photo_uses_https():
    assert (
        photo_url("//usc1.ecdn2.badoocdn.com/fixture/photo.jpg")
        == "https://usc1.ecdn2.badoocdn.com/fixture/photo.jpg"
    )


def test_unloaded_conversation_never_reaches_badoo(api):
    client, upstream = api
    response = client.get("/api/v1/messages?person_id=fixture-connection")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CONNECTION_NOT_LOADED"
    assert not upstream.calls


def test_message_history_is_chronological_and_preserves_sender_and_deletion(api):
    client, upstream = api
    assert client.get("/api/v1/connections").status_code == 200
    result = client.get("/api/v1/messages?person_id=fixture-connection").json()
    assert [item["id"] for item in result["items"]] == ["110", "120", "130", "140"]
    incoming, outgoing, system, deleted = result["items"]
    assert (
        incoming["own"] is False
        and incoming["text"] == "Mensagem recebida pelo backend"
    )
    assert (
        incoming["image_url"]
        == "https://usc1.ecdn2.badoocdn.com/fixture/chat-image.jpg"
    )
    assert (
        outgoing["own"] is True and outgoing["text"] == "Resposta enviada anteriormente"
    )
    assert system["system"] is True and system["own"] is False
    assert (
        deleted["deleted"] is True
        and deleted["text"] is None
        and deleted["image_url"] is None
    )
    assert result["has_more"] is True and result["next_cursor"] == "fixture-chat-page-2"
    assert result["next_before"] == 110
    assert "private-deleted-text" not in json.dumps(result)
    assert [command for command, _ in upstream.calls] == [
        "SERVER_APP_STARTUP",
        "SERVER_GET_USER_LIST",
        "SERVER_GET_CHAT_MESSAGES",
    ]
    request = upstream.calls[-1][1]["body"][0]["server_get_chat_messages"]
    assert request == {
        "chat_instance_id": "fixture-connection",
        "count": 30,
        "direction": 2,
        "inclusive": False,
        "message_id": 0,
    }


@pytest.mark.parametrize(
    "pagination, expected",
    [
        (
            "cursor=fixture-chat-page-2",
            {"prev_page_token": "fixture-chat-page-2", "message_id": 0},
        ),
        ("before=110", {"message_id": 110}),
    ],
)
def test_message_history_paginates_without_open_chat_or_read_receipts(
    api, pagination, expected
):
    client, upstream = api
    client.get("/api/v1/connections")
    result = client.get(
        f"/api/v1/messages?person_id=fixture-connection&{pagination}"
    ).json()
    assert result["items"][0]["id"] == "100"
    assert (
        result["has_more"] is False
        and result["next_cursor"] is None
        and result["next_before"] is None
    )
    sent = upstream.calls[-1][1]["body"][0]["server_get_chat_messages"]
    assert all(sent[key] == value for key, value in expected.items())
    assert all(
        command
        in {"SERVER_APP_STARTUP", "SERVER_GET_USER_LIST", "SERVER_GET_CHAT_MESSAGES"}
        for command, _ in upstream.calls
    )


def test_connection_from_next_page_can_load_history_but_unknown_id_cannot(api):
    client, upstream = api
    client.get("/api/v1/connections?cursor=fixture-page-2")
    assert client.get("/api/v1/messages?person_id=fixture-next").status_code == 200
    count = len(upstream.calls)
    result = client.get("/api/v1/messages?person_id=arbitrary-person")
    assert result.status_code == 404
    assert len(upstream.calls) == count


def test_signature_covers_exact_utf8_body_for_reads_and_writes():
    body, signature, message_type = serialize(
        "SERVER_GET_USER", {"name": "São Paulo ☕", "value": 1.0}, 1
    )
    assert signature == hashlib.md5(body + PINGBACK_CONSTANT.encode()).hexdigest()
    assert json.loads(body)["body"][0]["server_get_user"]["name"] == "São Paulo ☕"
    # Comandos de escrita assinam o mesmo envelope; destrutivos ficam fora do mapa.
    body, signature, message_type = serialize(
        "SERVER_SEND_CHAT_MESSAGE", {"mssg": "oi"}, 2
    )
    assert message_type == 104
    assert json.loads(body)["body"][0]["chat_message"]["mssg"] == "oi"
    assert signature == hashlib.md5(body + PINGBACK_CONSTANT.encode()).hexdigest()
    with pytest.raises(KeyError):
        serialize("SERVER_DELETE_ACCOUNT", {}, 3)


def test_cookie_format_accepts_colon_and_preserves_the_exact_header():
    value = "synthetic-session:with-colon_and-safe-symbols~"
    observed = []

    def handler(request):
        observed.append(request.headers["cookie"])
        if request.url.query.decode() == "SERVER_APP_STARTUP":
            return httpx.Response(
                200,
                json=envelope(
                    17,
                    "client_login_success",
                    {"user_info": {"user_id": "fixture-owner"}},
                ),
            )
        return httpx.Response(
            200, json=envelope(246, "client_user_list", {"section": []})
        )

    with TestClient(
        create_app(settings(session=value), httpx.MockTransport(handler))
    ) as client:
        response = client.get(
            "/api/v1/connections", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert response.status_code == 200
    assert observed == [f"session={value}", f"session={value}"]


@pytest.mark.parametrize(
    "container", ["client_startup", "client_common_settings", "client_change_host"]
)
def test_startup_routes_next_rpc_to_trusted_regional_host(container):
    upstream = FakeBadoo()
    observed = []

    def regional(request):
        observed.append(
            (request.url.host, request.headers["origin"], request.headers["cookie"])
        )
        response = upstream(request)
        if request.url.query.decode() != "SERVER_APP_STARTUP":
            return response
        body = response.json()
        change = {
            "secure_hosts": ["usc1.badoo.com"],
            "must_reconnect": True,
            "fallback_endpoint": "https://untrusted.invalid/never-send-credentials",
        }
        host_body = {
            container: (
                change if container == "client_change_host" else {"change_host": change}
            )
        }
        body["body"].insert(0, host_body)
        return httpx.Response(
            200, json=body, headers={"Set-Cookie": response.headers["Set-Cookie"]}
        )

    with TestClient(
        create_app(settings(host="badoo.com"), httpx.MockTransport(regional))
    ) as client:
        response = client.get(
            "/api/v1/me", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert response.status_code == 200
        assert client.app.state.badoo.host == "usc1.badoo.com"
    assert [(host, origin) for host, origin, _ in observed] == [
        ("badoo.com", "https://badoo.com"),
        ("usc1.badoo.com", "https://usc1.badoo.com"),
    ]
    assert observed[0][2] == f"session={TEST_SESSION}"
    assert observed[1][2] == "session=rotated-fixture-cookie"


@pytest.mark.parametrize(
    "target",
    [
        "untrusted.invalid",
        "badoo.com.untrusted.invalid",
        "https://usc1.badoo.com",
        "https://usc1.badoo.com/mwebapi.phtml",
        "usc1.badoo.com:443",
        "user@usc1.badoo.com",
        "127.0.0.1",
        "//usc1.badoo.com",
    ],
)
def test_startup_rejects_untrusted_or_url_shaped_secure_host(target):
    observed = []

    def malicious(request):
        observed.append(request.url.host)
        return httpx.Response(
            200,
            json={
                "body": [
                    {
                        "client_startup": {
                            "change_host": {
                                "secure_hosts": [target],
                                "must_reconnect": True,
                            }
                        }
                    },
                    {
                        "message_type": 17,
                        "client_login_success": {
                            "user_info": {"user_id": "fixture-owner"}
                        },
                    },
                ]
            },
        )

    with TestClient(
        create_app(settings(host="badoo.com"), httpx.MockTransport(malicious))
    ) as client:
        response = client.get(
            "/api/v1/nearby", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert response.status_code == 502
        assert response.json()["error"]["code"] == "UPSTREAM_PROTOCOL_ERROR"
        assert client.app.state.badoo.host == "badoo.com"
    assert observed == ["badoo.com"]


def test_startup_skips_invalid_secure_host_when_trusted_candidate_exists():
    upstream = FakeBadoo()
    observed = []

    def mixed(request):
        observed.append(request.url.host)
        response = upstream(request)
        if request.url.query.decode() != "SERVER_APP_STARTUP":
            return response
        payload = response.json()
        payload["body"].append(
            {
                "client_common_settings": {
                    "change_host": {
                        "secure_hosts": ["untrusted.invalid", "usc1.badoo.com"],
                        "must_reconnect": True,
                    }
                }
            }
        )
        return httpx.Response(
            200, json=payload, headers={"Set-Cookie": response.headers["Set-Cookie"]}
        )

    with TestClient(
        create_app(settings(host="badoo.com"), httpx.MockTransport(mixed))
    ) as client:
        response = client.get(
            "/api/v1/connections", headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )
        assert response.status_code == 200
    assert observed == ["badoo.com", "usc1.badoo.com"]


@pytest.mark.parametrize(
    "value",
    [
        "cookie;other=value",
        "cookie\r\nInjected: value",
        "cookie value",
        'cookie"value',
        "cookie\\value",
        "cookie,value",
    ],
)
def test_cookie_format_rejects_header_injection_and_invalid_separators(value):
    with pytest.raises(ValueError, match="BADOO_SESSION"):
        settings(session=value)


def test_outgoing_calls_are_serialized_and_queue_is_bounded():
    async def scenario():
        active, maximum = 0, 0

        async def handler(request):
            nonlocal active, maximum
            active += 1
            maximum = max(maximum, active)
            await asyncio.sleep(0.01)
            active -= 1
            if request.url.query.decode() == "SERVER_APP_STARTUP":
                return httpx.Response(
                    200,
                    json=envelope(
                        17,
                        "client_login_success",
                        {"user_info": {"user_id": "fixture-owner"}},
                    ),
                )
            return httpx.Response(200, json=envelope(246, "client_user_list", {}))

        client = BadooClient(settings(min_interval=0.01), httpx.MockTransport(handler))
        try:
            await client.own_id()
            results = await asyncio.gather(
                *(client.users(56, 2, None, 0) for _ in range(12)),
                return_exceptions=True,
            )
            assert maximum == 1
            assert any(
                isinstance(result, ApiError) and result.code == "UPSTREAM_BUSY"
                for result in results
            )
            assert client.waiting == 0
        finally:
            await client.close()

    asyncio.run(scenario())
