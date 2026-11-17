# SERVER_GET_ENCOUNTERS

**Status:** observado em tráfego (3 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_ENCOUNTERS` |
| `message_type` (request) | **81** (header `X-Message-type: 81`) |
| campo no `body[0]` | `server_get_encounters` |
| tipo protobuf do request | `badoo.bma.ServerGetEncounters` |
| `message_type` da resposta (envelope) | 6004 (`CLIENT_RESPONSE`) |
| corpos (`body[].message_type`) na resposta | 84 `CLIENT_ENCOUNTERS`, 158 `CLIENT_NOTIFICATION`, 486 `CLIENT_FLOATING_BUTTON_CONFIG` |
| páginas / ações que disparam | `/encounters` (carga inicial da fila de cartas). Novo lote quando a fila acaba (inferido). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Busca a fila de perfis do **Encontros** (swipe). Pede `number: 20` perfis com projeção grande (38 ids), interesses (`request_interests.limit:500`), álbuns (tipos 7, 2 e 12/provider 12) e `quick_chat_request`.

Resposta: `CLIENT_RESPONSE` (6004) com `CLIENT_FLOATING_BUTTON_CONFIG` (486) e `CLIENT_ENCOUNTERS` (84). `client_encounters.results[]` é uma lista de `SearchResult` com `user` (`User`) e `has_user_voted`. Também vêm `quota.yes_votes_quota` (likes restantes), `user_substitutes[]` (cartas promocionais na fila) e `search_context`/`offset`.

**Só carregar a fila não vota.** O voto é `SERVER_ENCOUNTERS_VOTE` (80), um comando separado. Não executei (veja `SERVER_ENCOUNTERS_VOTE.md`).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 81,
      "server_get_encounters": {
        "$gpb": "badoo.bma.ServerGetEncounters",
        "last_person_id": "<USER_ID>",
        "context": 1,
        "number": 20,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [210, 370, 660, 732, 670, 431, 93, 541, 220, 230, 420, 410, 250, 610, 580, 290, 304, 550, 200, 330, 331, 310, 50, 490, 470, 750, 460, 560, 291, 100, 360, 492, 1110, 494, 1424, 662, 730, 1457],
          "request_interests": {
            "$gpb": "badoo.bma.ServerInterestsGet",
            "limit": 500
          },
          "request_albums": [
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 7
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 2
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 12,
              "external_provider": 12,
              "offset": 0,
              "count": 24
            }
          ],
          "quick_chat_request": {
            "$gpb": "badoo.bma.QuickChatRequest",
            "message_count": 0
          }
        }
      }
    }
  ],
  "message_id": 1,
  "message_type": 81,
  "version": 1,
  "is_background": false
}
```

## Campos do request (observado/inferido)

| campo | observado | significado |
|---|---|---|
| `number` | 20 | tamanho do lote |
| `last_person_id` | `""` na primeira página | cursor: id do último perfil visto (inferido) |
| `context` | 1 | `ClientSource` = encounters |
| `user_field_filter.projection` | 38 ids (preset `getEncountersFilter` em `8556.*.js`; mais `1488` sob uma flag) | campos do perfil |
| `user_field_filter.request_albums` | `[{album_type:7},{album_type:2},{album_type:12,external_provider:12,offset:0,count:24}]` | álbuns |
| `user_field_filter.quick_chat_request.message_count` | 0 | prévia de quick chat |
| `encounters_queue_state[]` | — (no JS: `setEncountersQueueState`) | estado da fila do cliente |

### Schema completo de `ServerGetEncounters` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `number` | req | int32 | sim |
| `last_person_id` | opt | string | sim |
| `requested_person_ids` | rep | string |  |
| `context` | opt | enum `ClientSource` | sim |
| `user_field_filter` | opt | message `UserFieldFilter` | sim |
| `return_old_search_result_along_with_user` | opt | bool |  |
| `requested_substitute_ids` | rep | string |  |
| `exclude_user_ids` | rep | string |  |
| `encounters_queue_state` | rep | message `EncountersQueueStateItem` |  |
| `share_token` | opt | string |  |
| `feed_id` | opt | string |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 6004,
 "version": 1,
 "message_id": 0,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_floating_button_config": {
    "$gpb": "badoo.bma.ClientFloatingButtonConfig",
    "type": 3
   },
   "message_type": 486,
   "client_encounters": {
    "$gpb": "badoo.bma.ClientEncounters",
    "results": [
     {
      "$gpb": "badoo.bma.SearchResult",
      "has_user_voted": false,
      "user": {
       "$gpb": "badoo.bma.User",
       "user_id": "<USER_ID>",
       "projection": [0],
       "client_source": 1,
       "access_level": 10,
       "city": {
        "$gpb": "badoo.bma.City",
        "id": 0,
        "name": "<str>"
       },
       "verified_information": {
        "$gpb": "badoo.bma.ClientUserVerifiedGet",
        "display_message": "<str>",
        "methods": [
         {
          "…": "(9 chaves omitidas)"
         }
        ]
       },
       "name": "<str>",
       "age": 0,
       "dob": "<str>",
       "gender": 2,
       "is_deleted": false,
       "is_verified": true,
       "verification_status": 4,
       "photo_count": 0,
       "online_status": 1,
       "online_status_text": "<str>",
       "albums": [
        {
         "$gpb": "badoo.bma.Album",
         "uid": "<USER_ID>",
         "name": "<str>",
         "owner_id": "<USER_ID>",
         "accessable": true,
         "adult": false,
         "count_of_photos": 0,
         "photos": ["…"],
         "album_type": 7
        }
       ],
       "interests": [
        {
         "$gpb": "badoo.bma.Interest",
         "interest_id": 0,
         "name": "<str>",
         "group_id": 0,
         "emoji": "<str>",
         "hp_element_id": 0
        }
       ],
       "profile_fields": [
        {
         "$gpb": "badoo.bma.ProfileField",
         "id": "<str>",
         "type": 1,
         "name": "<str>",
         "display_value": "<str>",
         "value": "<str>",
         "hp_element": 0,
         "value_list": ["…"],
         "other_display_value": "<str>",
         "icon_url": "<str>",
         "is_featured": false,
         "lifestyle_badge_type": 0,
         "is_weekly_question": false
        }
       ],
       "displayed_about_me": ["<str>"],
       "tiw_idea": {
        "$gpb": "badoo.bma.TiwIdea",
        "tiw_phrase_id": 0,
        "tiw_phrase": "<str>",
        "tiw_description": "<str>",
        "icon_url": "<str>",
        "type": 2
       },
       "my_vote": 1,
       "their_vote": 1,
       "is_match": false,
       "is_favourite": false,
       "allow_chat": false,
       "allow_chat_from_match_screen": true,
       "allow_voting": true,
       "allow_smile": true,
       "allow_crush": true,
       "received_gifts": {
        "$gpb": "badoo.bma.ReceivedGifts",
        "suggested_gift": {
         "$gpb": "badoo.bma.GiftProduct",
         "product_id": 0,
         "thumb_url": "<str>",
         "large_url": "<str>"
        }
       },
       "sections": [
        {
         "$gpb": "badoo.bma.UserSection",
         "type": 19,
         "photo_id": ["…"],
         "show_photo_in_original_size": false,
         "field_id": "<str>",
         "footlines": ["…"]
        }
       ],
       "system_badges": [
        {
         "$gpb": "badoo.bma.UserSystemBadge",
         "type": 5,
         "name": "<str>"
        }
       ],
       "last_riseup_time_message": "<str>",
       "allow_spark": false,
       "type": 3
      }
     }
    ],
    "search_context": 1,
    "offset": 0,
    "quota": {
     "$gpb": "badoo.bma.VotingQuota",
     "yes_votes_quota": 0
    },
    "user_substitutes": [
     {
      "$gpb": "badoo.bma.UserSubstitute",
      "id": "<str>",
      "type": 5,
      "display_strategy": 4,
      "promos": [
       {
        "$gpb": "badoo.bma.PromoBlock",
        "image_id": ["<str>"],
        "id": "<str>",
        "promo_block_type": 193,
        "promo_block_position": 21,
        "buttons": [
         {
          "…": "(5 chaves omitidas)"
         }
        ],
        "stats_required": [0],
        "disable_gradient": true,
        "variant_id": "<str>"
       }
      ],
      "settings": {
       "$gpb": "badoo.bma.UserSubstituteSettings",
       "min_images_preload_number": 0
      }
     }
    ]
   },
   "client_notification": {
    "$gpb": "badoo.bma.ClientNotification",
    "id": "<str>",
    "action": 1,
    "type": 96,
    "blocking": false,
    "tooltip_config": {
     "$gpb": "badoo.bma.TooltipConfig",
     "context": 127,
     "tooltips": [
      {
       "$gpb": "badoo.bma.Tooltip",
       "type": 8,
       "buttons": [
        {
         "$gpb": "badoo.bma.CallToAction",
         "action": 77,
         "type": 15
        }
       ]
      }
     ]
    }
   }
  }
 ],
 "responses_count": 5
}
```

## Paginação e quota (observado na sessão 2, 2026-11-13, fora do navegador, sem votar)

- `number:5`, sem `last_person_id` → 5 perfis, `offset:0`, `search_context:1`, `has_user_voted:false` em todos, `quota.yes_votes_quota:50`.
- Mesma chamada com `last_person_id` = id do **último** perfil da página anterior → 5 perfis **todos diferentes** (sem sobreposição). `last_person_id` funciona como cursor.
- Com `offset:5` → `offset:5` é ecoado, mas a lista teve 1 perfil em comum com a página 1. **Inferido:** `offset` não é o cursor principal da fila.
- Buscar a fila várias vezes **sem votar** devolve subconjuntos sobrepostos do mesmo grupo de perfis (ordem embaralhada). Buscar não consome a fila.
- Testes de projeção isolada (`number:3`, 1 id por chamada) para 431, 410, 541, 545, 460, 470, 1457, 1488, 320, 432, 920, 1120, 1434–1436: nenhum campo voltou para os perfis da fila. A busca de projeções pendentes não avançou por aqui.

## Cota de likes: o campo sumiu (2026-11-14, observado)

Com a conta grátis, `client_encounters` voltou só com `$gpb`, `offset`, `results` e `search_context`, **sem `quota`**. Testei com o request do backend e com um mínimo (`number:3`, projeção `[200]`), antes e depois de um like aceito. `SERVER_GET_COMMON_SETTINGS` (398) também não trouxe `voting_quota`, nem a resposta do voto (`vote_response_type:1, match_mode:0, accent_color:0`). **Inferido:** o servidor omite o campo (pode ser cota cheia/indefinida); a cota esgotada continua chegando como `vote_response_type:5` com `required_action` 4/9. O backend agora conta os likes do dia por conta própria (`GET /api/v1/likes-quota`, `features/likes.py`).

## Cota de likes (sessão 4, observado)

Toda resposta traz `quota {"$gpb":"badoo.bma.VotingQuota","yes_votes_quota":N}`, além de `offset`, `search_context` e `results[]` (cada um com `user` e `has_user_voted`). Com `number:3` e uma projeção mínima, é um jeito barato de consultar a cota restante sem votar. Observado: `49` depois de 1 like na sessão 3.
