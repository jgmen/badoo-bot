# SERVER_VISITING_SOURCE

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_VISITING_SOURCE` |
| `message_type` (request) | **150** |
| campo no `body[0]` | `profile_visiting_source` |
| tipo protobuf do request | `badoo.bma.ProfileVisitingSource` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Perfil de terceiros |
| onde está no JS | `1087.*.js`, `UserModel.sendVisiting`: `new ProfileVisitingSource().setPersonId(id)[.setVisitingSource(source)][.setSourceFolder(folder)][.setSectionId][.setPrefetched(fromCache)]` → `new Ay(150,t).request()` |
| efeito colateral | **Visível para terceiros** (aparece em "visitantes"). |

## O que faz

Registra **visita a perfil** quando o perfil veio do cache (sem `SERVER_GET_USER`). Quando o perfil é buscado na rede, o mesmo objeto `ProfileVisitingSource` vai dentro de `SERVER_GET_USER.visiting_source`. O JS só o inclui se `id !== meu_id`.

Daí vem a orientação: **chamar `SERVER_GET_USER` para outra pessoa com `visiting_source` registra visita** (inferido estaticamente). Sem `visiting_source`, ou com `is_prefetch:true`, não se sabe (pendência).

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 150,
      "profile_visiting_source": {
        "$gpb": "badoo.bma.ProfileVisitingSource",
        "person_id": "<USER_ID>",
        "visiting_source": 1,
        "source_folder": 0,
        "prefetched": true
      }
    }
  ],
  "message_id": 19,
  "message_type": 150,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ProfileVisitingSource` (bundle)

| campo | label | tipo | |
|---|---|---|
| `person_id` | req | string |
| `source_folder` | opt | enum `FolderTypes` |
| `section_id` | opt | string |
| `visiting_source` | opt | enum `ClientSource` |
| `notification_type` | opt | string |
| `prefetched` | opt | bool |
| `promo_block_type` | opt | enum `PromoBlockType` |
| `is_accidental` | opt | bool |
| `stat_user_source` | opt | enum `StatUserSource` |
| `stat_user_view` | opt | enum `StatUserView` |  |
