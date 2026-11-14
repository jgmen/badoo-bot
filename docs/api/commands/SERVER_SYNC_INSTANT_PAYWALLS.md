# SERVER_SYNC_INSTANT_PAYWALLS

**Status:** observado em tráfego (27 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SYNC_INSTANT_PAYWALLS` |
| `message_type` (request) | **749** (header `X-Message-type: 749`) |
| campo no `body[0]` | `server_sync_instant_paywalls` |
| tipo protobuf do request | `badoo.bma.ServerSyncInstantPaywalls` |
| `message_type` da resposta (envelope) | 750 (`CLIENT_INSTANT_PAYWALL_LIST`), 6004 (`CLIENT_RESPONSE`) |
| corpos (`body[].message_type`) na resposta | 455 `CLIENT_COMMON_SETTINGS_CHANGED`, 750 `CLIENT_INSTANT_PAYWALL_LIST` |
| páginas / ações que disparam | Toda carga de página do SPA (bootstrap). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Sincroniza o cache local de paywalls ("instant paywalls"). O cliente manda `cached_paywalls[] {product_type, request_mode, cached_instant_paywall_identifier}`, onde o identificador é um base64 de JSON com data, `price_ids` e `geo`. O servidor devolve `CLIENT_INSTANT_PAYWALL_LIST` (750) e às vezes `CLIENT_COMMON_SETTINGS_CHANGED` (455). Só leitura e cache; não compra nada.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 749,
      "server_sync_instant_paywalls": {
        "cached_paywalls": [
          {
            "product_type": 1,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          },
          {
            "product_type": 66,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          },
          {
            "product_type": 13,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 749,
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
      "message_type": 749,
      "server_sync_instant_paywalls": {
        "cached_paywalls": []
      }
    }
  ],
  "message_id": 1,
  "message_type": 749,
  "version": 1,
  "is_background": false
}
```

Variante 3:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 749,
      "server_sync_instant_paywalls": {
        "cached_paywalls": [
          {
            "product_type": 13,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          },
          {
            "product_type": 1,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          },
          {
            "product_type": 66,
            "request_mode": 1,
            "cached_instant_paywall_identifier": "<REDACTED>"
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 749,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerSyncInstantPaywalls` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `cached_paywalls` | rep | message `ProductRequest` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 750,
 "version": 1,
 "message_id": 0,
 "object_type": 567,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_instant_paywall_list": {
    "$gpb": "badoo.bma.ClientInstantPaywallList",
    "paywalls": [
     {
      "$gpb": "badoo.bma.ClientInstantPaywall",
      "product_type": 1,
      "cache_action": 0,
      "paywall_data": {
       "$gpb": "badoo.bma.FeatureProductList",
       "feature": 0,
       "products": [
        {
         "$gpb": "badoo.bma.Product",
         "uid": "<USER_ID>",
         "providers": ["…"],
         "options": ["…"],
         "value": 0
        }
       ],
       "provider_name": [
        {
         "$gpb": "badoo.bma.ProviderName",
         "provider": 0,
         "provider_name": "<str>",
         "default_product_uid": "<str>",
         "show_disclaimer": false,
         "show_top_up": false,
         "provider_id": 0,
         "image": "<str>",
         "image_inactive": "<str>",
         "tnc_expanded": false,
         "start_transaction_to_display_wizard": true,
         "priority": 0,
         "integration": {
          "…": "(5 chaves omitidas)"
         },
         "prefilled_billing_info": {
          "…": "(8 chaves omitidas)"
         },
         "supported_networks": ["…"],
         "supported_auth_methods": ["…"]
        }
       ],
       "service_title": "<str>",
       "service_action": "<str>",
       "provider_selection_title": "<str>",
       "product_selection_title": "<str>",
       "product_type": 1,
       "saved_payment_available": false,
       "default_provider_id": 0,
       "available_products": [0],
       "view_mode": 0,
       "identifier": "<str>",
       "promoted_price_text": "<str>",
       "promoted_price_shorten_text": "<str>",
       "auto_top_up_text": "<str>"
      },
      "request_mode": 1
     }
    ]
   },
   "message_type": 750
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
