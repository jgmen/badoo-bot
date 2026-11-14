# SERVER_NOTIFICATION_CONFIRMATION

**Status:** observado em tráfego (11 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_NOTIFICATION_CONFIRMATION` |
| `message_type` (request) | **159** (header `X-Message-type: 159`) |
| campo no `body[0]` | `p_string` |
| tipo protobuf do request | `badoo.bma.String` |
| `message_type` da resposta (envelope) | 387 (`CLIENT_ACKNOWLEDGE_COMMAND`) |
| corpos (`body[].message_type`) na resposta | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| páginas / ações que disparam | `/encounters`, `/people-nearby`: disparado automaticamente ao exibir tooltips. |
| efeito colateral | marca uma notificação/tooltip como vista (estado da própria conta; disparado pelo front sem clique) |

## O que faz

Confirma que uma notificação ou tooltip foi exibida. O body usa `p_string {value}`, com valores observados `tooltip/2` e `tooltip/127` (`tooltip/<context>`). Resposta: `CLIENT_ACKNOWLEDGE_COMMAND` (387).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 159,
      "p_string": {
        "value": "tooltip/2"
      }
    }
  ],
  "message_id": 1,
  "message_type": 159,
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
      "message_type": 159,
      "p_string": {
        "value": "tooltip/127"
      }
    }
  ],
  "message_id": 1,
  "message_type": 159,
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
      "message_type": 159,
      "p_string": {
        "value": "fte_popularity_tooltip"
      }
    }
  ],
  "message_id": 1,
  "message_type": 159,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `String` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `value` | opt | string | sim |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 387,
 "version": 1,
 "message_id": 0,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "message_type": 387
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
