# SERVER_GET_POPULARITY

**Status:** observado em tráfego (1 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_POPULARITY` |
| `message_type` (request) | **418** (header `X-Message-type: 418`) |
| campo no `body[0]` | — (body só com `message_type`) |
| tipo protobuf do request | — |
| `message_type` da resposta (envelope) | 419 (`CLIENT_POPULARITY`) |
| corpos (`body[].message_type`) na resposta | 419 `CLIENT_POPULARITY` |
| páginas / ações que disparam | `/popularity`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Página de popularidade. O body vai sem campo. Resposta: `CLIENT_POPULARITY` (419) com `popularity_page`.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 418
    }
  ],
  "message_id": 1,
  "message_type": 418,
  "version": 1,
  "is_background": false
}
```

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 419,
 "version": 1,
 "message_id": 0,
 "object_type": 275,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "popularity_page": {
    "$gpb": "badoo.bma.PopularityPage",
    "days": [
     {
      "$gpb": "badoo.bma.PopularityDay",
      "date": 0,
      "value": 0,
      "level": 10,
      "popularity_lines": ["<str>"],
      "received_activity": [
       {
        "$gpb": "badoo.bma.ReceivedActivity",
        "type": 1,
        "number": 0,
        "text": "<str>"
       }
      ]
     }
    ],
    "footer": "<str>",
    "promo_blocks": [
     {
      "$gpb": "badoo.bma.PromoBlock",
      "mssg": "<str>",
      "action": "<str>",
      "header": "<str>",
      "ok_action": 0,
      "pictures": [
       {
        "$gpb": "badoo.bma.ApplicationFeaturePicture",
        "display_images": "<str>",
        "badge_type": 5
       }
      ],
      "ok_payment_product_type": 7,
      "promo_block_type": 1,
      "promo_block_position": 1,
      "credits_cost": "<str>",
      "payment_amount": 0,
      "other_text": "<str>"
     }
    ]
   },
   "message_type": 419
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
