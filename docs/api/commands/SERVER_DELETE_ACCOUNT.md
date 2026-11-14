# SERVER_DELETE_ACCOUNT

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_DELETE_ACCOUNT` |
| `message_type` (request) | **43** |
| campo no `body[0]` | `server_delete_account` |
| tipo protobuf do request | `badoo.bma.ServerDeleteAccount` |
| resposta(s) esperada(s) | 337 `CLIENT_DELETE_ACCOUNT_SUCCESS` |
| seção | Conta |
| onde está no JS | `pages.*.js`: `new Ay(43,{reason_code, text}).onResponse(337, …)`; fluxo com `SERVER_GET_DELETE_ACCOUNT_INFO` (338) e `SERVER_GET_DELETE_ACCOUNT_ALTERNATIVES` (399) |
| efeito colateral | **Irreversível.** |

## O que faz

Apaga a conta. Listado só para completude. **Nunca executar.**

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 43,
      "server_delete_account": {
        "reason_code": "<CODE>",
        "text": "<TEXTO>"
      }
    }
  ],
  "message_id": 23,
  "message_type": 43,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerDeleteAccount` (bundle)

| campo | label | tipo | |
|---|---|---|
| `reason_code` | opt | string |
| `text` | opt | string |
| `current_password` | opt | string |
| `reason_codes` | rep | string |
| `screen_context` | opt | message `ScreenContext` |  |
