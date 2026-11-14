# SERVER_GET_PAYMENT_SETTINGS

**Status:** observado em tráfego (1 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_PAYMENT_SETTINGS` |
| `message_type` (request) | **182** (header `X-Message-type: 182`) |
| campo no `body[0]` | — (body só com `message_type`) |
| tipo protobuf do request | — |
| `message_type` da resposta (envelope) | 183 (`CLIENT_PAYMENT_SETTINGS`) |
| corpos (`body[].message_type`) na resposta | 183 `CLIENT_PAYMENT_SETTINGS` |
| páginas / ações que disparam | `/settings-payments`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê as configurações de pagamento da conta (assinaturas, meios salvos). O body vai sem campo. Resposta: `CLIENT_PAYMENT_SETTINGS` (183). Contém dados de cobrança da conta; os exemplos aqui são só estrutura.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 182
    }
  ],
  "message_id": 1,
  "message_type": 182,
  "version": 1,
  "is_background": false
}
```

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 183,
 "version": 1,
 "message_id": 0,
 "object_type": 111,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "payment_settings": {
    "$gpb": "badoo.bma.PaymentSettings",
    "credit_balance": "<str>",
    "auto_topup": false,
    "has_stored": false,
    "has_spp": false,
    "settings_description": "<str>",
    "promo_credits": "<str>",
    "promo_has_auto_topup": "<str>",
    "promo_no_stored_card": "<str>",
    "credits_terms": "<str>",
    "promo_has_no_auto_topup": "<str>",
    "subscription_info": "<str>",
    "promo_switch_has_auto_topup": "<str>",
    "promo_switch_has_no_auto_topup": "<str>",
    "is_spp_cancelable": false,
    "subscriptions": [
     {
      "$gpb": "badoo.bma.SubscriptionInfo",
      "type": 1,
      "is_enabled": false,
      "is_cancellable": false,
      "info": "<str>",
      "name": "<str>",
      "terms_name": "<str>"
     }
    ],
    "menu_title": "<str>"
   },
   "message_type": 183
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
