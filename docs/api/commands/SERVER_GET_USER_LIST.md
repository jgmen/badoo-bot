# SERVER_GET_USER_LIST

**Status:** observado em tráfego (17 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_USER_LIST` |
| `message_type` (request) | **245** (header `X-Message-type: 245`) |
| campo no `body[0]` | `server_get_user_list` |
| tipo protobuf do request | `badoo.bma.ServerGetUserList` |
| `message_type` da resposta (envelope) | 246 (`CLIENT_USER_LIST`), 6004 (`CLIENT_RESPONSE`) |
| corpos (`body[].message_type`) na resposta | 158 `CLIENT_NOTIFICATION`, 246 `CLIENT_USER_LIST` |
| páginas / ações que disparam | `/connections` (folders 49 e 56); `/people-nearby` (folder 10, paginação por `offset` ao rolar); `/liked-you` (folder 6, antes de redirecionar para encounters quando a conta não é premium); `/settings` e `/settings-blocked-users` (folder 9) |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

O comando central de **listas de pessoas** (pastas/"folders"). O `folder_id` escolhe a lista. O `user_field_filter.projection` escolhe quais campos de cada usuário voltam (veja a tabela em `../enums.md#projection-userfield`).

Variações observadas:

| página | `folder_id` | `source` | `preferred_count` | paginação | projeção |
|---|---|---|---|---|---|
| `/connections`, barra de matches no topo | **49** | 127 | 50 | `section_requests:[{section_type:1}]` + `direction:1`. O JS passa `page_token` dentro do `section_request` na próxima página | `[280,200,583,580,340,230,810,830]` |
| `/connections`, lista de conversas e atividade | **56** (`MESSAGES_AND_ACTIVITY`) | 127 | 36 | `direction:1` + `page_token` (próxima página); atualização incremental: `direction:2`, `sync_token`, `include_transient:false` (código JS) | 27 ids |
| `/people-nearby` | **10** (`PEOPLE_NEARBY`) | 117 | 90 | `offset` 0, 90, 180… (observado ao rolar); `promo_block_request_params[].shown_promo_blocks` acumula os promos já mostrados | 18 ids + `profile_photo_request.return_large_url` |
| `/liked-you` | **6** (`WANT_TO_MEET_YOU`) | 3 | 20 | `offset` | 10 ids + `system_badges:[6]` + `request_albums` |
| `/settings`, `/settings-blocked-users` | **9** (`BLOCKED`) | 0 / 24 | 20 / 40 | — | 18 ids |

A resposta `CLIENT_USER_LIST` (246) traz `section[]`. Cada seção tem `section_id`, `section_type`, `total_count`, `last_block` (true = não há mais páginas), `users[]` (`badoo.bma.User`), `sync_token` e às vezes `allowed_actions`. Quando o servidor junta outros corpos (por exemplo `CLIENT_NOTIFICATION` 158), o envelope vira `CLIENT_RESPONSE` (6004).

**Observado:** repetir esta chamada fora do navegador com `requests` funciona (veja `../x-pingback.md`).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 49,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [280, 200, 583, 580, 340, 230, 810, 830]
        },
        "source": 127,
        "preferred_count": 50,
        "section_requests": [
          {
            "$gpb": "badoo.bma.ListSectionRequest",
            "section_type": 1
          }
        ],
        "direction": 1
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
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
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 56,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [200, 230, 700, 340, 650, 640, 280, 583, 580, 250, 610, 560, 611, 759, 630, 270, 330, 871, 920, 820, 830, 1120, 1423, 1436, 643, 1435, 1434]
        },
        "source": 127,
        "preferred_count": 36,
        "direction": 1,
        "promo_block_request_params": [
          {
            "$gpb": "badoo.bma.PromoBlockRequestParams",
            "position": 1,
            "count": 2
          },
          {
            "$gpb": "badoo.bma.PromoBlockRequestParams",
            "position": 8,
            "count": 1
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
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
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 6,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "profile_photo_request": {
            "$gpb": "badoo.bma.PhotoRequest",
            "return_large_url": true
          },
          "projection": [200, 210, 340, 871, 560, 370, 730, 662, 330, 290],
          "system_badges": [6],
          "request_albums": [
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 2
            }
          ]
        },
        "source": 3,
        "preferred_count": 20,
        "offset": 0
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
  "version": 1,
  "is_background": false
}
```

Variante 4:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 10,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "profile_photo_request": {
            "$gpb": "badoo.bma.PhotoRequest",
            "return_large_url": true
          },
          "projection": [700, 210, 230, 432, 545, 250, 790, 270, 580, 280, 290, 600, 200, 330, 340, 291, 494, 360]
        },
        "source": 117,
        "preferred_count": 90,
        "offset": 0,
        "promo_block_request_params": [
          {
            "$gpb": "badoo.bma.PromoBlockRequestParams",
            "position": 1,
            "count": 3
          }
        ]
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
  "version": 1,
  "is_background": false
}
```

Variante 5:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 9,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "profile_photo_request": {
            "$gpb": "badoo.bma.PhotoRequest",
            "return_large_url": true
          },
          "projection": [700, 210, 230, 432, 545, 250, 790, 270, 580, 280, 290, 600, 200, 330, 340, 291, 494, 360]
        },
        "source": 0,
        "preferred_count": 20
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
  "version": 1,
  "is_background": false
}
```

Variante 6:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 245,
      "server_get_user_list": {
        "$gpb": "badoo.bma.ServerGetUserList",
        "folder_id": 9,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "profile_photo_request": {
            "$gpb": "badoo.bma.PhotoRequest",
            "return_large_url": true
          },
          "projection": [700, 210, 230, 432, 545, 250, 790, 270, 580, 280, 290, 600, 200, 330, 340, 291, 494, 360]
        },
        "source": 24,
        "preferred_count": 40
      }
    }
  ],
  "message_id": 1,
  "message_type": 245,
  "version": 1,
  "is_background": false
}
```

_(+2 variantes com diferenças pequenas, como `message_id` e listas de ids)_

## Campos do request (observado/inferido)

| campo | observado | significado / confiança |
|---|---|---|
| `folder_id` | 6, 9, 10, 49, 56 | qual lista (veja `../enums.md#folder_id`). Alta |
| `source` | 0, 3, 24, 117, 127 | `ClientSource`, a tela que pediu. Média |
| `preferred_count` | 20, 36, 40, 50, 90 | tamanho da página desejado. Alta |
| `offset` | 0, 90, 180 | paginação por deslocamento (people-nearby). Alta |
| `direction` | 1 (2 no código de sync) | `TraversalDirection`: 1 = carga inicial/próxima página; 2 = buscar novidades a partir do `sync_token` (inferido do JS). Média |
| `section_requests[]` | `[{section_type:1}]` | pede uma seção específica (folder 49). Média |
| `promo_block_request_params[]` | `{position, count, shown_promo_blocks[]}` | quantos banners promocionais intercalar e em que posição. Alta |
| `user_field_filter.profile_photo_request.return_large_url` | true | pede a URL grande da foto. Alta |
| `user_field_filter.system_badges` | `[6]` | badges de sistema a incluir. Baixa |
| `user_field_filter.request_albums[]` | `{album_type:2}` | pede álbuns junto. Média |
| `page_token` / `sync_token` | — (só no JS) | paginação por cursor nas folders 49/56. Média |

### Schema completo de `ServerGetUserList` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `folder_id` | req | enum `FolderTypes` | sim |
| `section_id` | opt | string |  |
| `offset` | opt | int32 | sim |
| `preferred_count` | opt | int32 | sim |
| `version` | opt | string |  |
| `filter` | rep | enum `UserListFilter` |  |
| `search_string` | opt | string |  |
| `section_user_preview_image_size` | opt | message `PhotoSize` |  |
| `user_field_filter` | opt | message `UserFieldFilter` | sim |
| `showed_promo_blocks` | rep | enum `PromoBlockType` |  |
| `source` | opt | enum `ClientSource` | sim |
| `force_deprecated_section_user` | opt | bool |  |
| `update_timestamp` | opt | int64 |  |
| `direction` | opt | enum `TraversalDirection` (default 1) | sim |
| `promo_block_request_params` | rep | message `PromoBlockRequestParams` | sim |
| `verification_method` | opt | message `VerificationAccessObject` |  |
| `last_user_id` | opt | string |  |
| `is_for_tabbed_ui` | opt | bool |  |
| `section_requests` | rep | message `ListSectionRequest` | sim |
| `user_id` | opt | string |  |
| `update_user_ids` | rep | string |  |
| `include_transient` | opt | bool |  |
| `filter_match_mode` | rep | enum `GameMode` |  |
| `background_update` | opt | bool |  |
| `sort_timestamp` | opt | int64 |  |
| `stream_id` | opt | string |  |
| `page_token` | opt | string |  |
| `sync_token` | opt | string |  |
| `search_settings` | opt | message `SearchSettingsValues` |  |
| `conversation_id` | opt | string |  |
| `sync_triggers` | rep | message `FolderSyncTrigger` |  |
| `request_number` | opt | int32 |  |
| `include_collections` | opt | bool |  |
| `sort_option` | opt | enum `FolderSortOptionType` |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 246,
 "version": 1,
 "message_id": 0,
 "object_type": 135,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_user_list": {
    "$gpb": "badoo.bma.ClientUserList",
    "section": [
     {
      "$gpb": "badoo.bma.ListSection",
      "section_id": "<str>",
      "name": "<str>",
      "total_count": 0,
      "last_block": true,
      "section_type": 1,
      "users": [
       {
        "$gpb": "badoo.bma.User",
        "user_id": "<USER_ID>",
        "projection": [0],
        "client_source": 127,
        "access_level": 10,
        "name": "<str>",
        "gender": 2,
        "is_unread": false,
        "profile_photo": {
         "$gpb": "badoo.bma.Photo",
         "id": "<str>",
         "preview_url": "<str>",
         "large_url": "<str>",
         "large_photo_size": {
          "…": "(3 chaves omitidas)"
         },
         "preview_url_expiration_ts": 0,
         "large_url_expiration_ts": 0
        },
        "is_match": true,
        "is_crush": false,
        "is_removed": false,
        "sort_timestamp": 0,
        "is_deleted": false,
        "is_invisible": false,
        "online_status": 1,
        "their_vote": 2,
        "is_favourite": false,
        "favourited_you": false,
        "is_conversation": false,
        "unread_messages_count": 0,
        "allow_add_to_favourites": true,
        "display_message": "<str>",
        "is_visitor": false,
        "update_timestamp": 0,
        "origin_folder": 41,
        "connection_status_indicator": 2,
        "last_message_status": 0,
        "age": 0,
        "is_verified": true,
        "verification_status": 4,
        "is_blocked": false,
        "is_highlighted": false
       }
      ],
      "sync_token": "<str>",
      "allowed_actions": [0]
     }
    ],
    "total_sections": 0,
    "total_count": 0,
    "promo_banners": [
     {
      "$gpb": "badoo.bma.PromoBlock",
      "mssg": "<str>",
      "ok_payment_product_type": 6,
      "promo_block_type": 326,
      "promo_block_position": 4,
      "buttons": [
       {
        "$gpb": "badoo.bma.CallToAction",
        "redirect_page": {
         "$gpb": "badoo.bma.RedirectPage",
         "redirect_page": 0,
         "promo_block_type": 326
        },
        "text": "<str>",
        "action": 9,
        "type": 1
       }
      ],
      "context": 227,
      "stats_variation_id": 0,
      "header": "<str>",
      "sort_timestamp": 0,
      "unread_events_indicator": {
       "$gpb": "badoo.bma.UnreadEventsIndicator",
       "type": 1
      },
      "action": "<str>",
      "ok_action": 0,
      "other_text": "<str>",
      "credits_cost": "<str>",
      "unique_id": "<str>",
      "stats_required": [0],
      "actions_changing_visibility": [0],
      "pictures": [
       {
        "$gpb": "badoo.bma.ApplicationFeaturePicture",
        "display_images": "<str>",
        "significance": 0,
        "badge_type": 7,
        "photo_id": "<str>"
       }
      ],
      "payment_amount": 0,
      "extra_texts": [
       {
        "$gpb": "badoo.bma.PromoBlockText",
        "type": 31,
        "text": "<str>"
       }
      ]
     }
    ],
    "filters_config": {
     "$gpb": "badoo.bma.CombinedFolderFiltersConfig",
     "filters": [
      {
       "$gpb": "badoo.bma.CombinedFolderFilter",
       "folder": 49,
       "filter": 0,
       "counter": 0,
       "id": 0,
       "name": "<str>",
       "type": 2
      }
     ],
     "current_filter": 0,
     "auto_open": true,
     "send_stats": true
    },
    "sync_token": "<str>",
    "delay_sec": 0,
    "title": "<str>"
   },
   "message_type": 246,
   "client_notification": {
    "$gpb": "badoo.bma.ClientNotification",
    "id": "<str>",
    "action": 1,
    "type": 96,
    "blocking": false,
    "tooltip_config": {
     "$gpb": "badoo.bma.TooltipConfig",
     "context": 2,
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
       ],
       "stats_only": true
      }
     ]
    }
   }
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```

## Campos da resposta (observado/inferido)

| campo | significado |
|---|---|
| `section[].users[].user_id` | id do outro usuário (string opaca) |
| `section[].users[].projection` | eco dos ids pedidos |
| `section[].last_block` | `true` = última página |
| `section[].sync_token` | cursor para atualizações incrementais (`direction:2`) |
| `total_count` | total de itens na pasta (people-nearby devolve 90 por página com `last_block:false`) |
| `promo_banners[]` | banners/paywalls (`PromoBlock`) intercalados |
| `filters_config` | filtros disponíveis na UI (`CombinedFolderFiltersConfig`) |
| `users[].origin_folder` | folder de origem do item na lista combinada 56 (visto 41; significado não confirmado) |
| `users[].their_vote` | voto da outra pessoa em você (2 = sim) |
| `users[].connection_status_indicator` | indicador de "sua vez" etc. (enum `ConnectionStatusIndicator`, valores não mapeados) |

## Paginação (observado na sessão 2, 2026-11-13, fora do navegador)

Testes com `preferred_count` pequeno (2 ou 5) e projeção mínima `[230,830]`, 4 s entre chamadas. Ids comparados só por hash.

### Folder 56 (conversas + atividade)

1. Primeira página (`direction:1`, sem token) → `client_user_list.page_token` (≈470 chars) e `client_user_list.sync_token` (≈300 chars) **no nível de cima** da resposta, `section[0].last_block:false`, `delay_sec:1`.
2. Próxima página: mandar `page_token` **no nível de cima** do request (`server_get_user_list.page_token`), mesmos `folder_id`/`preferred_count`/`direction:1`. Resultado: 2 usuários novos, sem sobreposição com a página 1, e um `page_token` novo.
3. Atualização incremental: `direction:2` + `sync_token` (do passo 1) + `include_transient:false`. Volta só o que mudou desde o token (1 usuário no teste), com `update_timestamp`, `last_user_id`, `sync_token` novo, `section[0].last_block:true` e `delay_sec:10`.

```json
{"folder_id":56,"source":127,"preferred_count":36,"direction":1,"page_token":"<PAGE_TOKEN>","user_field_filter":{"projection":[...]}}
{"folder_id":56,"source":127,"preferred_count":36,"direction":2,"sync_token":"<SYNC_TOKEN>","include_transient":false,"user_field_filter":{"projection":[...]}}
```

### Folder 49 (barra de matches)

- Os tokens vêm **dentro da seção**: `section[0].page_token` e `section[0].sync_token`. O campo `ListSection.page_token` não existe no schema do cliente (servidor mais novo que o bundle).
- Próxima página: `section_requests:[{"section_type":1,"page_token":"<PAGE_TOKEN>"}]`, igual ao front (`connections.*.js`: `sectionRequests:[{type:1, pageToken:C.current}]`). Funcionou: veio uma página nova com outro `page_token`. **Um** dos 2 ids repetiu da página anterior, então o cursor parece inclusivo ou baseado em `sort_timestamp` (inf).
- `offset` (no topo ou em `section_requests[]`) é **ignorado** nesta folder: volta sempre a primeira página.
- `section[0].total_count` = tamanho da página entregue, não o total da lista.

### Folder 10 (pessoas por perto)

- Paginação por `offset`. `total_count` só repete o tamanho da página.
- `offset` 0, 90, 500, 2000 e 10000 → `last_block:false`, 5 usuários cada.
- `offset` 100000 → `last_block:**true**`, mas **ainda vieram 5 usuários**. **Inferido:** não existe "fim" real da lista. O servidor tem um teto e preenche com perfis mais distantes ou repetidos. Não busquei o ponto exato da virada para não gerar volume.

### Formato dos tokens

Veja [`../enums.md#tokens`](../enums.md#tokens): `base64url(0x01 + JSON)` com `token_type` 1 (página) ou 2 (sync).

## Projeções testadas nesta lista (sessão 2)

Folder 10, `preferred_count:3`, um id por chamada: `420` → `interests[]` (mesmo sem `request_interests`); `370` + `request_albums:[{album_type:2}]` → `albums[]`. Estes ids voltaram **vazios** para os 3 perfis: 320, 410, 431, 432, 460, 470, 541, 545, 920, 1120, 1434, 1435, 1436, 1457, 1488. **Inferido:** o servidor omite campos falsos, zero ou ausentes. Ficar vazio não prova que o id é inválido.

## Folder 6 (`/liked-you`) — "quem te curtiu" sem premium {#folder-6-liked-you}

**Capturado na sessão atual** (conta grátis, `is_premium:false`) via `capture_browser_scenario` (REA/CDP) recarregando `/liked-you`. Request real:

```json
{"folder_id":6,"source":3,"preferred_count":20,"offset":0,
 "user_field_filter":{
   "projection":[200,210,340,871,560,370,730,662,330,290],
   "system_badges":[6],
   "request_albums":[{"album_type":2}],
   "profile_photo_request":{"return_large_url":true}}}
```

**Achado central: a folder 6 NÃO volta vazia.** O `CLIENT_USER_LIST` trouxe uma seção com `total_count` igual ao número real de likes e os `users[]` reais — mas com **gating de campos server-side por entitlement**. Mesmo pedindo a projection acima, o servidor:

| projection pedida | voltou? | observação |
|---|---|---|
| 200 `name` | **não** | nenhuma chave `name` no `User` |
| 210 `age` | **não** | — |
| 330 `online_status` | **não** | — |
| 290 `is_verified` | **não** | — |
| 871 `origin_folder` | **não** | — |
| 340 `profile_photo` | sim, mas **censurada** | `large_url` = `…badoocdn.com/p<N>/hidden?euri=…`. Baixa um JPEG de dimensões "reais", **mas degradado server-side**: a imagem é chapada em blocos de ~4px (resolução efetiva ~1/4, rosto borrado). O frontend borra ainda mais por cima. **Não é o rosto limpo.** O servidor não entrega a imagem original à conta grátis. |
| 370 `albums` | sim | fotos do álbum no mesmo caminho `/hidden?euri=…` (também censuradas); traz `face_top_left`/`face_bottom_right` e dimensões |
| 560 `their_vote` | sim | `2` (= like; ver `../enums.md` VoteResultType) |
| 730 `allow_smile` | sim | — |
| 662 `allow_chat_from_match_screen` | sim | — |

Também vieram, sem pedir: `user_id` (id **criptografado**, ~76 chars), `access_level` (valor `30`; enum de AccessLevel ainda não mapeado — não confundir com o `30=selfie` de outro enum), `client_source:3`, `system_badges:[{type:6, name:"🔥 …", accessibility_text:"Liked you"}]`, e **`profile_blocker_promo`** por usuário (`promo_block_type:7`, `ok_payment_product_type:1`) + `client_user_list.promo_banners` com CTA **"Reveal My Likes"** (o paywall).

**Vazamento de identidade:** o campo `name` do `User` é bloqueado, **mas o título do álbum vem em texto limpo** como `albums[].name = "Photos of <Primeiro nome>"`. Ou seja, o **primeiro nome** de cada pessoa que te curtiu escapa pelo nome do álbum.

### Conclusão: identidade + perfil textual vazam; a FOTO é censurada server-side

Censura **mista**, verificada empiricamente (correção de duas análises anteriores desta sessão: a 1ª disse "foto borrada e perfil bloqueado", a 2ª disse "foto real / paywall só client-side" — **ambas erradas**).

- **Texto do perfil (vaza):** com uma **projeção ampla** (ex. `[200,210,230,220,290,330,340,370,420,431,432,460,470,490,541,545,550,610,660,670,730,750,1110]` + `request_interests`), a folder 6 devolve `profile_fields` **quase completo** — localização, "about me", relationship, sexualidade, altura, fumo/bebida, educação, trabalho, religião, signo, pets, personalidade etc. — além de `gender`, `received_gifts`, `sections`. O **primeiro nome** vaza pelo título do álbum (`"Photos of <nome>"`). Então dá para montar quase o perfil textual inteiro de quem curtiu, sem premium.
- **Foto (censurada server-side):** a `large_url` baixa um JPEG **degradado pelo servidor** (resolução efetiva ~1/4, rosto borrado — medido pela perda de detalhe fino vs. a foto própria, que é nítida; e confirmado a olho). `/hidden?euri=…` é uma variante **menos** censurada que a do frontend, mas **ainda censurada**. A imagem limpa **não** é entregue à conta grátis. Este é o único enforcement realmente server-side.
- **Bloqueado:** `name` exato (só 1º nome via álbum), `dob`/idade (veio vazio), e a foto limpa.

**O que dá para obter sem premium:** contagem, primeiro nome, **perfil textual quase completo** (tags/`profile_fields`), `user_id`, `their_vote:2`, badge 🔥, e uma **foto borrada** (menos que o frontend). **O que NÃO dá:** o **rosto limpo** e a idade exata.

### Alavanca lateral: `SERVER_GET_USER` com o token do liker — bloqueada (e desnecessária)

O `user_id` criptografado alimentado em `SERVER_GET_USER` retorna `error_code 1000` (gate), e o id numérico cru retorna `-228` "User not found" (ver `SERVER_GET_USER.md`). Mas isso é **moot**: nome+foto já saem direto da folder 6.

### Como reproduzir

Script pronto: [`../scripts/liked_you.py`](../scripts/liked_you.py) (SÓ LEITURA). Pré-requisito: o Chromium do projeto logado e aberto com `--remote-debugging-port=9222` (ver `../scripts/capture_mwebapi.py` para o comando de launch).

```
python docs/api/scripts/liked_you.py                 # lista id/nome/URL de cada liker
python docs/api/scripts/liked_you.py --download /tmp/likers   # + baixa as fotos reais
```

Passos que o script automatiza:
1. **Cookie de sessão** — lido decifrado do Chromium via CDP (`Storage.getCookies` no WebSocket de `…/json/version`, com `suppress_origin=True`; o Chrome recusa o handshake se vier header `Origin`). Evita ter de decifrar o cookie store em disco (backend `portal`/gnome-keyring).
2. **Chamada** `SERVER_GET_USER_LIST` folder 6 com `X-Pingback` = `md5(body + SECRET)` (ver `../x-pingback.md`).
3. **Nome** = título do álbum (`"Photos of X"`); **id numérico** = decodificado do token (ver `../enums.md#user-id-token`); **foto** = `profile_photo.large_url`.
4. Com `--download`, baixa a `large_url` (`/hidden?euri=…`) — JPEG de dimensões reais mas **censurado server-side** (resolução efetiva ~1/4). **Atenção à métrica:** variância do Laplaciano NÃO serve para detectar essa censura (mosaico/compressão cria bordas que inflam a variância — errei por isso numa análise). Use **perda de detalhe fino**: reduzir por blocos de 4px e medir o resíduo; na foto própria o resíduo é alto (detalhe real), nas dos likers é ~0 (chapado = borrado).

Captura original do tráfego real (request+response decodificados) foi feita com `capture_browser_scenario` do REA (CDP), recarregando `/liked-you` com `environment.service_workers:"allow"`.

> Evidência capturada em `/tmp` (fora do repo; contém PII de terceiros — não comitar). Nenhuma ação de escrita foi executada: apenas recarga de página e leitura.
