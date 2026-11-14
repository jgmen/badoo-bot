# SERVER_REMOVE_PERSON_FROM_FOLDER

**Status:** **observado** (sessão 4, 2026-11-13: desfavoritou o match favoritado logo antes).

## Resultado real (sessão 4)

**Funciona; não é legado.** Request: `server_folder_action {folder_id:4, person_id, context:127}`. Resposta: envelope **6004** com dois corpos `CLIENT_PERSON_NOTICE` (138): `person_notice {type:1, folder:4, int_value:0}` e `{type:1, folder:31, int_value:0}`, que atualizam os contadores das pastas 4 (favoritos) e 31 (inf: pasta relacionada a favoritos). `is_favourite` voltou para `false` (conferido).

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_REMOVE_PERSON_FROM_FOLDER` |
| `message_type` (request) | **62** |
| campo no `body[0]` | `server_folder_action` |
| tipo protobuf do request | `badoo.bma.ServerFolderAction` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Conexões / listas |
| onde está no JS | Tipo listado na tabela de `message_type` (62) com o mesmo corpo `server_folder_action`. No front atual, remover de pasta usa `SERVER_SECTION_USER_ACTION` com `action:1` (`removeUserFromFolder` → `removeUsers`) |
| efeito colateral | Escrita na conta. |

## O que faz

Remove uma pessoa de uma pasta (desfavoritar, desbloquear). Mesmo schema de `SERVER_ADD_PERSON_TO_FOLDER`. Não achei chamada direta ao 62 nos bundles; ele pode ser legado.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 62,
      "server_folder_action": {
        "$gpb": "badoo.bma.ServerFolderAction",
        "folder_id": 4,
        "person_id": "<USER_ID>"
      }
    }
  ],
  "message_id": 11,
  "message_type": 62,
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
