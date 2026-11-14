# SERVER_GET_CONTEXTUAL_PAYWALL

**Status:** observado em tráfego (2 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_CONTEXTUAL_PAYWALL` |
| `message_type` (request) | **630** (header `X-Message-type: 630`) |
| campo no `body[0]` | `product_request` |
| tipo protobuf do request | `badoo.bma.ProductRequest` |
| `message_type` da resposta (envelope) | 153 (`CLIENT_PRODUCTS`) |
| corpos (`body[].message_type`) na resposta | 153 `CLIENT_PRODUCTS` |
| páginas / ações que disparam | `/credits` (`product_type:13`), `/spp` (`product_type:1`). As duas redirecionam para overlays de pagamento. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê a oferta/paywall de um produto (só exibição). Request `product_request {product_type, providers[], request_mode:1, unique_flow_id, experimental_is_for_instant_wizard}`. Resposta: `CLIENT_PRODUCTS` (153). Nenhuma compra foi feita. A compra seria `SERVER_PURCHASE_TRANSACTION` (166), **proibida/não executada**.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 630,
      "product_request": {
        "experimental_is_for_instant_wizard": true,
        "product_type": 13,
        "providers": [26, 100001, 102, 83, 170, 194, 193, 195, 192, 504],
        "request_mode": 1,
        "unique_flow_id": "<REDACTED>"
      }
    }
  ],
  "message_id": 1,
  "message_type": 630,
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
      "message_type": 630,
      "product_request": {
        "experimental_is_for_instant_wizard": true,
        "product_type": 1,
        "providers": [26, 100001, 102, 83, 170, 194, 193, 195, 192, 504],
        "request_mode": 1,
        "unique_flow_id": "<REDACTED>"
      }
    }
  ],
  "message_id": 1,
  "message_type": 630,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ProductRequest` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `feature` | opt | enum `FeatureType` (default 0) |  |
| `providers` | rep | enum `PaymentProviderType` | sim |
| `address_book_count` | opt | int32 |  |
| `google_advertising_id` | opt | string |  |
| `google_advertising_limited_ad_tracking` | opt | bool |  |
| `context` | opt | enum `ClientSource` |  |
| `connectivity_type` | opt | enum `ConnectivityType` |  |
| `user_id` | opt | string |  |
| `chat_initial_screen_type` | opt | enum `ChatBlockId` |  |
| `product_type` | opt | enum `PaymentProductType` | sim |
| `credits_for_product` | opt | enum `PaymentProductType` |  |
| `promo_block_type` | opt | enum `PromoBlockType` |  |
| `encrypted_user_id` | opt | string |  |
| `request_mode` | opt | enum `ProductRequestMode` (default 0) | sim |
| `promo_campaign_id` | opt | string |  |
| `external_id` | opt | string |  |
| `external_id_source` | opt | enum `PaymentProviderType` |  |
| `token` | opt | string |  |
| `cached_instant_paywall_identifier` | opt | string |  |
| `unique_flow_id` | opt | string | sim |
| `ignore_stored_details` | opt | bool |  |
| `view_mode` | opt | enum `ProductListViewMode` |  |
| `available_tabs` | rep | enum `PaymentProductType` |  |
| `referrer_type` | opt | enum `ReferrerType` |  |
| `price_token` | opt | string |  |
| `experimental_is_for_instant_wizard` | opt | bool | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 153,
 "version": 1,
 "message_id": 0,
 "object_type": 91,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "feature_product_list": {
    "$gpb": "badoo.bma.FeatureProductList",
    "feature": 0,
    "product_promos": [
     {
      "$gpb": "badoo.bma.PromoBlock",
      "mssg": "<str>",
      "pictures": [
       {
        "$gpb": "badoo.bma.ApplicationFeaturePicture",
        "display_images": "<str>",
        "badge_type": 5,
        "significance": 0
       }
      ],
      "ok_payment_product_type": 7,
      "promo_block_type": 1,
      "promo_block_position": 10,
      "context": 43,
      "header": "<str>",
      "stats_variation_id": 0
     }
    ],
    "default_carousel_promo": 0,
    "carousel_rotation_config": {
     "$gpb": "badoo.bma.PromoRotationConfig",
     "auto_rotation_enabled": false
    },
    "unique_flow_id": "<str>"
   },
   "message_type": 153
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
