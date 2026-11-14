# SERVER_GET_NEXT_PROMO_BLOCKS

**Status:** observado em tráfego (4 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_NEXT_PROMO_BLOCKS` |
| `message_type` (request) | **460** (header `X-Message-type: 460`) |
| campo no `body[0]` | `server_get_next_promo_blocks` |
| tipo protobuf do request | `badoo.bma.ServerGetNextPromoBlocks` |
| `message_type` da resposta (envelope) | 461 (`CLIENT_NEXT_PROMO_BLOCKS`) |
| corpos (`body[].message_type`) na resposta | 461 `CLIENT_NEXT_PROMO_BLOCKS` |
| páginas / ações que disparam | `/connections` (`context:127`). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Pede os próximos banners promocionais de uma tela. Request: `context` (`ClientSource`) e `promo_block_request_params[] {position, count, shown_promo_blocks}`. Resposta: `CLIENT_NEXT_PROMO_BLOCKS` (461).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 460,
      "server_get_next_promo_blocks": {
        "$gpb": "badoo.bma.ServerGetNextPromoBlocks",
        "context": 127,
        "promo_block_request_params": [
          {
            "$gpb": "badoo.bma.PromoBlockRequestParams",
            "position": 1,
            "count": 4,
            "shown_promo_blocks": []
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 460,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerGetNextPromoBlocks` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `showed_promo_blocks` | rep | enum `PromoBlockType` |  |
| `promo_block_positions` | rep | enum `PromoBlockPosition` |  |
| `context` | opt | enum `ClientSource` | sim |
| `promo_block_request_params` | rep | message `PromoBlockRequestParams` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 461,
 "version": 1,
 "message_id": 0,
 "object_type": 306,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_next_promo_blocks": {
    "$gpb": "badoo.bma.ClientNextPromoBlocks"
   },
   "message_type": 461
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
