# SERVER_SEND_USER_REPORT

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SEND_USER_REPORT` |
| `message_type` (request) | **70** |
| campo no `body[0]` | `server_send_user_report` |
| tipo protobuf do request | `badoo.bma.ServerSendUserReport` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND`, 605 `CLIENT_SEND_USER_REPORT`, 280 `CLIENT_CHAT_MESSAGES` |
| seção | Segurança |
| onde está no JS | `5878.*.js`, model `ReportUser` (`get 68→69`, `set 70→387|605|280`) |
| efeito colateral | **Afeta terceiros** (denúncia/bloqueio). Proibido. |

## O que faz

Denúncia. `set` monta `new ServerSendUserReport().setPersonId(userId)` mais `report_type_id`, `comment`, `message_id_list`, `block_user`, `context`, `report_type`, `message_id`, `stream_id` e `report_subtype_id`. Os tipos de denúncia vêm de `SERVER_GET_REPORT_TYPES` (68 → `CLIENT_REPORT_TYPES` 69). **Inferido:** é leitura, mas faz parte do fluxo de denúncia; também não executei.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 70,
      "server_send_user_report": {
        "$gpb": "badoo.bma.ServerSendUserReport",
        "person_id": "<USER_ID>",
        "report_type_id": "<ID>",
        "comment": "<TEXTO>",
        "block_user": true,
        "context": 10
      }
    }
  ],
  "message_id": 16,
  "message_type": 70,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerSendUserReport` (bundle)

| campo | label | tipo | |
|---|---|---|
| `report_type_id` | req | string |
| `person_id` | req | string |
| `comment` | opt | string |
| `block_user` | opt | bool |
| `photo_id` | opt | string |
| `context` | opt | enum `ClientSource` |
| `message_id` | opt | string |
| `message_id_list` | rep | string |
| `email` | opt | string |
| `stream_id` | opt | string |
| `report_type` | opt | enum `AbuseReportType` |
| `conversation_id` | opt | string |
| `object_type` | opt | enum `ReportedObjectType` |
| `object_id` | opt | string |
| `report_subtype_id` | opt | int32 |
| `is_feedback_limit_applied` | opt | bool |
| `collectives_content_type` | opt | enum `CollectivesContentType` |
| `post_id` | opt | int64 |
| `comment_id` | opt | int64 |
| `reply_id` | opt | int64 |
| `hive_id` | opt | string |
| `hives_content_type` | opt | enum `HivesContentType` |
| `hive_post_id` | opt | string |
| `hive_comment_id` | opt | string |
| `hive_reply_id` | opt | string |
| `hive_event_id` | opt | string |
| `report_reason_uids` | rep | string |  |
