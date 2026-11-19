# SERVER_GET_CHAT_MESSAGES

**Status:** **observado** (sessão 3, 2026-11-13, fora do navegador via `requests`; 17 chamadas em 11 conversas).

## Resultado real (sessão 3)

- **Funciona sem `SERVER_OPEN_CHAT` antes.** Request igual ao exemplo abaixo (`chat_instance_id` = `user_id` da outra pessoa, `count`, `direction:2`, `inclusive:false`, `message_id:0`). Resposta: envelope 280 `CLIENT_CHAT_MESSAGES` com `client_chat_messages {chat_instance, messages[]}`.
- `chat_instance`: `{uid (= user_id da outra pessoa), counter (nº de mensagens), their_icon_id, my_icon_id, is_new}`.
- `messages[]` vem da **mais nova para a mais antiga**. **Testado em 19/11/2026 (conversa com 33 mensagens):** `direction:1` anda para trás a partir de `message_id` (0 = as `count` mais recentes; um uid = as anteriores a ele); `direction:2` anda para frente (0 = as `count` **primeiras** da conversa; um uid = as posteriores). Antes o backend usava `direction:2` + `message_id:0` e, em conversa longa, lia só o começo. Conversa sem mensagens devolve `messages` ausente e `counter:0`.
- Campos reais de cada `ChatMessage`: `uid` (id numérico da mensagem, string), `date_created`/`date_modified` (epoch s), `from_person_id`/`to_person_id`, `mssg`, `display_message`, `message_type`, `read` (se o destinatário leu), `total_unread`, `unread_from_user`, `allow_reply`, `allow_like`, `allow_report`, `allow_edit_until_timestamp`, `is_edited`, `reply_to_uid`, `first_response`, `section_title`, `clear_chat_version`, `deleted`, `offensive`, `is_likely_offensive`, `has_lewd_photo`, `is_masked`, além de submensagens vazias (`sticker`, `gift`, `story`, `video_call_msg_info`, `experimental_gift`, `verification_method`, `from_person_info`).
- **Ids de usuário:** o `from_person_id` do dono da conta tem um formato (65 caracteres) e o `user_id` das outras pessoas outro (76 caracteres). Para saber "quem mandou", compare `from_person_id` com o `chat_instance.uid` (a outra pessoa).
- `message_type` 22 com `allow_reply:false` apareceu como primeira mensagem automática de match/contato (inf, média). `message_type` 1 = texto (obs).
- **Efeito colateral observado:** num match novo sem mensagens marcado `is_unread:true` na folder 56, depois desta chamada o `is_unread` passou a `false` (lado do dono da conta). **Recibo de leitura para a outra pessoa: não verificado**, porque a conta não tinha nenhuma mensagem recebida não lida.
- **Paginação:** `direction:1` + `message_id` = uid da mais antiga já carregada. A resposta não traz `has_more` nem token; o backend considera página cheia (`count` itens) como "há mais".

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_CHAT_MESSAGES` |
| `message_type` (request) | **279** |
| campo no `body[0]` | `server_get_chat_messages` |
| tipo protobuf do request | `badoo.bma.ServerGetChatMessages` |
| resposta(s) esperada(s) | 280 `CLIENT_CHAT_MESSAGES` |
| seção | Chat |
| onde está no JS | `8819.*.js`, `Chat.getMessages`: `fetch_(279,280,new ServerGetChatMessages({chat_instance_id, count, direction, inclusive, message_id}))` |
| efeito colateral | — |

## O que faz

Pagina o histórico de uma conversa. `direction` é `TraversalDirection` (default 2 neste tipo). `message_id` é a âncora. A resposta é `CLIENT_CHAT_MESSAGES` (280). **Inferido:** é leitura pura (não marca lido), mas só é chamado depois de `SERVER_OPEN_CHAT`.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 279,
      "server_get_chat_messages": {
        "$gpb": "badoo.bma.ServerGetChatMessages",
        "chat_instance_id": "<USER_ID>",
        "count": 30,
        "direction": 2,
        "inclusive": false,
        "message_id": 0
      }
    }
  ],
  "message_id": 13,
  "message_type": 279,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerGetChatMessages` (bundle)

| campo | label | tipo | |
|---|---|---|
| `chat_instance_id` | opt | string |
| `offset` | opt | int32 |
| `message_id` | opt | int64 |
| `count` | opt | int32 |
| `direction` | opt | enum `TraversalDirection` (default 2) |
| `inclusive` | opt | bool |
| `chat_message_ids` | rep | string |
| `date_modified` | opt | int64 |
| `user_ids` | rep | string |
| `prev_page_token` | opt | string |
| `next_page_token` | opt | string |
| `conversation_type` | opt | enum `ConversationType` |
| `context` | opt | enum `ClientSource` |
| `sync_token` | opt | string |  |

## Resposta `CLIENT_CHAT_MESSAGES` (280), schema do bundle (não observado)

| campo | tipo | nota |
|---|---|---|
| `chat_instance` | `ChatInstance` | |
| `messages` | rep `ChatMessage` | veja abaixo |
| `has_more` | bool | há mais mensagens na direção pedida |
| `prev_page_token` / `next_page_token` | string | **Inferido:** paginação por token, como nas listas (`base64url(0x01+JSON)` lá). O request aceita `prev_page_token`/`next_page_token` |
| `sync_token` / `delay_sec` | string / int | sincronização incremental, igual a `SERVER_GET_USER_LIST` |

**Paginação até o início (testado):** pedir com `message_id` = id da mensagem mais antiga já carregada, `direction:1`, `count:N`, `inclusive:false`, e repetir enquanto vier página cheia.

### `ChatMessage` (campos principais)

| campo | tipo | nota |
|---|---|---|
| `uid` | string (req) | id da mensagem |
| `from_person_id` / `to_person_id` | string (req) | remetente e destinatário (user_id criptografado). O front compara `from_person_id` com o próprio id para saber se a mensagem é "sua" |
| `mssg` | string (req) | texto |
| `message_type` | `ChatMessageType` (req) | veja [`../enums.md`](../enums.md) (1 texto, 10 presente, 19 multimídia, 22 imagem, 23 sticker, 28/29 pedido e resposta, 30 selfie, 36 GIF, 50 pergunta…) |
| `read` | bool (req) | lida pelo destinatário |
| `date_created` / `date_modified` | int64 | timestamps (epoch; unidade não verificada) |
| `multimedia`, `image_url`, `frame_url`, `album_id`, `album_type` | | mídia |
| `sticker`, `gift`, `gif_message_info`, `video_call_msg_info`, `their_location` | | conteúdos especiais |
| `reply_to_uid` | string | resposta a outra mensagem |
| `is_liked`, `deleted`, `can_delete`, `offensive`, `is_masked` | bool | estado |
| `total_unread`, `unread_from_user` | int | contadores |

## Questões abertas (precisam de execução)

Não executado nesta sessão (veja `../open-questions.md`): se funciona sem `SERVER_OPEN_CHAT` antes e se gera recibo de leitura. **Inferido:** o recibo visível vem de `SERVER_CHAT_MESSAGE_READ` (555), que o front manda separado, com throttle. Mas o servidor também pode marcar como lido no `OPEN_CHAT`.
