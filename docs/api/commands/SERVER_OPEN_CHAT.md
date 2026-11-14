# SERVER_OPEN_CHAT

**Status:** **observado** (sessão 4, 2026-11-13: 2 chamadas fora do navegador, numa conversa já lida dos dois lados).

## Resultado real (sessão 4)

Request: `{chat_instance_id: <user_id da outra pessoa>, user_field_filter:{projection:[...]}, context:10, folder_id:0, message_count:30}`. Resposta: envelope **103** `CLIENT_OPEN_CHAT` com `client_open_chat`:

- `chat_instance`: `uid`, `date_modified`, `counter` (nº de mensagens), **`my_unread_messages`**, **`their_unread_messages`**, `is_match`, `other_account_deleted`, `feels_like_chatting`, `promo_message`, `chat_icebreaker_ask`, `their_icon_id`, `my_icon_id`, `is_new`, `open_stickers`.
- `chat_messages[]`: da **mais antiga para a mais nova**, ao contrário de `SERVER_GET_CHAT_MESSAGES` com `direction:2`. Mesmo formato de `ChatMessage`.
- `chat_user`: o `User` da outra pessoa, com a projeção pedida.
- `chat_settings`: `allow_reply`, `input_settings` (seções/itens do teclado: GIF, sticker, foto…), `multimedia_settings`, `live_location_settings`, `feature_order`.
- `read_messages_timestamp`: até quando a outra pessoa leu (inf).
- `encrypted_comet_url`, `encrypted_im_writing`: canais do comet para essa conversa.
- `is_chat_available`, `is_not_interested`, `user_originated_message`, `promo_banners`.

**Recibo de leitura:** a conversa já estava lida, então não foi possível ver se o `OPEN_CHAT` sozinho marca como lido. Os contadores `my_unread_messages`/`their_unread_messages` e o `read_messages_timestamp` são os campos para medir isso no teste pendente.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_OPEN_CHAT` |
| `message_type` (request) | **102** |
| campo no `body[0]` | `server_open_chat` |
| tipo protobuf do request | `badoo.bma.ServerOpenChat` |
| resposta(s) esperada(s) | 103 `CLIENT_OPEN_CHAT` |
| seção | Chat |
| onde está no JS | `8819.*.js`, model `Chat` (`getRequestMessageType:102`, `getResponseMessageType:[103]`), `getClientOpenChat` |
| efeito colateral | Provável recibo de leitura para a outra pessoa (não confirmado). |

## O que faz

Abre uma conversa e devolve o histórico inicial, as configurações do chat e o usuário. O JS monta `new ServerOpenChat().setChatInstanceId(userId).setUserFieldFilter(…)` e, opcionalmente, `context`, `folder_id`, `user_type`, `allow_consume_chat_unblocker`, além de `initial_screen_user_field_filter`. O `chat_instance_id` é o **user_id da outra pessoa** (o JS loga `WRONG CHAT USER ID` se o valor não parecer um id).

**Não executado.** Abrir a conversa leva o front a enviar recibos de leitura em seguida (`SERVER_CHAT_MESSAGE_READ`, com throttle de 500 ms em `sendReadTimestamp`). Isso é visível para a outra pessoa. **Inferido:** o próprio `SERVER_OPEN_CHAT` pode marcar como lido no servidor.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 102,
      "server_open_chat": {
        "$gpb": "badoo.bma.ServerOpenChat",
        "chat_instance_id": "<USER_ID>",
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [
            200,
            210,
            230,
            340
          ]
        },
        "context": 10,
        "folder_id": 0,
        "initial_screen_user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [
            200
          ]
        }
      }
    }
  ],
  "message_id": 12,
  "message_type": 102,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerOpenChat` (bundle)

| campo | label | tipo | |
|---|---|---|
| `chat_instance_id` | req | string |
| `last_modified` | opt | int64 |
| `folder_id` | opt | enum `FolderTypes` |
| `multimedia_preview_image_size` | opt | message `PhotoSize` |
| `multimedia_large_image_size` | opt | message `PhotoSize` |
| `user_field_filter` | opt | message `UserFieldFilter` |
| `message_count` | opt | int32 |
| `initial_screen_user_field_filter` | opt | message `UserFieldFilter` |
| `context` | opt | enum `ClientSource` |
| `conversation_id` | opt | string |
| `user_type` | opt | enum `UserType` |
| `conversation_field_filter` | opt | message `ConversationFieldFilter` |
| `conversation_type` | opt | enum `ConversationType` |
| `message_id` | opt | string |
| `allow_consume_chat_unblocker` | opt | bool |
| `screen_context` | opt | message `ScreenContext` |  |

## Resposta `CLIENT_OPEN_CHAT` (103), schema do bundle (não observado)

Campos mais úteis: `chat_instance` (req), `chat_messages[]` (`ChatMessage`, veja `SERVER_GET_CHAT_MESSAGES.md`), `chat_user` (`User`, com a projeção pedida), `chat_settings`, `is_chat_available`, `max_unanswered_messages`, `read_messages_timestamp` (até quando a **outra pessoa** leu), `last_seen_message_id`, `has_prev_messages`/`has_next_messages`, `prev_page_token`/`next_page_token`, `sync_token`, `initial_chat_screen`, `interests_in_common`, `encrypted_comet_url` e `encrypted_im_writing` (canal comet por conversa; veja `COMET.md`).
