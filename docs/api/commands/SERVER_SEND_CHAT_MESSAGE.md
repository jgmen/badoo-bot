# SERVER_SEND_CHAT_MESSAGE

**Status:** **observado** (sessão 3, 2026-11-13: 1 mensagem de texto, fora do navegador).

## Resultado real (sessão 3)

Request igual ao exemplo abaixo, com `uid` = timestamp em ms (string), `from_person_id` = id do dono da conta no formato que aparece em `from_person_id` das próprias mensagens (65 caracteres), `to_person_id` = `user_id` da outra pessoa, `message_type:1`, `read:false`. Resposta: envelope **151** `CLIENT_CHAT_MESSAGE_RECEIVED` com `chat_message_received {uid (o enviado), success:true, chat_message {…}}`. O `chat_message` devolvido traz o `uid` definitivo do servidor (numérico, 10 dígitos), `date_created`, `first_response:true`, `allow_edit_until_timestamp` (+24 h) e um `banner` promocional (`promo_block_type:514`, botões, `chat_triggers`). Um `SERVER_GET_CHAT_MESSAGES` logo depois mostrou a mensagem nova em primeiro lugar, com `read:false`, e `counter` subiu de 1 para 2.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SEND_CHAT_MESSAGE` |
| `message_type` (request) | **104** |
| campo no `body[0]` | `chat_message` |
| tipo protobuf do request | `badoo.bma.ChatMessage` |
| resposta(s) esperada(s) | 151 `CLIENT_CHAT_MESSAGE_RECEIVED` |
| seção | Chat |
| onde está no JS | `8819.*.js`, model `Chat` (`setRequestMessageType:104`, `setResponseMessageType:151|1`); o GIF usa `messageType:36` dentro de `ChatMessage` |
| efeito colateral | **Afeta terceiros** (entrega mensagem). |

## O que faz

Envia mensagem. O body usa o campo `chat_message` (`badoo.bma.ChatMessage`), com obrigatórios `uid` (id local da mensagem), `from_person_id`, `to_person_id`, `mssg` (texto), `message_type` (`ChatMessageType`; 1 = texto, inferido; 36 = GIF, observado no JS) e `read`. A resposta é `CLIENT_CHAT_MESSAGE_RECEIVED` (151). Edição usa `SERVER_UPDATE_CHAT_MESSAGE` (705); exclusão, `SERVER_DELETE_CHAT_MESSAGE` (373).

**Proibido pelas regras deste trabalho; não executado.**

## Foto no chat (tipo 19)

**Status:** **inferido** do bundle web (`connections.*.js`, `8819.*.js`,
`multimedia.*.js`), 2026-11-18; ainda **não observado** com uma foto real.

1. **Upload.** O chat web monta um `FormData` com um único campo `file` (o
   arquivo escolhido, `accept=image/*`) e faz `POST` para a URL do endpoint externo
   **tipo 5** (`external_endpoints` de `client_common_settings`, recebido no
   `SERVER_APP_STARTUP` logado; `http://` vira `https://`). Sem esse endpoint o
   front falha com "No upload endpoint provided.". A resposta é JSON
   `{"photo_id": "<id>"}` (o mesmo código aceita `audio_id` para áudio, tipo 33).
   Sessão deslogada só devolve os tipos 1, 2, 3, 6, 12, 13, 15, 16, 19, 25, 30, 31, 32 e 36.
2. **Mensagem.** `SERVER_SEND_CHAT_MESSAGE` com `message_type: 19`, `mssg: ""` e:

```json
"multimedia": {
  "format": 1,
  "photo": {"id": "<photo_id>"},
  "visibility": {"visibility_type": 4}
}
```

`ChatModel.createMultimedia` monta exatamente isso (`format || 1`, `Photo.id`,
`MultimediaVisibility.visibility_type`). A tela de envio do web sempre usa
`visibility: 4`; as opções do servidor ficam em
`SERVER_OPEN_CHAT → chat_settings.multimedia_settings.multimedia_config.visibility`.
Ao receber, a foto chega como tipo 19 com a URL em `multimedia.photo.large_url`
(`preview_url` também), não em `image_url`.

Implementado em `BadooClient.upload_chat_photo` / `send_photo` e na rota
`POST /api/v1/messages/photo`, que só aceita fotos da pasta autorizada.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 104,
      "chat_message": {
        "$gpb": "badoo.bma.ChatMessage",
        "uid": "<LOCAL_UID>",
        "from_person_id": "<MY_USER_ID>",
        "to_person_id": "<USER_ID>",
        "mssg": "<TEXTO>",
        "message_type": 1,
        "read": false
      }
    }
  ],
  "message_id": 14,
  "message_type": 104,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ChatMessage` (bundle)

| campo | label | tipo | |
|---|---|---|
| `uid` | req | string |
| `date_modified` | opt | int64 |
| `from_person_id` | req | string |
| `to_person_id` | req | string |
| `mssg` | req | string |
| `message_type` | req | enum `ChatMessageType` |
| `read` | req | bool |
| `album_id` | opt | string |
| `total_unread` | opt | int32 |
| `their_location` | opt | message `GeoLocation` |
| `unread_from_user` | opt | int32 |
| `image_url` | opt | string |
| `frame_url` | opt | string |
| `multimedia` | opt | message `Multimedia` |
| `can_delete` | opt | bool |
| `deleted` | opt | bool |
| `section_title` | opt | string |
| `from_person_info` | opt | message `ChatUserInfo` |
| `chat_block_id` | opt | enum `ChatBlockId` |
| `sticker` | opt | message `Sticker` |
| `gift` | opt | message `PurchasedGift` |
| `offensive` | opt | bool |
| `banner` | opt | message `PromoBlock` |
| `from_user` | opt | message `User` |
| `display_message` | opt | string |
| `album_type` | opt | enum `AlbumType` |
| `verification_method` | opt | message `VerificationAccessObject` |
| `date_created` | opt | int64 |
| `access_response_type` | opt | enum `AccessResponseType` |
| `is_liked` | opt | bool |
| `reply_to_uid` | opt | string |
| `first_response` | opt | bool |
| `video_call_msg_info` | opt | message `VideoCallMsgInfo` |
| `to_conversation_id` | opt | string |
| `gif_message_info` | opt | message `GifMessageInfo` |
| `context` | opt | enum `ClientSource` |
| `is_masked` | opt | bool |
| `allow_report` | opt | bool |
| `emojis_count` | opt | int32 |
| `has_emoji_characters_only` | opt | bool |
| `opener_id` | opt | string |
| `user_substitute_id` | opt | string |
| `extra_mssgs` | rep | string |
| `allow_reply` | opt | bool |
| `allow_edit_until_timestamp` | opt | int64 |
| `is_edited` | opt | bool |
| `replied_chat_message` | opt | message `ChatMessage` |
| `allow_forwarding` | opt | bool |
| `forwarding_info` | opt | message `ForwardingInfo` |
| `multimedia_batch` | rep | message `Multimedia` |
| `clear_chat_version` | opt | int64 |
| `access_object` | opt | enum `AccessObject` |
| `mentions` | rep | message `ChatMention` |
| `is_declined` | opt | bool |
| `resent_after_inappropriate_mark` | opt | bool |
| `live_location` | opt | message `LiveLocation` |
| `has_lewd_photo` | opt | bool |
| `music_track` | opt | message `MusicTrack` |
| `stats_data` | opt | string |
| `date_modified_msec` | opt | int64 |
| `question` | opt | message `Question` |
| `is_reported` | opt | bool |
| `reaction` | opt | message `Reaction` |
| `allow_like` | opt | bool |
| `is_legacy` | opt | bool |
| `list_section_context` | opt | message `ListSectionContext` |
| `dating_hub_experience_msg_info` | opt | message `DatingHubExperienceMsgInfo` |
| `is_likely_offensive` | opt | bool |
| `game_id` | opt | string |
| `promo_blocks` | rep | message `PromoBlock` |
| `poll` | opt | message `Poll` |
| `known_for_badge` | opt | message `KnownForBadge` |
| `opening_move_reply_id` | opt | string |
| `draft_id` | opt | string |
| `composed_offline` | opt | bool |  |
