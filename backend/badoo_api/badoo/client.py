import asyncio
import os
import json
import time
from urllib.parse import urlsplit

import httpx

from ..config import Settings
from ..errors import ApiError
from .protocol import find_payload, response_bodies, serialize
from .compatibility import SUPPORTED_FEATURES, SUPPORTED_MINOR_FEATURES
from .search import active_filters, base_settings, normalized

PROFILE_PROJECTION = [200, 210, 93, 290, 340, 331, 420, 492, 494, 540]
# Folder 10 preenche de fato: nome, idade, cidade, distância (texto), interesses,
# status online, "sobre", idiomas e verificação quando pedidos nestes ids (probe
# 2026-11-13). A projeção anterior vinha quase vazia por pedir ids que a folder
# 10 não popula.
NEARBY_PROJECTION = [
    200,
    210,
    230,
    93,
    540,
    420,
    330,
    331,
    492,
    480,
    290,
    310,
    340,
    610,
    494,
]
CONNECTION_PROJECTION = PROFILE_PROJECTION + [280, 580, 610, 640, 650, 700, 830]
MATCHES_PROJECTION = [200, 210, 230, 280, 340, 580, 583, 810, 830]
# Folder 6 sem premium: nome e idade vêm bloqueados; o texto do perfil vaza (docs).
LIKED_YOU_PROJECTION = [
    200,
    210,
    230,
    290,
    330,
    340,
    370,
    420,
    490,
    492,
    494,
    560,
    610,
    730,
]
ENCOUNTERS_PROJECTION = PROFILE_PROJECTION + [230, 370, 490, 550, 560, 580, 610, 660]
# Watcher: só o necessário para decidir se a conversa mudou (enums.md).
# 200 name, 250 is_deleted, 280 is_unread, 640 unread_messages_count,
# 700 display_message, 830 sort_timestamp.
WATCH_PROJECTION = [200, 250, 280, 640, 700, 830]
FULL_PROFILE_PROJECTION = PROFILE_PROJECTION + [
    91,
    230,
    280,
    310,
    370,
    480,
    490,
    560,
    580,
    610,
    650,
    660,
]


CHAT_UPLOAD = 5  # ExternalEndpointType do upload de mídia do chat (bundle web)


def upload_host(url: str) -> bool:
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    host = parts.hostname or ""
    return (
        parts.scheme == "https"
        and not parts.username
        and port in (None, 443)
        and any(
            host == suffix or host.endswith("." + suffix)
            for suffix in ("badoo.com", "badoocdn.com")
        )
    )


class BadooClient:
    """Uma sessão, um processo; todas as chamadas passam pelo mesmo controle."""

    def __init__(
        self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None
    ):
        self.settings = settings
        self.host = settings.host
        self.http = httpx.AsyncClient(
            base_url=f"https://{settings.host}",
            headers={"User-Agent": settings.user_agent, "X-Use-Session-Cookie": "1"},
            timeout=httpx.Timeout(settings.timeout),
            follow_redirects=False,
            trust_env=False,
            transport=transport,
        )
        self.lock = asyncio.Lock()
        self.identity_lock = asyncio.Lock()
        self.last_finished = 0.0
        self.message_id = 0
        self.user_id: str | None = None
        self.paused: ApiError | None = None
        self.waiting = 0
        self.session = settings.session
        self.connection_ids: dict[str, None] = {}
        self.known_ids: dict[str, None] = {}
        self.encounter_ids: dict[str, str] = {}
        # external_endpoints do startup ({tipo: url}); 5 = upload de mídia do chat.
        self.endpoints: dict[int, str] = {}
        # Índice local de perfis (features/profile_index.py); None = desligado.
        self.index = None

    async def close(self):
        await self.http.aclose()

    async def call(self, command: str, payload: dict) -> list[dict]:
        if not self.settings.session:
            raise ApiError(
                "BADOO_NOT_CONFIGURED",
                "Configure a sessão Badoo no servidor para conectar sua conta.",
                503,
            )
        if self.waiting >= 8:
            raise ApiError(
                "UPSTREAM_BUSY",
                "Há muitas chamadas em andamento. Aguarde e tente novamente.",
                429,
            )
        self.waiting += 1
        try:
            async with self.lock:
                if self.paused:
                    raise self.paused
                await asyncio.sleep(
                    max(
                        0,
                        self.settings.min_interval
                        - (time.monotonic() - self.last_finished),
                    )
                )
                self.message_id += 1
                body, signature, message_type = serialize(
                    command, payload, self.message_id
                )
                try:
                    async with self.http.stream(
                        "POST",
                        f"/mwebapi.phtml?{command}",
                        content=body,
                        headers={
                            "Content-Type": "application/json",
                            "X-Pingback": signature,
                            "X-Message-type": str(message_type),
                            "Origin": f"https://{self.host}",
                            "Cookie": f"session={self.session}",
                        },
                    ) as response:
                        if response.status_code == 429:
                            raise ApiError(
                                "BADOO_RATE_LIMITED",
                                "O Badoo limitou as chamadas. As consultas foram pausadas.",
                                503,
                            )
                        response.raise_for_status()
                        for cookie in response.cookies.jar:
                            if cookie.name == "session" and cookie.value:
                                self.session = cookie.value
                        content = bytearray()
                        async for chunk in response.aiter_bytes():
                            content.extend(chunk)
                            if len(content) > 4_000_000:
                                raise ApiError(
                                    "UPSTREAM_PROTOCOL_ERROR",
                                    "Resposta Badoo excedeu o limite permitido.",
                                )
                    bodies = response_bodies(json.loads(content))
                    self.update_host(bodies)
                    self.update_endpoints(bodies)
                except httpx.TimeoutException:
                    raise ApiError(
                        "UPSTREAM_TIMEOUT",
                        "O Badoo demorou para responder. Tente novamente mais tarde.",
                        504,
                    ) from None
                except httpx.HTTPError:
                    raise ApiError(
                        "UPSTREAM_UNAVAILABLE", "Não foi possível acessar o Badoo."
                    ) from None
                except (ValueError, UnicodeError):
                    raise ApiError(
                        "UPSTREAM_PROTOCOL_ERROR",
                        "O Badoo retornou uma resposta inválida.",
                    ) from None
                except ApiError as error:
                    if error.code in {
                        "BADOO_SESSION_EXPIRED",
                        "BADOO_ACTION_REQUIRED",
                        "BADOO_SIGNATURE_REJECTED",
                        "BADOO_RATE_LIMITED",
                    }:
                        self.paused = error
                    raise
                finally:
                    self.last_finished = time.monotonic()
                return bodies
        finally:
            self.waiting -= 1

    def update_host(self, bodies: list[dict]):
        """Aplica o roteamento regional declarado, somente para hosts Badoo."""
        for body in bodies:
            for payload in (
                body.get("client_startup"),
                body.get("client_common_settings"),
                body,
            ):
                if not isinstance(payload, dict):
                    continue
                change = payload.get("change_host") or payload.get("client_change_host")
                if not isinstance(change, dict) or not change.get("secure_hosts"):
                    continue
                candidates = []
                for candidate in change["secure_hosts"]:
                    try:
                        Settings(host=candidate)
                    except (ValueError, TypeError):
                        continue
                    candidates.append(candidate)
                if not candidates:
                    raise ApiError(
                        "UPSTREAM_PROTOCOL_ERROR",
                        "O Badoo indicou um host regional fora dos destinos permitidos.",
                    )
                host = self.host if self.host in candidates else candidates[0]
                self.host = host
                self.http.base_url = f"https://{host}"

    def update_endpoints(self, bodies: list[dict]):
        """Guarda os external_endpoints declarados (só HTTPS em hosts Badoo)."""
        for body in bodies:
            for payload in (
                body.get("client_common_settings"),
                body.get("client_startup"),
                body.get("client_external_endpoints"),
                body,
            ):
                if not isinstance(payload, dict):
                    continue
                for entry in (
                    payload.get("external_endpoints") or payload.get("endpoints") or []
                ):
                    if not isinstance(entry, dict) or not isinstance(
                        entry.get("url"), str
                    ):
                        continue
                    url = entry["url"].replace("http://", "https://", 1)
                    if upload_host(url):
                        self.endpoints[int(entry.get("type") or 0)] = url

    async def own_id(self) -> str:
        async with self.identity_lock:
            if self.user_id:
                return self.user_id
            bodies = await self.call(
                "SERVER_APP_STARTUP",
                {
                    "app_version": self.settings.app_version,
                    "app_build": "Webapp",
                    "app_name": "BMA/Webapp",
                    "app_domain": "com.badoo"
                    + (
                        "." + self.host.split(".")[0]
                        if self.host != "badoo.com"
                        else ""
                    ),
                    "user_agent": self.settings.user_agent,
                    "screen_height": 0,
                    "screen_width": 0,
                    "language": 0,
                    "locale": "en-us",
                    "system_locale": "en-US",
                    "app_platform_type": 4,
                    "app_product_type": 100,
                    "build_configuration": 2,
                    "supported_features": list(SUPPORTED_FEATURES),
                    "supported_minor_features": list(SUPPORTED_MINOR_FEATURES),
                    "user_field_filter_client_login_success": {
                        "projection": PROFILE_PROJECTION
                    },
                },
            )
            for body in bodies:
                user = body.get("user") or (body.get("client_login_success") or {}).get(
                    "user_info"
                )
                if isinstance(user, dict) and user.get("user_id"):
                    self.user_id = str(user["user_id"])
                    await self.reapply_filters()
                    return self.user_id
            raise ApiError(
                "UPSTREAM_PROTOCOL_ERROR",
                "O Badoo não identificou a conta autenticada.",
            )

    async def me(self) -> dict:
        return find_payload(
            await self.call(
                "SERVER_GET_USER",
                {
                    "user_id": await self.own_id(),
                    "client_source": 2,
                    "user_field_filter": {
                        "projection": PROFILE_PROJECTION + [310, 370],
                        "profile_photo_request": {"return_large_url": True},
                        "request_albums": [
                            {
                                "album_type": album,
                                "count": 100,
                                "photo_request": {
                                    "return_large_url": True,
                                    "return_preview_url": True,
                                },
                            }
                            for album in (2, 7)
                        ],
                    },
                },
            ),
            "user",
        )

    def remember(
        self, users: list[dict], *, chat: bool = False, encounter: bool = False
    ):
        """Registra ids devolvidos por listas; ações só aceitam ids já vistos."""
        for user in users:
            user_id = user.get("user_id") if isinstance(user, dict) else None
            if not user_id:
                continue
            user_id = str(user_id)
            self.known_ids[user_id] = None
            if chat:
                self.connection_ids[user_id] = None
            if encounter:
                photo = user.get("profile_photo") or {}
                first = next(
                    (
                        p.get("id")
                        for album in user.get("albums") or []
                        if album.get("album_type", 2) == 2
                        for p in album.get("photos") or []
                        if p.get("id")
                    ),
                    photo.get("id"),
                )
                self.encounter_ids[user_id] = str(first or "")
        for registry in (self.known_ids, self.connection_ids, self.encounter_ids):
            while len(registry) > 2000:
                registry.pop(next(iter(registry)))

    def require_known(self, person_id: str, registry: dict, code: str, message: str):
        if person_id not in registry:
            raise ApiError(code, message, 404)

    async def users(
        self, folder: int, limit: int, cursor: str | None, offset: int
    ) -> dict:
        await self.own_id()
        payload = {
            "folder_id": folder,
            "source": 127,
            "preferred_count": limit,
            "direction": 1,
            "user_field_filter": {
                "projection": CONNECTION_PROJECTION,
                "profile_photo_request": {"return_large_url": True},
            },
        }
        if folder == 10:
            payload.pop("direction")
            payload["source"] = 117
            payload["user_field_filter"]["projection"] = NEARBY_PROJECTION
            payload["offset"] = offset
            payload["promo_block_request_params"] = [{"position": 1, "count": 3}]
        elif folder == 6:
            payload.pop("direction")
            payload["source"] = 3
            payload["offset"] = offset
            payload["user_field_filter"] = {
                "projection": LIKED_YOU_PROJECTION,
                "system_badges": [6],
                "request_albums": [{"album_type": 2}],
                "request_interests": {"limit": 100},
                "profile_photo_request": {"return_large_url": True},
            }
        else:
            if folder == 49:
                payload["user_field_filter"]["projection"] = MATCHES_PROJECTION
            if cursor:
                payload["page_token"] = cursor
        result = find_payload(
            await self.call("SERVER_GET_USER_LIST", payload), "client_user_list"
        )
        users = [
            user
            for section in result.get("section") or []
            for user in section.get("users") or []
        ]
        self.remember(users, chat=folder in (49, 56))
        if self.index is not None and folder in (10, 6):
            self.index.ingest(users, "nearby" if folder == 10 else "liked_you")
        return result

    async def connection_updates(
        self, sync_token: str | None = None, limit: int = 36
    ) -> dict:
        """Folder 56: carga inicial (direction 1) ou novidades desde o sync_token.

        Com token, o servidor devolve só as conversas que mudaram, um sync_token
        novo e delay_sec (10 observado). Veja SERVER_GET_USER_LIST.md.
        """
        await self.own_id()
        payload = {
            "folder_id": 56,
            "source": 127,
            "preferred_count": limit,
            "direction": 2 if sync_token else 1,
            "user_field_filter": {"projection": WATCH_PROJECTION},
        }
        if sync_token:
            payload["sync_token"] = sync_token
            payload["include_transient"] = False
        result = find_payload(
            await self.call("SERVER_GET_USER_LIST", payload), "client_user_list"
        )
        self.remember(
            [
                user
                for section in result.get("section") or []
                for user in section.get("users") or []
            ],
            chat=True,
        )
        return result

    async def profile(self, person_id: str) -> dict:
        """Perfil completo de alguém já listado. Sem visiting_source (sessão 3)."""
        self.require_known(
            person_id,
            self.known_ids,
            "PERSON_NOT_LOADED",
            "Carregue uma lista que contenha esta pessoa antes de abrir o perfil.",
        )
        await self.own_id()
        return find_payload(
            await self.call(
                "SERVER_GET_USER",
                {
                    "user_id": person_id,
                    "client_source": 2,
                    "user_field_filter": {
                        "projection": FULL_PROFILE_PROJECTION,
                        "profile_photo_request": {"return_large_url": True},
                        "request_albums": [
                            {
                                "album_type": album,
                                "count": 50,
                                "photo_request": {
                                    "return_large_url": True,
                                    "return_preview_url": True,
                                },
                            }
                            for album in (2, 7)
                        ],
                        "request_interests": {"limit": 100},
                    },
                },
            ),
            "user",
        )

    async def messages(
        self,
        person_id: str,
        limit: int,
        before: int | None = None,
        cursor: str | None = None,
    ) -> dict:
        self.require_known(
            person_id,
            self.connection_ids,
            "CONNECTION_NOT_LOADED",
            "Carregue suas conexões antes de consultar esta conversa.",
        )
        # direction 1 anda para trás a partir da âncora: message_id 0 devolve
        # as mais recentes; um uid devolve as anteriores a ele. direction 2
        # anda para frente (com 0, as PRIMEIRAS da conversa). Testado em
        # conversa com 30+ mensagens (SERVER_GET_CHAT_MESSAGES.md).
        payload = {
            "chat_instance_id": person_id,
            "count": limit,
            "direction": 1,
            "inclusive": False,
            "message_id": before or 0,
        }
        if cursor:
            payload["prev_page_token"] = cursor
        result = find_payload(
            await self.call("SERVER_GET_CHAT_MESSAGES", payload), "client_chat_messages"
        )
        if "has_more" not in result:
            # O servidor não manda has_more: página cheia indica que há mais.
            result["has_more"] = len(result.get("messages") or []) >= limit
        return result

    async def send_message(self, person_id: str, text: str) -> dict:
        self.require_known(
            person_id,
            self.connection_ids,
            "CONNECTION_NOT_LOADED",
            "Carregue suas conexões antes de enviar mensagens a esta pessoa.",
        )
        own = await self.own_id()
        local_uid = str(int(time.time() * 1000))
        received = find_payload(
            await self.call(
                "SERVER_SEND_CHAT_MESSAGE",
                {
                    "uid": local_uid,
                    "from_person_id": own,
                    "to_person_id": person_id,
                    "mssg": text,
                    "message_type": 1,
                    "read": False,
                },
            ),
            "chat_message_received",
        )
        if received.get("success") is False or not isinstance(
            received.get("chat_message"), dict
        ):
            raise ApiError(
                "MESSAGE_NOT_SENT",
                received.get("error_message") or "O Badoo não aceitou a mensagem.",
                409,
            )
        return received["chat_message"]

    async def upload_chat_photo(
        self, data: bytes, filename: str, content_type: str
    ) -> str:
        """Sobe a imagem como o chat web: POST multipart no endpoint tipo 5.

        Devolve o ``photo_id`` usado em ``multimedia.photo.id``. A foto só fica
        visível para alguém quando a mensagem é enviada.
        """
        if not self.settings.session:
            raise ApiError(
                "BADOO_NOT_CONFIGURED",
                "Configure a sessão Badoo no servidor para conectar sua conta.",
                503,
            )
        if CHAT_UPLOAD not in self.endpoints:
            # O startup traz os endpoints; com a sessão já identificada, refaz.
            self.user_id = None
            await self.own_id()
        url = self.endpoints.get(CHAT_UPLOAD)
        if not url:
            raise ApiError(
                "UPLOAD_UNAVAILABLE",
                "O Badoo não informou o endereço de envio de fotos do chat.",
                502,
            )
        async with self.lock:
            if self.paused:
                raise self.paused
            await asyncio.sleep(
                max(
                    0,
                    self.settings.min_interval
                    - (time.monotonic() - self.last_finished),
                )
            )
            try:
                response = await self.http.post(
                    url,
                    files={"file": (filename, data, content_type)},
                    headers={
                        "Origin": f"https://{self.host}",
                        "Cookie": f"session={self.session}",
                        "Accept": "application/json",
                    },
                    timeout=httpx.Timeout(60.0),
                )
                if response.status_code == 429:
                    raise ApiError(
                        "BADOO_RATE_LIMITED",
                        "O Badoo limitou as chamadas. As consultas foram pausadas.",
                        503,
                    )
                if response.status_code in (401, 403):
                    raise ApiError(
                        "UPLOAD_REJECTED", "O Badoo recusou o envio da foto.", 409
                    )
                response.raise_for_status()
                result = response.json()
            except httpx.TimeoutException:
                raise ApiError(
                    "UPSTREAM_TIMEOUT", "O envio da foto demorou demais.", 504
                ) from None
            except httpx.HTTPError:
                raise ApiError(
                    "UPSTREAM_UNAVAILABLE", "Não foi possível enviar a foto ao Badoo."
                ) from None
            except ValueError:
                raise ApiError(
                    "UPSTREAM_PROTOCOL_ERROR",
                    "O Badoo retornou uma resposta inválida ao envio da foto.",
                ) from None
            finally:
                self.last_finished = time.monotonic()
        photo_id = result.get("photo_id") if isinstance(result, dict) else None
        if not isinstance(photo_id, (str, int)) or isinstance(photo_id, bool):
            raise ApiError(
                "UPLOAD_REJECTED",
                "O Badoo não devolveu o id da foto enviada.",
                409,
            )
        return str(photo_id)

    async def send_photo(self, person_id: str, photo_id: str) -> dict:
        """Mensagem multimídia (tipo 19) com uma foto já enviada ao Badoo."""
        self.require_known(
            person_id,
            self.connection_ids,
            "CONNECTION_NOT_LOADED",
            "Carregue suas conexões antes de enviar mensagens a esta pessoa.",
        )
        own = await self.own_id()
        received = find_payload(
            await self.call(
                "SERVER_SEND_CHAT_MESSAGE",
                {
                    "uid": str(int(time.time() * 1000)),
                    "from_person_id": own,
                    "to_person_id": person_id,
                    "mssg": "",
                    "message_type": 19,
                    "read": False,
                    "multimedia": {
                        "format": 1,
                        "photo": {"id": photo_id},
                        # 4 = permanente; é o que o chat web sempre manda.
                        "visibility": {"visibility_type": 4},
                    },
                },
            ),
            "chat_message_received",
        )
        if received.get("success") is False or not isinstance(
            received.get("chat_message"), dict
        ):
            raise ApiError(
                "MESSAGE_NOT_SENT",
                received.get("error_message") or "O Badoo não aceitou a foto.",
                409,
            )
        return received["chat_message"]

    async def mark_read(self, person_id: str, timestamp: int):
        self.require_known(
            person_id,
            self.connection_ids,
            "CONNECTION_NOT_LOADED",
            "Carregue suas conexões antes de marcar esta conversa.",
        )
        await self.call(
            "SERVER_CHAT_MESSAGE_READ",
            {"user_id": person_id, "read_timestamp": timestamp},
        )

    async def vote(self, person_id: str, like: bool) -> dict:
        self.require_known(
            person_id,
            self.encounter_ids,
            "ENCOUNTER_NOT_LOADED",
            "Carregue a fila de encontros antes de votar neste perfil.",
        )
        result = find_payload(
            await self.call(
                "SERVER_ENCOUNTERS_VOTE",
                {
                    "person_id": person_id,
                    "vote": 2 if like else 3,
                    "vote_source": 1,
                    "is_for_cached_encounters": False,
                    "client_side_match": False,
                    "first_photo_id": self.encounter_ids[person_id],
                    "hidden_photo_ids": [],
                    "is_engaged_vote": False,
                },
            ),
            "client_vote_response",
        )
        self.encounter_ids.pop(person_id, None)
        if result.get("vote_response_type") == 3:
            # Match: a conversa passa a ser permitida neste processo.
            self.connection_ids[person_id] = None
        return result

    async def favourite(self, person_id: str, enabled: bool):
        self.require_known(
            person_id,
            self.known_ids,
            "PERSON_NOT_LOADED",
            "Carregue uma lista que contenha esta pessoa antes de favoritar.",
        )
        await self.own_id()
        await self.call(
            (
                "SERVER_ADD_PERSON_TO_FOLDER"
                if enabled
                else "SERVER_REMOVE_PERSON_FROM_FOLDER"
            ),
            {"folder_id": 4, "person_id": person_id, "context": 127},
        )

    async def get_search_settings(self) -> dict:
        await self.own_id()
        return find_payload(
            await self.call("SERVER_GET_SEARCH_SETTINGS", {"context_type": 1}),
            "client_search_settings",
        )

    async def save_search_settings(self, settings: dict, filters: list[dict]) -> dict:
        """Salva as SearchSettings no formato do cliente oficial.

        ``filters`` é a lista completa de filtros estendidos ativos: substitui a
        anterior no servidor. Afeta a conta (reversível). Em caso de sucesso,
        guarda a lista para reaplicar depois de um novo startup.
        """
        await self.own_id()
        result = await self._save_search_settings(settings, filters)
        self.store_filters(filters)
        return result

    async def _save_search_settings(self, settings: dict, filters: list[dict]) -> dict:
        return find_payload(
            await self.call(
                "SERVER_SAVE_SEARCH_SETTINGS",
                {
                    "context_type": 1,
                    "settings": settings,
                    "extended_settings": {"filters": filters},
                },
            ),
            "client_search_settings",
        )

    def stored_filters(self) -> list[dict] | None:
        path = self.settings.filters_path
        if not path or not os.path.isfile(path):
            return None
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            return None
        filters = data.get("filters") if isinstance(data, dict) else None
        return filters if isinstance(filters, list) else None

    def store_filters(self, filters: list[dict]):
        path = self.settings.filters_path
        if not path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        temporary = f"{path}.tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump({"filters": filters}, handle, ensure_ascii=False)
        os.replace(temporary, path)

    async def reapply_filters(self):
        """Depois do startup, restaura os filtros estendidos escolhidos.

        Observado em 2026-11-17: um novo SERVER_APP_STARTUP pode zerar os filtros
        estendidos da sessão. Chamado com identity_lock já adquirido, por isso
        usa ``call`` direto. Falhas comuns não impedem a identificação.
        """
        wanted = self.stored_filters()
        if not wanted:
            return
        try:
            raw = find_payload(
                await self.call("SERVER_GET_SEARCH_SETTINGS", {"context_type": 1}),
                "client_search_settings",
            )
            if normalized(active_filters(raw)) != normalized(wanted):
                await self._save_search_settings(base_settings(raw), wanted)
        except ApiError as error:
            if self.paused is error:
                raise

    async def search_locations(self, query: str, limit: int) -> list[dict]:
        await self.own_id()
        result = find_payload(
            await self.call(
                "SERVER_SEARCH_LOCATIONS",
                {"query": query, "limit": limit},
            ),
            "client_locations",
        )
        return result.get("locations") or []

    async def save_location(self, city_id: int) -> dict:
        """Define a localização de busca pela cidade (SERVER_SAVE_LOCATION).

        Muda a localização real da conta: outras pessoas passam a ver o usuário
        nessa cidade. Confirmado ao vivo em 2026-11-13 que persiste e reorienta
        os feeds. Devolve as SearchSettings relidas, com o novo `location_name`.
        """
        await self.own_id()
        await self.call("SERVER_SAVE_LOCATION", {"value": city_id})
        return await self.get_search_settings()

    async def encounters(self, limit: int, cursor: str | None) -> dict:
        await self.own_id()
        result = find_payload(
            await self.call(
                "SERVER_GET_ENCOUNTERS",
                {
                    "number": limit,
                    "last_person_id": cursor or "",
                    "context": 1,
                    "user_field_filter": {
                        "projection": ENCOUNTERS_PROJECTION,
                        "profile_photo_request": {"return_large_url": True},
                        "request_albums": [
                            {
                                "album_type": 2,
                                "count": 10,
                                "photo_request": {"return_large_url": True},
                            }
                        ],
                    },
                },
            ),
            "client_encounters",
        )
        users = [
            r.get("user") for r in result.get("results") or [] if isinstance(r, dict)
        ]
        self.remember([u for u in users if isinstance(u, dict)], encounter=True)
        if self.index is not None:
            self.index.ingest([u for u in users if isinstance(u, dict)], "encounters")
        return result
