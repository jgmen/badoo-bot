# SERVER_REQUEST_PERSON_NOTICE

**Status:** observado em tráfego (34 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_REQUEST_PERSON_NOTICE` |
| `message_type` (request) | **157** (header `X-Message-type: 157`) |
| campo no `body[0]` | `folder_request` |
| tipo protobuf do request | `badoo.bma.FolderRequest` |
| `message_type` da resposta (envelope) | 6004 (`CLIENT_RESPONSE`) |
| corpos (`body[].message_type`) na resposta | 138 `CLIENT_PERSON_NOTICE` |
| páginas / ações que disparam | Toda carga de página do SPA (bootstrap). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Pede os contadores de badge ("pontinhos") das pastas. Request: `folder_request.folder_id: [8,0,6,4,53,54]` (visitantes, mensagens, curtiu você, favoritos, 53 e 54 não identificados) e `person_notice_type:[1]`. Resposta: `CLIENT_RESPONSE` com um `CLIENT_PERSON_NOTICE` (138) por pasta: `person_notice {type, folder, display_value, int_value}`.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 157,
      "folder_request": {
        "folder_id": [8, 0, 6, 4, 53, 54],
        "person_notice_type": [1]
      }
    }
  ],
  "message_id": 1,
  "message_type": 157,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `FolderRequest` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `folder_id` | rep | enum `FolderTypes` | sim |
| `person_notice_type` | rep | enum `PersonNoticeType` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 6004,
 "version": 1,
 "message_id": 0,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "person_notice": {
    "$gpb": "badoo.bma.PersonNotice",
    "type": 1,
    "folder": 8,
    "display_value": "<str>",
    "int_value": 0
   },
   "message_type": 138
  }
 ],
 "responses_count": 6
}
```
