# SERVER_SECTION_USER_ACTION

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SECTION_USER_ACTION` |
| `message_type` (request) | **259** |
| campo no `body[0]` | `server_section_user_action` |
| tipo protobuf do request | `badoo.bma.ServerSectionUserAction` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND`, 246 `CLIENT_USER_LIST` |
| seção | Conexões / listas |
| onde está no JS | `387.*.js`, model `Folders`: `removeUsers` (action 1), `markPeopleViewed` (action 2), `revealUser` (action 3), `markAsGentleLetdownBlocked` (action 5, folder 9, context 209), `unmatchUser` (action 10, folder 31) |
| efeito colateral | Depende de `action`: 1/5/10 afetam terceiros ou a conta (remover, bloquear, desfazer match). |

## O que faz

Ação em lote sobre usuários de uma pasta. Request `server_section_user_action {folder_id, action, user_list:[{person_id:[...], section_id?, section_type?}], context?}`.

| `action` | uso no JS | efeito |
|---|---|---|
| 1 | `removeUsers` (remover da lista; em `/connections` "remover conversas", folder 56 e 4) | escrita |
| 2 | `markPeopleViewed` (marca como visto e zera `is_unread`) | escrita (estado próprio) |
| 3 | `revealUser` (resposta 246) | escrita/consumo |
| 5 | `markAsGentleLetdownBlocked` (folder 9, context 209) | **bloqueio** |
| 10 | `unmatchUser` (folder 31) | **desfaz match** |

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 259,
      "server_section_user_action": {
        "$gpb": "badoo.bma.ServerSectionUserAction",
        "folder_id": 56,
        "action": 2,
        "user_list": [
          {
            "$gpb": "badoo.bma.SectionUserActionList",
            "person_id": [
              "<USER_ID>"
            ]
          }
        ],
        "context": 127
      }
    }
  ],
  "message_id": 9,
  "message_type": 259,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerSectionUserAction` (bundle)

| campo | label | tipo | |
|---|---|---|
| `action` | opt | enum `SectionActionType` |
| `folder_id` | opt | enum `FolderTypes` |
| `user_list` | rep | message `SectionUserActionList` |
| `context` | opt | enum `ClientSource` |
| `place_id` | opt | string |
| `verification_method` | opt | message `VerificationAccessObject` |
| `user_field_filter` | opt | message `UserFieldFilter` |  |
