# SERVER_CHAT_MESSAGE_READ

**Status:** **observado** (sessão 4, 2026-11-13: 1 chamada numa conversa em que a mensagem recebida já estava lida).

## Resultado real (sessão 4)

Request: `chat_message_read {user_id: <user_id da outra pessoa>, read_timestamp: <date_created da última mensagem recebida>}`. Resposta: envelope **387** `CLIENT_ACKNOWLEDGE_COMMAND`, sem corpo. É só um ACK, sem confirmar o estado. O efeito visível para a outra pessoa (o `read:true` na mensagem dela) não foi medido, porque a mensagem já estava lida.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_CHAT_MESSAGE_READ` |
| `message_type` (request) | **555** |
| campo no `body[0]` | `chat_message_read` |
| tipo protobuf do request | `badoo.bma.ChatMessageRead` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Chat |
| onde está no JS | `8819.*.js`, `Chat.sendReadTimestamp`: `fetch_(555,387,new ChatMessageRead().setUserId(e).setReadTimestamp(t.readMessagesTimestamp))` |
| efeito colateral | **Visível para terceiros** ("lido"). |

## O que faz

Recibo de leitura: marca como lidas as mensagens de uma conversa até um timestamp. O front chama com throttle de 500 ms ao exibir mensagens. Existe também o legado `SERVER_CHAT_MESSAGES_READ` (118, `p_string`), sem uso encontrado no bundle.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 555,
      "chat_message_read": {
        "$gpb": "badoo.bma.ChatMessageRead",
        "user_id": "<USER_ID>",
        "read_timestamp": 0
      }
    }
  ],
  "message_id": 15,
  "message_type": 555,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ChatMessageRead` (bundle)

| campo | label | tipo | |
|---|---|---|
| `user_id` | opt | string |
| `read_timestamp` | opt | int64 |
| `conversation_id` | opt | string |
| `last_seen_message_id` | opt | string |
| `conversation_type` | opt | enum `ConversationType` |  |
