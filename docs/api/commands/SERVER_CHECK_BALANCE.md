# SERVER_CHECK_BALANCE

**Status:** observado em tráfego (29 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_CHECK_BALANCE` |
| `message_type` (request) | **573** (header `X-Message-type: 573`) |
| campo no `body[0]` | `server_check_balance` |
| tipo protobuf do request | `badoo.bma.ServerCheckBalance` |
| `message_type` da resposta (envelope) | 574 (`CLIENT_BALANCE`) |
| corpos (`body[].message_type`) na resposta | 574 `CLIENT_BALANCE` |
| páginas / ações que disparam | Toda carga de página do SPA (bootstrap); `/own-profile` com `types:[1]`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Consulta saldos (créditos e similares). `types` são tipos de saldo (`BalanceType`, valores 1, 2, 12 e 13 observados, sem nomes). A resposta `CLIENT_BALANCE` (574) traz `balances[] {type, value, balance_ts}`.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 573,
      "server_check_balance": {
        "types": [12, 2, 13]
      }
    }
  ],
  "message_id": 1,
  "message_type": 573,
  "version": 1,
  "is_background": false
}
```

Variante 2:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 573,
      "server_check_balance": {
        "types": [1]
      }
    }
  ],
  "message_id": 1,
  "message_type": 573,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerCheckBalance` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `types` | rep | enum `BalanceType` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 574,
 "version": 1,
 "message_id": 0,
 "object_type": 407,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_balance": {
    "$gpb": "badoo.bma.ClientBalance",
    "balances": [
     {
      "$gpb": "badoo.bma.Balance",
      "type": 12,
      "value": 0,
      "balance_ts": 0
     }
    ]
   },
   "message_type": 574
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
