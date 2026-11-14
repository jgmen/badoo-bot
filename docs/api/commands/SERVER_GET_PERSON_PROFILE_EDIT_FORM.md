# SERVER_GET_PERSON_PROFILE_EDIT_FORM

**Status:** observado em tráfego (2 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_PERSON_PROFILE_EDIT_FORM` |
| `message_type` (request) | **377** (header `X-Message-type: 377`) |
| campo no `body[0]` | `server_person_profile_edit_form` |
| tipo protobuf do request | `badoo.bma.ServerPersonProfileEditForm` |
| `message_type` da resposta (envelope) | 378 (`CLIENT_PERSON_PROFILE_EDIT_FORM`) |
| corpos (`body[].message_type`) na resposta | 378 `CLIENT_PERSON_PROFILE_EDIT_FORM` |
| páginas / ações que disparam | `/own-profile-edit`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê o formulário de edição do próprio perfil: campos, opções e valores atuais. Request: `server_person_profile_edit_form {unit_type:1, type:[2,3,4,13,7,8,9,11,10,21,12,26,29,32,33,36,34,35]}`, onde `type` são as seções do formulário (`ProfileOptionType`). Resposta: `CLIENT_PERSON_PROFILE_EDIT_FORM` (378). A escrita correspondente é `SERVER_SAVE_PERSON_PROFILE` (67), não executada.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 377,
      "server_person_profile_edit_form": {
        "$gpb": "badoo.bma.ServerPersonProfileEditForm",
        "unit_type": 1,
        "type": [2, 3, 4, 13, 7, 8, 9, 11, 10, 21, "…(+8)"]
      }
    }
  ],
  "message_id": 1,
  "message_type": 377,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerPersonProfileEditForm` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `type` | rep | enum `ProfileOptionType` | sim |
| `unit_type` | opt | enum `Unit` (default 0) | sim |
| `game_mode` | opt | enum `GameMode` |  |
| `context` | opt | enum `ClientSource` |  |
| `profile_field_id` | opt | string |  |
| `section_type` | opt | enum `UserSectionType` |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 378,
 "version": 1,
 "message_id": 0,
 "object_type": 246,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_person_profile_edit_form": {
    "$gpb": "badoo.bma.ClientPersonProfileEditForm",
    "options": [
     {
      "…": "(16 chaves omitidas)"
     }
    ]
   },
   "message_type": 378
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
