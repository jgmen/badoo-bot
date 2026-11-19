"""Respostas inteiramente fictícias; nenhum dado capturado da conta."""

import copy
import hashlib
import json

import httpx

from backend.badoo_api.badoo.protocol import PINGBACK_CONSTANT

TEST_TOKEN = "integration-test-access-token-0123456789"
TEST_SESSION = "fixture-session-not-a-real-cookie"

# Formulário novo (MinorFeature 39 + 674), no formato observado em 2026-11-17.
SEARCH_SETTINGS = {
    "current_settings": {
        "gender": [2],
        "age": {"start": 18, "end": 40},
        "distance": {"end": 12},
        "tiw_phrase_id": 10003,
    },
    "settings_form": {
        "age_slider_settings": {
            "min_value": 18,
            "max_value": 80,
            "step": 1,
            "min_range": 4,
        },
        "distance_slider_settings": {
            "min_value": 2,
            "max_value": 161,
            "step": 1,
            "unit_type": 1,
        },
        "tiw_ideas": [
            {"tiw_phrase_id": 10003, "tiw_phrase": "Namorar"},
            {"tiw_phrase_id": 10002, "tiw_phrase": "Conversar"},
        ],
        "is_gender_hidden": False,
    },
    "extended_settings": {
        "filters": [
            {
                "id": "relationship",
                "display_text": "Relationship",
                "select_type": 1,
                "options": [
                    {"id": "Single", "display_text": "Solteiro(a)"},
                    {"id": "Taken", "display_text": "Comprometido(a)"},
                ],
            },
            {
                "id": "pet",
                "display_text": "Pets",
                "select_type": 2,
                "options": [
                    {"id": "Cat", "display_text": "Gato(s)"},
                    {"id": "Dog", "display_text": "Cachorro(s)"},
                    {"id": "None", "display_text": "Nenhum"},
                ],
            },
            {
                "id": "height",
                "display_text": "Height",
                "select_type": 3,
                "options": [
                    {"id": "-1", "display_text": "Sem mínimo"},
                    {"id": "2", "display_text": "150 cm"},
                    {"id": "3", "display_text": "160 cm"},
                ],
                "additional_options": [
                    {"id": "-1", "display_text": "Sem máximo"},
                    {"id": "4", "display_text": "169 cm"},
                    {"id": "5", "display_text": "179 cm"},
                ],
            },
            {
                "id": "languages",
                "display_text": "Language",
                "select_type": 1,
                "options": [
                    {"id": "en", "display_text": "Inglês"},
                    {"id": "pt", "display_text": "Português"},
                ],
            },
            {
                "id": "verified",
                "display_text": "Photo verified",
                "select_type": 1,
                "options": [{"id": "1", "display_text": "Só verificados"}],
            },
            {
                "id": "smoking",
                "display_text": "Smoking",
                "select_type": 1,
                "is_locked": True,
                "options": [{"id": "Non-smoker", "display_text": "Não fumante"}],
            },
        ],
    },
}

OWN_USER = {
    "user_id": "fixture-owner",
    "name": "Conta de teste",
    "age": 29,
    "city": {"name": "São Paulo"},
    "is_verified": True,
    "displayed_about_me": ["Perfil retornado pelo backend de teste."],
    "email": "private@example.invalid",
    "phone": "private-phone",
    "tiw_idea": {"tiw_phrase": "Conhecer pessoas"},
    "profile_photo": {
        "id": "fixture-own-photo-1",
        "large_url": "//usc1.ecdn2.badoocdn.com/fixture/own-1.jpg",
    },
    "albums": [
        {
            "album_type": 2,
            "photos": [
                {
                    "id": "fixture-own-photo-1",
                    "large_url": "//usc1.ecdn2.badoocdn.com/fixture/own-1.jpg",
                },
                {
                    "id": "fixture-own-photo-2",
                    "large_url": "//usc1.ecdn2.badoocdn.com/fixture/own-2.jpg",
                },
                {
                    "id": "fixture-untrusted-photo",
                    "large_url": "https://untrusted.invalid/private.jpg",
                },
            ],
        },
        {
            "album_type": 7,
            "photos": [
                {
                    "id": "fixture-own-photo-3",
                    "large_url": "//usc1.ecdn2.badoocdn.com/fixture/own-3.jpg",
                }
            ],
        },
    ],
}


def envelope(message_type, key, payload):
    return {
        "message_type": message_type,
        "body": [{"message_type": message_type, key: payload}],
    }


FIXTURE_CITIES = {
    922540: ("Itaboraí", "Rio de Janeiro", "Brazil"),
    908419: ("Rio de Janeiro", "Rio de Janeiro", "Brazil"),
    908737: ("São Paulo", "São Paulo", "Brazil"),
}


class FakeBadoo:
    def __init__(self):
        self.calls = []
        self.started = False
        self.location_id = 922540
        self.minor_features = None
        self.search_current = copy.deepcopy(SEARCH_SETTINGS["current_settings"])
        # Filtros estendidos ativos: {id: (options, additional_options, can_relax)}.
        self.search_active = {}
        # Simula o servidor zerando os filtros estendidos num novo startup.
        self.reset_filters_on_startup = True
        # Como no servidor: algumas sessões trazem max_filters e são cortadas
        # nos primeiros N do request; outras não têm limite.
        self.max_filters = 3
        # Uploads de foto do chat (endpoint externo tipo 5).
        self.uploads = []

    def search_view(self):
        view = copy.deepcopy(SEARCH_SETTINGS)
        view["current_settings"] = copy.deepcopy(self.search_current)
        if self.max_filters:
            view["extended_settings"]["max_filters"] = self.max_filters
        view["current_settings"]["location_id"] = self.location_id
        view["settings_form"]["location_name"] = FIXTURE_CITIES.get(
            self.location_id, ("Desconhecida",)
        )[0]
        for group in view["extended_settings"]["filters"]:
            chosen, extra, relax = self.search_active.get(group["id"], ([], [], True))
            group["can_relax"] = relax
            for option in group.get("options") or []:
                option["selected"] = option["id"] in chosen
            for option in group.get("additional_options") or []:
                option["selected"] = option["id"] in extra
        return view

    def __call__(self, request):
        if request.url.path == "/upload/chat-photo.phtml":
            # Como o chat web: multipart com o campo "file" e o cookie da sessão.
            assert request.headers["cookie"] == "session=rotated-fixture-cookie"
            assert b'name="file"' in request.content
            self.uploads.append(request.content)
            return httpx.Response(200, json={"photo_id": "777"})
        command = request.url.query.decode()
        expected = hashlib.md5(request.content + PINGBACK_CONSTANT.encode()).hexdigest()
        assert request.headers["x-pingback"] == expected
        assert request.headers["x-use-session-cookie"] == "1"
        assert request.headers["cookie"].count("session=") == 1
        payload = json.loads(request.content)
        self.calls.append((command, payload))
        if command == "SERVER_APP_STARTUP":
            self.started = True
            startup = payload["body"][0]["server_app_startup"]
            self.minor_features = startup.get("supported_minor_features")
            if self.reset_filters_on_startup:
                self.search_active = {}
            response = envelope(
                17,
                "client_login_success",
                {
                    "session_id": "private-session-id",
                    "secret_token": "private-secret",
                    "user_info": OWN_USER,
                },
            )
            response["body"].append(
                {
                    "message_type": 3,
                    "client_common_settings": {
                        "external_endpoints": [
                            {"type": 4, "url": "https://usc1.badoo.com/upload/p.phtml"},
                            {
                                "type": 5,
                                "url": "http://usc1.badoo.com/upload/chat-photo.phtml",
                            },
                            {"type": 9, "url": "https://evil.example/upload"},
                        ]
                    },
                }
            )
            return httpx.Response(
                200,
                json=response,
                headers={
                    "Set-Cookie": "session=rotated-fixture-cookie; Domain=.badoo.com; Path=/; Secure; HttpOnly"
                },
            )
        assert (
            self.started
        ), "The upstream session must be bootstrapped before querying account data"
        if command == "SERVER_GET_USER":
            params = payload["body"][0]["server_get_user"]
            assert request.headers["cookie"] == "session=rotated-fixture-cookie"
            if params["user_id"] == OWN_USER["user_id"]:
                return httpx.Response(200, json=envelope(404, "user", OWN_USER))
            # Perfil de terceiro: sem visiting_source (SERVER_GET_USER.md, sessão 3).
            assert "visiting_source" not in params
            return httpx.Response(
                200,
                json=envelope(
                    404,
                    "user",
                    {
                        "user_id": params["user_id"],
                        "name": "Perfil detalhado",
                        "age": 27,
                        "displayed_about_me": ["Bio retornada pelo backend de teste."],
                        "profile_fields": [
                            {"id": 1, "name": "Altura", "display_value": "1,70 m"},
                            {"id": 2, "name": "private", "value": None},
                        ],
                        "interests": [{"name": "Trilhas"}],
                        "is_favourite": True,
                        "is_match": True,
                        "profile_photo": {
                            "id": "fixture-peer-photo",
                            "large_url": "//usc1.ecdn2.badoocdn.com/fixture/peer.jpg",
                        },
                    },
                ),
            )
        if command == "SERVER_SEND_CHAT_MESSAGE":
            sent = payload["body"][0]["chat_message"]
            assert sent["from_person_id"] == OWN_USER["user_id"]
            assert sent["to_person_id"] in {"fixture-connection", "fixture-next"}
            assert sent["message_type"] in (1, 19) and sent["read"] is False
            if sent["message_type"] == 19:
                assert sent["mssg"] == ""
                assert sent["multimedia"] == {
                    "format": 1,
                    "photo": {"id": "777"},
                    "visibility": {"visibility_type": 4},
                }
            return httpx.Response(
                200,
                json=envelope(
                    151,
                    "chat_message_received",
                    {
                        "uid": sent["uid"],
                        "success": True,
                        "chat_message": {
                            "uid": "9000000001",
                            "from_person_id": OWN_USER["user_id"],
                            "to_person_id": sent["to_person_id"],
                            "mssg": sent["mssg"],
                            "message_type": sent["message_type"],
                            "date_created": 1700000100,
                            "read": False,
                        },
                    },
                ),
            )
        if command == "SERVER_CHAT_MESSAGE_READ":
            read = payload["body"][0]["chat_message_read"]
            assert read["user_id"] in {"fixture-connection", "fixture-next"}
            assert read["read_timestamp"] >= 1
            return httpx.Response(
                200, json=envelope(387, "client_acknowledge_command", {})
            )
        if command == "SERVER_ENCOUNTERS_VOTE":
            params = payload["body"][0]["server_encounters_vote"]
            assert params["person_id"] == "fixture-encounter"
            assert params["vote"] in (2, 3)
            match = params["vote"] == 2
            return httpx.Response(
                200,
                json=envelope(
                    132,
                    "client_vote_response",
                    {
                        "vote_response_type": 3 if match else 1,
                        "person_id": "fixture-encounter",
                        "can_chat": True,
                        "quota": {"yes_votes_quota": 11},
                    },
                ),
            )
        if command in {
            "SERVER_ADD_PERSON_TO_FOLDER",
            "SERVER_REMOVE_PERSON_FROM_FOLDER",
        }:
            action = payload["body"][0]["server_folder_action"]
            assert action["folder_id"] == 4
            assert action["person_id"] in {"fixture-connection", "fixture-next"}
            return httpx.Response(
                200, json=envelope(387, "client_acknowledge_command", {})
            )
        if command == "SERVER_GET_USER_LIST":
            params = payload["body"][0]["server_get_user_list"]
            folder = params["folder_id"]
            following = (
                params.get("page_token") == "fixture-page-2"
                or params.get("offset", 0) > 0
            )
            if folder == 6:
                # Folder 6 sem premium: nome/idade bloqueados; 1º nome vaza no álbum.
                liker = {
                    "user_id": "fixture-liker",
                    "their_vote": 2,
                    "system_badges": [{"type": 6, "name": "🔥"}],
                    "profile_fields": [
                        {"id": 1, "name": "Signo", "display_value": "Áries"}
                    ],
                    "albums": [
                        {
                            "album_type": 2,
                            "name": "Photos of Alex",
                            "photos": [
                                {
                                    "id": "fixture-liker-photo",
                                    "large_url": "//usc1.ecdn2.badoocdn.com/fixture/liker.jpg",
                                }
                            ],
                        }
                    ],
                }
                return httpx.Response(
                    200,
                    json=envelope(
                        246,
                        "client_user_list",
                        {"section": [{"users": [liker], "last_block": True}]},
                    ),
                )
            peer_photo = {
                "id": "fixture-peer-photo",
                "large_url": "//usc1.ecdn2.badoocdn.com/fixture/peer.jpg",
            }
            user = {
                "user_id": "fixture-next" if following else "fixture-connection",
                "name": "Próxima conexão" if following else "Conexão de teste",
                "age": 28,
                "city": {"name": "Curitiba"},
                "is_match": folder == 49,
                "is_unread": not following,
                "last_message": {
                    "mssg": "Prévia retornada pela API",
                    "from_person_id": "private-sender",
                },
                "display_message": "Prévia retornada pela API",
                "profile_photo": peer_photo,
                "email": "private@example.invalid",
                "interests": [{"name": "Café"}],
            }
            users = [user]
            if folder == 10 and not following:
                # Vários perfis variados para exercitar os filtros do cliente.
                user.update(
                    {
                        "online_status": 1,
                        "distance_long": "~5 km de distância",
                        "spoken_languages": [{"name": "Português"}],
                        "is_verified": True,
                    }
                )
                users = [
                    user,
                    {
                        "user_id": "fixture-nb2",
                        "name": "Marina Teste",
                        "age": 35,
                        "city": {"name": "Niterói"},
                        "online_status": 3,
                        "distance_long": "~40 km de distância",
                        "spoken_languages": [{"name": "Inglês"}],
                        "is_verified": False,
                        "profile_photo": peer_photo,
                    },
                    {
                        "user_id": "fixture-nb3",
                        "name": "Alex Teste",
                        "age": 22,
                        "city": {"name": "Curitiba"},
                        "online_status": 1,
                        "distance_long": "~15 km de distância",
                        "spoken_languages": [
                            {"name": "Português"},
                            {"name": "Espanhol"},
                        ],
                        "is_verified": True,
                        "interests": [{"name": "Trilhas"}],
                        "profile_photo": peer_photo,
                    },
                ]
            listing = {
                "section": [
                    {
                        "section_id": "fixture-section",
                        "users": users,
                        "last_block": following,
                    }
                ]
            }
            if not following:
                listing["page_token"] = "fixture-page-2"
            return httpx.Response(200, json=envelope(246, "client_user_list", listing))
        if command == "SERVER_GET_CHAT_MESSAGES":
            params = payload["body"][0]["server_get_chat_messages"]
            peer = params["chat_instance_id"]
            assert peer in {"fixture-connection", "fixture-next"}
            assert params["direction"] == 1 and params["inclusive"] is False
            older = params.get("message_id", 0) > 0 or params.get("prev_page_token")
            if older:
                messages = [
                    {
                        "uid": "100",
                        "from_person_id": peer,
                        "to_person_id": "fixture-owner-short",
                        "mssg": "Mensagem anterior da conversa",
                        "message_type": 1,
                        "date_created": 1700000000,
                        "read": True,
                    }
                ]
            else:
                messages = [
                    {
                        "uid": "140",
                        "from_person_id": peer,
                        "mssg": "private-deleted-text",
                        "deleted": True,
                        "image_url": "//usc1.ecdn2.badoocdn.com/fixture/deleted.jpg",
                        "message_type": 1,
                        "date_created": 1700000040,
                    },
                    {
                        "uid": "130",
                        "from_person_id": "fixture-system",
                        "mssg": "Vocês deram match",
                        "allow_reply": False,
                        "message_type": 22,
                        "date_created": 1700000030,
                    },
                    {
                        "uid": "120",
                        "from_person_id": "fixture-owner-short",
                        "to_person_id": peer,
                        "mssg": "Resposta enviada anteriormente",
                        "message_type": 1,
                        "date_created": 1700000020,
                        "read": True,
                    },
                    {
                        "uid": "110",
                        "from_person_id": peer,
                        "to_person_id": "fixture-owner-short",
                        "mssg": "Mensagem recebida pelo backend",
                        "image_url": "//usc1.ecdn2.badoocdn.com/fixture/chat-image.jpg",
                        "message_type": 1,
                        "date_created": 1700000010,
                        "read": True,
                    },
                ]
            result = {
                "chat_instance": {"uid": peer, "counter": 5},
                "messages": messages,
                "has_more": not bool(older),
            }
            if not older:
                result["prev_page_token"] = "fixture-chat-page-2"
            return httpx.Response(
                200, json=envelope(280, "client_chat_messages", result)
            )
        if command == "SERVER_GET_ENCOUNTERS":
            return httpx.Response(
                200,
                json=envelope(
                    84,
                    "client_encounters",
                    {
                        "results": [
                            {
                                "user": {
                                    "user_id": "fixture-encounter",
                                    "name": "Encontro de teste",
                                    "age": 30,
                                }
                            }
                        ],
                        "quota": {"yes_votes_quota": 12},
                    },
                ),
            )
        if command == "SERVER_SEARCH_LOCATIONS":
            query = payload["body"][0]["server_search_locations"]["query"].lower()
            locations = [
                {
                    "type": 3,
                    "city": {"id": cid, "name": name},
                    "region": {"name": region},
                    "country": {"name": country},
                }
                for cid, (name, region, country) in FIXTURE_CITIES.items()
                if query in name.lower()
            ]
            return httpx.Response(
                200, json=envelope(30, "client_locations", {"locations": locations})
            )
        if command == "SERVER_SAVE_LOCATION":
            self.location_id = int(payload["body"][0]["p_integer"]["value"])
            return httpx.Response(
                200, json=envelope(387, "client_acknowledge_command", {})
            )
        if command == "SERVER_GET_SEARCH_SETTINGS":
            return httpx.Response(
                200, json=envelope(504, "client_search_settings", self.search_view())
            )
        if command == "SERVER_SAVE_SEARCH_SETTINGS":
            saved = payload["body"][0]["server_save_search_settings"]
            settings = saved.get("settings") or {}
            # Formato do cliente oficial: só estes campos em settings.
            assert set(settings) <= {
                "age",
                "distance",
                "gender",
                "location_id",
                "tiw_phrase_id",
            }, settings
            if "distance" in settings:
                assert settings["distance"].get("start") == 1, settings
            self.search_current.update(settings)
            active = {}
            for item in (saved.get("extended_settings") or {}).get("filters") or []:
                # Só os filtros ativos e só as opções escolhidas.
                assert all(o.get("selected") for o in item.get("options") or [])
                active[item["id"]] = (
                    [o["id"] for o in item.get("options") or []],
                    [o["id"] for o in item.get("additional_options") or []],
                    item.get("can_relax", True),
                )
            # Com limite, o servidor guarda os primeiros N e descarta o resto sem erro.
            items = list(active.items())
            if self.max_filters:
                items = items[: self.max_filters]
            self.search_active = dict(items)
            return httpx.Response(
                200, json=envelope(504, "client_search_settings", self.search_view())
            )
        raise AssertionError("Unexpected upstream operation: " + command)
