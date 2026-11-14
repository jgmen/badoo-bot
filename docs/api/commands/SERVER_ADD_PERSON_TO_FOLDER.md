# SERVER_ADD_PERSON_TO_FOLDER

**Status:** **observado** (sessão 4, 2026-11-13: favoritou 1 match com `folder_id:4` e desfez com o comando 62).

## Resultado real (sessão 4)

Request igual ao exemplo abaixo (`folder_id:4`, `person_id`, `context:127`). Resposta: envelope **387** (ACK, sem corpo). Conferido com `SERVER_GET_USER` projeção `[610]`: `is_favourite` passou de `false` para `true`. Bloquear (`folder_id:9`) **não** foi executado.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_ADD_PERSON_TO_FOLDER` |
| `message_type` (request) | **63** |
| campo no `body[0]` | `server_folder_action` |
| tipo protobuf do request | `badoo.bma.ServerFolderAction` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Conexões / listas |
| onde está no JS | `387.*.js`, model `Folders.addUserToFolder`: `new ServerFolderAction().setPersonId(uid).setFolderId(folder)[.setCustomFolderId][.setContext]` → `fetch_(63,387,…)` |
| efeito colateral | **Afeta terceiros / a conta** (favoritar notifica a pessoa; bloquear). |

## O que faz

Adiciona uma pessoa a uma pasta. Com `folder_id: 4` = **favoritar**; com `folder_id: 9` = **bloquear** (o JS marca o uid como bloqueado localmente quando `folder === 9`).

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 63,
      "server_folder_action": {
        "$gpb": "badoo.bma.ServerFolderAction",
        "folder_id": 4,
        "person_id": "<USER_ID>",
        "context": 127
      }
    }
  ],
  "message_id": 10,
  "message_type": 63,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerFolderAction` (bundle)

| campo | label | tipo | |
|---|---|---|
| `folder_id` | req | enum `FolderTypes` |
| `person_id` | req | string |
| `custom_folder_id` | opt | string |
| `context` | opt | enum `ClientSource` |  |
