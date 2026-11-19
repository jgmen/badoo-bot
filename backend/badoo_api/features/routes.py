from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from ..errors import ApiError
from ..inbox.photos import LibraryError

from ..security import require_operator
from .models import (
    ChatMessage,
    ConnectionStatus,
    Done,
    Favourite,
    MarkRead,
    SendMessage,
    SendPhoto,
    Vote,
    VoteResult,
    LikesStatus,
    chat_message,
    vote_result,
    ErrorResponse,
    PeoplePage,
    Person,
    people_page,
    person,
    MessagesPage,
    messages_page,
    SearchSettings,
    SearchEdits,
    search_settings,
    apply_search_edits,
    LocationResults,
    SetLocation,
    location_results,
)

router = APIRouter(
    prefix="/api/v1",
    dependencies=[Depends(require_operator)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Credencial do operador inválida.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Pessoa ou conexão ainda não carregada neste processo.",
        },
        409: {"model": ErrorResponse, "description": "O Badoo não aceitou a ação."},
        422: {"model": ErrorResponse, "description": "Parâmetros fora do contrato."},
        429: {"model": ErrorResponse, "description": "Fila local de chamadas cheia."},
        502: {
            "model": ErrorResponse,
            "description": "Falha remota ou formato incompatível.",
        },
        503: {
            "model": ErrorResponse,
            "description": "Configuração ausente ou conta exige intervenção.",
        },
        504: {"model": ErrorResponse, "description": "Timeout da chamada remota."},
    },
)
Limit = Annotated[int, Query(ge=1, le=50)]
Cursor = Annotated[str | None, Query(min_length=1, max_length=4096)]


@router.get(
    "/status",
    response_model=ConnectionStatus,
    tags=["Conexão"],
    summary="Consultar configuração da integração",
)
async def status(request: Request) -> dict:
    """Não acessa o Badoo. As informações exigem autenticação de operador."""
    client = request.app.state.badoo
    return {
        "configured": bool(client.settings.session),
        "paused": client.paused is not None,
        "read_only": False,
    }


@router.get(
    "/me", response_model=Person, tags=["Perfil"], summary="Ler o próprio perfil"
)
async def me(request: Request):
    """Retoma a sessão e busca apenas o próprio perfil. Não abre perfis de terceiros."""
    return person(await request.app.state.badoo.me())


@router.get(
    "/connections",
    response_model=PeoplePage,
    tags=["Conexões"],
    summary="Listar conexões e prévias de conversa",
)
async def connections(request: Request, limit: Limit = 20, cursor: Cursor = None):
    """Lê a folder 56. Não abre chats, busca histórico ou envia recibos de leitura."""
    return people_page(await request.app.state.badoo.users(56, limit, cursor, 0))


@router.get(
    "/messages",
    response_model=MessagesPage,
    tags=["Conversas"],
    summary="Ler histórico de uma conexão carregada",
)
async def messages(
    request: Request,
    person_id: Annotated[str, Query(min_length=1, max_length=512)],
    limit: Limit = 30,
    before: Annotated[int | None, Query(ge=1, le=9223372036854775807)] = None,
    cursor: Cursor = None,
):
    """Consulta SERVER_GET_CHAT_MESSAGES sem OPEN_CHAT nem recibo explícito.

    Pode limpar a novidade/não lida no lado do dono da conta. O efeito de recibo
    remoto não foi determinado pela pesquisa. A conexão deve ter sido retornada
    por /connections neste processo. Nenhuma mensagem é enviada.
    """
    raw = await request.app.state.badoo.messages(person_id, limit, before, cursor)
    return messages_page(raw, person_id)


@router.get(
    "/nearby",
    response_model=PeoplePage,
    tags=["Descoberta"],
    summary="Listar pessoas por perto",
)
async def nearby(
    request: Request,
    limit: Limit = 20,
    offset: Annotated[int, Query(ge=0, le=10000)] = 0,
):
    """Lê a folder 10 com paginação por offset, sem alterar filtros da conta."""
    return people_page(
        await request.app.state.badoo.users(10, limit, None, offset), offset, limit
    )


@router.get(
    "/encounters",
    response_model=PeoplePage,
    tags=["Descoberta"],
    summary="Consultar fila de encontros sem votar",
)
async def encounters(request: Request, limit: Limit = 10, cursor: Cursor = None):
    """Busca perfis da fila. Paginar a visualização não envia votos, curtidas ou crushes."""
    raw = await request.app.state.badoo.encounters(limit, cursor)
    await request.app.state.likes.server_quota(
        (raw.get("quota") or {}).get("yes_votes_quota")
    )
    items = [
        person(result["user"])
        for result in raw.get("results", [])
        if result.get("user", {}).get("user_id")
    ]
    return PeoplePage(
        items=items,
        next_cursor=items[-1].id if items else None,
        has_more=bool(items),
        likes_remaining=(await request.app.state.likes.status())["remaining"],
    )


@router.get(
    "/matches",
    response_model=PeoplePage,
    tags=["Conexões"],
    summary="Listar a barra de novos matches",
)
async def matches(request: Request, limit: Limit = 20, cursor: Cursor = None):
    """Lê a folder 49. Os ids retornados passam a aceitar histórico e envio."""
    return people_page(await request.app.state.badoo.users(49, limit, cursor, 0))


@router.get(
    "/likes",
    response_model=PeoplePage,
    tags=["Descoberta"],
    summary="Listar quem curtiu você",
)
async def likes(
    request: Request,
    limit: Limit = 20,
    offset: Annotated[int, Query(ge=0, le=10000)] = 0,
):
    """Lê a folder 6. Sem premium, o Badoo bloqueia idade e entrega fotos censuradas;
    o primeiro nome vem do título do álbum e o texto do perfil costuma vir completo."""
    return people_page(
        await request.app.state.badoo.users(6, limit, None, offset),
        offset,
        limit,
        blurred=True,
    )


@router.get(
    "/profile",
    response_model=Person,
    tags=["Perfil"],
    summary="Abrir o perfil completo de alguém já listado",
)
async def profile(
    request: Request,
    person_id: Annotated[str, Query(min_length=1, max_length=512)],
):
    """SERVER_GET_USER de terceiro, sem visiting_source. A pesquisa não conseguiu
    confirmar se isso registra visita. Só aceita ids retornados por alguma lista."""
    return person(await request.app.state.badoo.profile(person_id))


@router.post(
    "/messages",
    response_model=ChatMessage,
    tags=["Conversas"],
    summary="Enviar mensagem de texto",
)
async def send_message(request: Request, body: SendMessage):
    """SERVER_SEND_CHAT_MESSAGE. Entrega a mensagem à outra pessoa; não há como desfazer."""
    text = body.text.strip()
    if not text:
        raise ApiError("INVALID_PARAMETERS", "A mensagem está vazia.", 422)
    raw = await request.app.state.badoo.send_message(body.person_id, text)
    return chat_message(raw, body.person_id)


@router.post(
    "/messages/photo",
    response_model=ChatMessage,
    tags=["Conversas"],
    summary="Enviar uma foto autorizada",
)
async def send_photo(request: Request, body: SendPhoto):
    """Sobe uma foto da pasta de fotos autorizadas e manda no chat (tipo 19).

    Só aceita ids do catálogo (``photos.json``), ativados e com o arquivo igual
    ao analisado. Entrega a foto à outra pessoa; não há como desfazer.
    """
    try:
        data, content_type, item = request.app.state.photos.read(body.photo_id)
    except LibraryError as error:
        raise ApiError(error.code, str(error), 409) from None
    badoo = request.app.state.badoo
    badoo.require_known(
        body.person_id,
        badoo.connection_ids,
        "CONNECTION_NOT_LOADED",
        "Carregue suas conexões antes de enviar mensagens a esta pessoa.",
    )
    uploaded = await badoo.upload_chat_photo(data, item["file"], content_type)
    raw = await badoo.send_photo(body.person_id, uploaded)
    return chat_message(raw, body.person_id)


@router.post(
    "/messages/read",
    response_model=Done,
    tags=["Conversas"],
    summary="Enviar recibo de leitura",
)
async def mark_read(request: Request, body: MarkRead):
    """SERVER_CHAT_MESSAGE_READ até o timestamp informado. Visível para a outra pessoa."""
    await request.app.state.badoo.mark_read(body.person_id, body.timestamp)
    return Done()


@router.post(
    "/encounters/vote",
    response_model=VoteResult,
    tags=["Descoberta"],
    summary="Curtir ou passar um perfil da fila",
)
async def vote(request: Request, body: Vote):
    """SERVER_ENCOUNTERS_VOTE. Curtir notifica a pessoa, consome cota e pode gerar match.

    A resposta inclui o contador de likes do dia (veja GET /likes-quota).
    """
    raw = await request.app.state.badoo.vote(body.person_id, body.vote == "like")
    result = vote_result(raw)
    likes = request.app.state.likes
    await likes.apply_vote(body.vote == "like", result.result, raw)
    result.likes = LikesStatus(**await likes.status())
    return result


@router.get(
    "/likes-quota",
    response_model=LikesStatus,
    tags=["Descoberta"],
    summary="Likes do dia: usados e restantes",
)
async def likes_quota(request: Request):
    """Não acessa o Badoo. O Badoo deixou de informar a cota nos encontros, então
    o contador soma os likes aceitos por esta API e aprende o limite quando o
    Badoo avisa que a cota acabou (até lá, estima 50). `source` diz a origem.
    """
    return await request.app.state.likes.status()


@router.post(
    "/favourites",
    response_model=Done,
    tags=["Conexões"],
    summary="Favoritar ou desfavoritar",
)
async def favourite(request: Request, body: Favourite):
    """Folder 4 via SERVER_ADD_PERSON_TO_FOLDER / SERVER_REMOVE_PERSON_FROM_FOLDER."""
    await request.app.state.badoo.favourite(body.person_id, body.favourite)
    return Done()


@router.get(
    "/search-settings",
    response_model=SearchSettings,
    tags=["Descoberta"],
    summary="Ler os filtros de busca da conta",
)
async def read_search_settings(request: Request):
    """SERVER_GET_SEARCH_SETTINGS (context 1). Filtros do feed de Encontros.

    Leitura. O formulário (distância em km, intenção, filtros avançados com tipo
    e opções, e o limite de filtros ativos) vem do próprio servidor.
    """
    return search_settings(await request.app.state.badoo.get_search_settings())


@router.post(
    "/search-settings",
    response_model=SearchSettings,
    tags=["Descoberta"],
    summary="Salvar os filtros de busca da conta",
)
async def update_search_settings(request: Request, body: SearchEdits):
    """SERVER_SAVE_SEARCH_SETTINGS no formato do cliente oficial (reversível).

    Gênero, idade, distância (km) e localização são da conta e valem para
    Encontros e Por perto. ``filters`` é a lista completa de filtros avançados
    (até ``max_filters``, 3 na conta grátis): substitui a atual; ausente, mantém
    os ativos. A validação acontece antes de gravar."""
    client = request.app.state.badoo
    current = await client.get_search_settings()
    settings, filters = apply_search_edits(current, body)
    return search_settings(await client.save_search_settings(settings, filters))


@router.get(
    "/locations",
    response_model=LocationResults,
    tags=["Descoberta"],
    summary="Buscar cidades por nome",
)
async def locations(
    request: Request,
    q: Annotated[str, Query(min_length=1, max_length=120)],
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
):
    """SERVER_SEARCH_LOCATIONS (leitura). Resolve um nome de cidade em `city_id`
    para usar em `POST /api/v1/location`."""
    return location_results(await request.app.state.badoo.search_locations(q, limit))


@router.post(
    "/location",
    response_model=SearchSettings,
    tags=["Descoberta"],
    summary="Definir a localização de busca (muda a localização real da conta)",
)
async def set_location(request: Request, body: SetLocation):
    """SERVER_SAVE_LOCATION. **Muda a localização real da conta**: as outras
    pessoas passam a ver o usuário nessa cidade, e os feeds (Encontros e, em parte,
    Por perto) se reorientam. É equivalente a falsear a localização — pode violar
    os termos da Badoo e acionar verificações. Devolve as SearchSettings relidas."""
    return search_settings(await request.app.state.badoo.save_location(body.city_id))
