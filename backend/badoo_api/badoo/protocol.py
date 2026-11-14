import hashlib
import json

from ..errors import ApiError

PINGBACK_CONSTANT = "whitetelevisionbulbelectionroofhorseflying"
COMMANDS = {
    "SERVER_APP_STARTUP": (2, "server_app_startup"),
    "SERVER_GET_USER": (403, "server_get_user"),
    "SERVER_GET_USER_LIST": (245, "server_get_user_list"),
    "SERVER_GET_ENCOUNTERS": (81, "server_get_encounters"),
    "SERVER_GET_CHAT_MESSAGES": (279, "server_get_chat_messages"),
    # Escrita: contratos observados nas sessões 3 e 4 (docs/api/commands/).
    "SERVER_SEND_CHAT_MESSAGE": (104, "chat_message"),
    "SERVER_CHAT_MESSAGE_READ": (555, "chat_message_read"),
    "SERVER_ENCOUNTERS_VOTE": (80, "server_encounters_vote"),
    "SERVER_ADD_PERSON_TO_FOLDER": (63, "server_folder_action"),
    "SERVER_REMOVE_PERSON_FROM_FOLDER": (62, "server_folder_action"),
    "SERVER_GET_SEARCH_SETTINGS": (502, "server_get_search_settings"),
    "SERVER_SAVE_SEARCH_SETTINGS": (503, "server_save_search_settings"),
    "SERVER_SEARCH_LOCATIONS": (29, "server_search_locations"),
    "SERVER_SAVE_LOCATION": (32, "p_integer"),
}


def serialize(command: str, payload: dict, message_id: int) -> tuple[bytes, str, int]:
    message_type, key = COMMANDS[command]
    envelope = {
        "version": 1,
        "message_type": message_type,
        "message_id": message_id,
        "body": [{"message_type": message_type, key: payload}],
        "is_background": False,
    }
    text = json.dumps(envelope, separators=(",", ":"), ensure_ascii=False)
    signature = hashlib.md5((text + PINGBACK_CONSTANT).encode("utf-8")).hexdigest()
    return text.encode("utf-8"), signature, message_type


def response_bodies(response: dict) -> list[dict]:
    if not isinstance(response, dict) or not isinstance(response.get("body"), list):
        raise ApiError(
            "UPSTREAM_PROTOCOL_ERROR", "O Badoo retornou um formato inesperado."
        )
    bodies = response["body"]
    if not all(isinstance(body, dict) for body in bodies):
        raise ApiError(
            "UPSTREAM_PROTOCOL_ERROR", "O Badoo retornou um formato inesperado."
        )
    for body in [response, *bodies]:
        error = body.get("server_error_message") or {}
        if not isinstance(error, dict):
            raise ApiError(
                "UPSTREAM_PROTOCOL_ERROR", "O Badoo retornou um erro inesperado."
            )
        kind = str(error.get("type", error.get("error_code", "")))
        if body.get("message_type") == 124:
            raise ApiError(
                "BADOO_SESSION_EXPIRED",
                "A sessão Badoo expirou. Atualize-a no servidor.",
                503,
            )
        if kind in {"15", "51", "25", "72"}:
            raise ApiError(
                "BADOO_ACTION_REQUIRED",
                "A conta precisa de atenção no Badoo. As chamadas foram pausadas.",
                503,
            )
        if kind == "9012":
            raise ApiError(
                "BADOO_SIGNATURE_REJECTED",
                "O Badoo recusou a assinatura. Revise a versão do protocolo.",
                503,
            )
        if error or body.get("message_type") == 1:
            raise ApiError("BADOO_REQUEST_REJECTED", "O Badoo recusou esta operação.")
    return bodies


def find_payload(bodies: list[dict], key: str) -> dict:
    for body in bodies:
        value = body.get(key)
        if isinstance(value, dict):
            return value
    raise ApiError(
        "UPSTREAM_PROTOCOL_ERROR", "A resposta Badoo não contém os dados esperados."
    )
