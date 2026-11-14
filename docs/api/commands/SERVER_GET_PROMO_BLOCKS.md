# SERVER_GET_PROMO_BLOCKS

**Status:** observado em tráfego (4 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_PROMO_BLOCKS` |
| `message_type` (request) | **583** (header `X-Message-type: 583`) |
| campo no `body[0]` | `server_get_promo_blocks` |
| tipo protobuf do request | `badoo.bma.ServerGetPromoBlocks` |
| `message_type` da resposta (envelope) | 584 (`CLIENT_PROMO_BLOCKS`) |
| corpos (`body[].message_type`) na resposta | 584 `CLIENT_PROMO_BLOCKS` |
| páginas / ações que disparam | `/encounters` (contexts 1/2/3), `/own-profile` (context 8), `/credits`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Pede banners suportados por contexto e posição (`requested_promos[] {context, position, types[]}`). Resposta: `CLIENT_PROMO_BLOCKS` (584).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 583,
      "server_get_promo_blocks": {
        "requested_promos": [
          {
            "context": 1,
            "position": 10,
            "types": [10]
          },
          {
            "context": 2,
            "position": 10,
            "types": [10]
          },
          {
            "context": 3,
            "position": 10,
            "types": [10]
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 583,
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
      "message_type": 583,
      "server_get_promo_blocks": {
        "$gpb": "badoo.bma.ServerGetPromoBlocks",
        "requested_promos": [
          {
            "$gpb": "badoo.bma.SupportedPromoBlockTypes",
            "context": 8,
            "position": 11,
            "types": [13, 68, 65, 149, 195, 165, 199]
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 583,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerGetPromoBlocks` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `requested_promos` | rep | message `SupportedPromoBlockTypes` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 584,
 "version": 1,
 "message_id": 0,
 "object_type": 417,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_promo_blocks": {
    "$gpb": "badoo.bma.ClientPromoBlocks",
    "promo_blocks": [
     {
      "$gpb": "badoo.bma.PromoBlock",
      "other_text": "<str>",
      "pictures": [
       {
        "$gpb": "badoo.bma.ApplicationFeaturePicture",
        "display_images": "<str>",
        "disable_masking": true
       }
      ],
      "promo_block_type": 199,
      "promo_block_position": 11,
      "credits_cost": "<str>",
      "unique_id": "<str>",
      "buttons": [
       {
        "$gpb": "badoo.bma.CallToAction",
        "action": 63,
        "redirect_page": {
         "$gpb": "badoo.bma.RedirectPage",
         "redirect_page": 104,
         "profile_quality_walkthrough_step": 0
        }
       }
      ],
      "stats_required": [0],
      "context": 8,
      "stats_variation_id": 0
     }
    ]
   },
   "message_type": 584
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
