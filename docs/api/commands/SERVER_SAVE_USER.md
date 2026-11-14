# SERVER_SAVE_USER

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SAVE_USER` |
| `message_type` (request) | **405** |
| campo no `body[0]` | `server_save_user` |
| tipo protobuf do request | `badoo.bma.ServerSaveUser` |
| resposta(s) esperada(s) | 404 `CLIENT_USER`, 1 `CLIENT_SERVER_ERROR` |
| seção | Perfil próprio |
| onde está no JS | `1087.*.js`, model `Profiles` (`setRequestMessageType:405`, `setResponseMessageType:404|1`); exemplos em `manual-location.*.js` e `intentions-page-story.*.js` |
| efeito colateral | Altera o próprio perfil. Não executado. |

## O que faz

Salva campos do próprio usuário. Usa `save_field_filter.projection` com os mesmos ids de `UserField` para indicar quais campos gravar:

```js
new Ay(405, {screen_context:{flow_id, screen}, user:{user_id: me, city:{name,id}}, save_field_filter:{projection:[93]}})      // cidade
new Ay(405, {screen_context:{…}, user:{user_id: me, tiw_idea:{tiw_phrase_id}}, save_field_filter:{projection:[494]}})        // intenção
```

Isso confirma, de forma independente, que **93 = city** e **494 = tiw_idea**.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 405,
      "server_save_user": {
        "user": {
          "user_id": "<MY_USER_ID>",
          "city": {
            "id": 0,
            "name": "<CIDADE>"
          }
        },
        "save_field_filter": {
          "projection": [
            93
          ]
        }
      }
    }
  ],
  "message_id": 20,
  "message_type": 405,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerSaveUser` (bundle)

| campo | label | tipo | |
|---|---|---|
| `user` | opt | message `User` |
| `save_field_filter` | opt | message `UserFieldFilter` |
| `return_field_filter` | opt | message `UserFieldFilter` |
| `context` | opt | enum `ClientSource` |
| `screen_context` | opt | message `ScreenContext` |  |
