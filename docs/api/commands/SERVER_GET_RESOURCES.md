# SERVER_GET_RESOURCES

**Status:** observado em tráfego (3 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_RESOURCES` |
| `message_type` (request) | **667** (header `X-Message-type: 667`) |
| campo no `body[0]` | `server_get_resources` |
| tipo protobuf do request | `badoo.bma.ServerGetResources` |
| `message_type` da resposta (envelope) | 668 (`CLIENT_RESOURCES`) |
| corpos (`body[].message_type`) na resposta | 668 `CLIENT_RESOURCES` |
| páginas / ações que disparam | `/encounters`, `/credits`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Busca recursos estáticos remotos (`requests[] {resource_type}`). Só observado `resource_type: 25`. Resposta: `CLIENT_RESOURCES` (668).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 667,
      "server_get_resources": {
        "requests": [
          {
            "resource_type": 25
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 667,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerGetResources` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `requests` | rep | message `ResourceRequest` | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 668,
 "version": 1,
 "message_id": 0,
 "object_type": 491,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_resources": {
    "$gpb": "badoo.bma.ClientResources",
    "resources": [
     {
      "$gpb": "badoo.bma.Resource",
      "resource_type": 25,
      "reference": {
       "$gpb": "badoo.bma.ResourceReference"
      },
      "payload_key": "<str>",
      "payload": {
       "$gpb": "badoo.bma.ResourcePayload",
       "paid_subscription_features": [
        {
         "$gpb": "badoo.bma.PaidSubscriptionFeature",
         "name": "<str>",
         "available_for": ["…"],
         "badge_type": 37,
         "image": {
          "…": "(2 chaves omitidas)"
         }
        }
       ]
      }
     }
    ]
   },
   "message_type": 668
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
