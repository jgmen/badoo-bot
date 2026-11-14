# SERVER_USER_ACTION

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_USER_ACTION` |
| `message_type` (request) | **541** |
| campo no `body[0]` | `server_user_action` |
| tipo protobuf do request | `badoo.bma.ServerUserAction` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Chat |
| onde está no JS | `connections.*.js`, model `EncountersC4CChatRequest` (`set:{message:541,response:387}`), `accept(t)` → `{user_id:t, action_type:8, client_source:89}` |
| efeito colateral | **Afeta terceiros.** |

## O que faz

Ação genérica sobre outro usuário. Único uso encontrado: **aceitar um pedido de chat** ("chat request" do Encontros) com `action_type: 8`, `client_source: 89`.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 541,
      "server_user_action": {
        "user_id": "<USER_ID>",
        "action_type": 8,
        "client_source": 89
      }
    }
  ],
  "message_id": 22,
  "message_type": 541,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerUserAction` (bundle)

| campo | label | tipo | |
|---|---|---|
| `user_id` | opt | string |
| `action_type` | opt | enum `UserActionType` |
| `client_source` | opt | enum `ClientSource` |
| `user_field_filter` | opt | message `UserFieldFilter` |
| `stat_user_source` | opt | enum `StatUserSource` |
| `stat_user_view` | opt | enum `StatUserView` |  |
