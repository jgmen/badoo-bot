# SERVER_GET_USER

**Status:** observado em tráfego (16 chamadas capturadas) **e, na sessão 3, executado para um terceiro** (match), fora do navegador.

## Perfil de terceiro (sessão 3, observado)

`SERVER_GET_USER` com o `user_id` de outra pessoa, `client_source:2`, **sem** `visiting_source`, com a projeção do `getProfileFilter` + `request_albums:[{album_type:2},{album_type:7}]` + `request_interests`, devolveu o perfil completo: `name`, `age`, `dob` (vazio), `gender`, `extended_gender`, `city {id,name}`, `country {id,name,iso_code,…}`, `displayed_about_me[]`, `profile_fields[]` (20 itens `{id,type,name,display_value,value}`: altura, signo, bebida etc.), `interests[]` (`{interest_id,name,group_id,emoji}`), `spoken_languages[]`, `is_verified`, `verification_status`, `verified_information.methods[]`, `online_status`, `photo_count`, `video_count`, `profile_photo`, `albums[]` (fotos com `preview_url`/`large_url`, `*_expiration_ts`, `large_photo_size` e `face_top_left`/`face_bottom_right`), `tiw_idea`, `received_gifts`, `sections[]` (layout da tela de perfil).

- As URLs das fotos expiram (`*_expiration_ts`, ~1 ano no teste).
- **Visita:** não foi possível verificar do lado do dono da conta se a chamada sem `visiting_source` registrou visita. Continua em aberto.
- Ids 320, 410, 431, 432, 460, 470, 541, 545, 920, 1120, 1434–1436, 1457, 1488 pedidos isoladamente para esse terceiro: **todos vazios** (campos não preenchidos nesse perfil).

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_USER` |
| `message_type` (request) | **403** (header `X-Message-type: 403`) |
| campo no `body[0]` | `server_get_user` |
| tipo protobuf do request | `badoo.bma.ServerGetUser` |
| `message_type` da resposta (envelope) | 404 (`CLIENT_USER`) |
| corpos (`body[].message_type`) na resposta | 404 `CLIENT_USER` |
| páginas / ações que disparam | Quase toda página: carrega o **próprio** usuário com projeção grande (`client_source` 1, 2, 8, 32, 130 conforme a tela); `/connections` (só popularidade, proj `[690]`); `/own-profile-edit` (proj `[1111]` = `edit_sections`). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Busca **um** usuário por `user_id`, com a projeção pedida. Todas as chamadas observadas eram para o **próprio** usuário. Não abri perfis de terceiros para não registrar visita (veja `../open-questions.md`). Pelo JS (`getProfileFilter` em `8556.*.js`), o mesmo comando abre o perfil de outra pessoa, com `client_source` da tela de origem e, opcionalmente, `visiting_source` (`ProfileVisitingSource`). **Inferido:** isso é o que marca a visita.

A resposta é `CLIENT_USER` (404) com `user` (`badoo.bma.User`). Só voltam os campos pedidos (e não vazios), mais `user_id`, `projection`, `client_source` e `access_level`.

Usei este comando fora do navegador, apontando para o próprio `user_id`, com 77 projeções isoladas (uma por chamada, com 3,5 s de intervalo) para montar a tabela de `projection` em `../enums.md`.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 403,
      "server_get_user": {
        "$gpb": "badoo.bma.ServerGetUser",
        "user_id": "<USER_ID>",
        "client_source": 127,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [690],
          "request_albums": [
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 2
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 7
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 12,
              "external_provider": 12,
              "offset": 0,
              "count": 24
            }
          ]
        }
      }
    }
  ],
  "message_id": 1,
  "message_type": 403,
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
      "message_type": 403,
      "server_get_user": {
        "$gpb": "badoo.bma.ServerGetUser",
        "user_id": "<USER_ID>",
        "client_source": 1,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [40, 210, 370, 60, 70, 80, 93, 91, 492, 220, 10, 230, 420, 270, 290, 200, 330, 320, 20, 310, 690, 50, 490, 340, 470, 750, 1110, 460, 480, 291, 100, 311, 494, 360, 71, 231, 1436],
          "request_albums": [
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 2
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 7
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 12,
              "external_provider": 12,
              "offset": 0,
              "count": 24
            }
          ],
          "request_interests": {
            "$gpb": "badoo.bma.ServerInterestsGet",
            "limit": 500
          }
        }
      }
    }
  ],
  "message_id": 1,
  "message_type": 403,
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
      "message_type": 403,
      "server_get_user": {
        "$gpb": "badoo.bma.ServerGetUser",
        "user_id": "<USER_ID>",
        "client_source": 2,
        "user_field_filter": {
          "$gpb": "badoo.bma.UserFieldFilter",
          "projection": [40, 210, 370, 60, 70, 80, 93, 91, 492, 220, 10, 230, 420, 270, 290, 200, 330, 320, 20, 310, 690, 50, 490, 340, 470, 750, 1110, 460, 480, 291, 100, 311, 494, 360, 71, 231, 1436],
          "request_albums": [
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 2
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 7
            },
            {
              "$gpb": "badoo.bma.ServerGetAlbum",
              "album_type": 12,
              "external_provider": 12,
              "offset": 0,
              "count": 24
            }
          ],
          "request_interests": {
            "$gpb": "badoo.bma.ServerInterestsGet",
            "limit": 500
          }
        }
      }
    }
  ],
  "message_id": 1,
  "message_type": 403,
  "version": 1,
  "is_background": false
}
```

_(+4 variantes com diferenças pequenas, como `message_id` e listas de ids)_

## Campos do request (observado/inferido)

| campo | observado | significado |
|---|---|---|
| `user_id` | id do próprio usuário | alvo |
| `client_source` | 1, 2, 8, 32, 127, 130 | tela de origem (`ClientSource`) |
| `user_field_filter.projection` | `[690]`, `[1111]`, 37 ids (perfil próprio) | campos |
| `user_field_filter.request_albums` | tipos 2, 7, 12 | álbuns de fotos |
| `user_field_filter.request_interests.limit` | 500 | interesses |
| `visiting_source` | — (só JS) | `ProfileVisitingSource {person_id, source_folder, visiting_source, …}` |
| `is_prefetch` | — (só JS) | prefetch sem contar visita? (inferido, não testado) |

### Schema completo de `ServerGetUser` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `user_id` | opt | string | sim |
| `token` | opt | string |  |
| `user_field_filter` | req | message `UserFieldFilter` | sim |
| `client_source` | req | enum `ClientSource` | sim |
| `is_prefetch` | opt | bool |  |
| `visiting_source` | opt | message `ProfileVisitingSource` |  |
| `default_photo_id` | opt | string |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 404,
 "version": 1,
 "message_id": 0,
 "object_type": 263,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "user": {
    "$gpb": "badoo.bma.User",
    "user_id": "<USER_ID>",
    "projection": [0],
    "client_source": 127,
    "access_level": 10,
    "popularity_level": 10,
    "email": "<str>",
    "phone": "<str>",
    "account_confirmed": true,
    "profile_complete_percent": 0,
    "allow_edit_dob": false,
    "allow_edit_gender": false,
    "gender_change_limit": 0,
    "allow_edit_name": true,
    "country": {
     "$gpb": "badoo.bma.Country",
     "id": 0,
     "name": "<str>",
     "phone_prefix": "<str>",
     "iso_code": "<str>",
     "flag_symbol": "<str>",
     "phone_prefix_length": 0,
     "phone_number_length": 0
    },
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
       "$gpb": "badoo.bma.UserVerificationMethodStatus",
       "type": 1,
       "name": "<str>",
       "display_message": "<str>",
       "is_connected": false,
       "is_confirmed": false,
       "allow_unlink": true,
       "pin_length": 0,
       "phone_number_verification_type": 0,
       "allowed_switch_types": [0],
       "external_provider_data": {
        "$gpb": "badoo.bma.ExternalProvider",
        "id": "<str>",
        "display_name": "<str>",
        "logo_url": "<str>",
        "type": 1,
        "auth_data": {
         "…": "(5 chaves omitidas)"
        },
        "read_permissions": ["…"],
        "mandatory_read_permissions": ["…"]
       },
       "verification_data": "<str>",
       "access_restrictions": {
        "$gpb": "badoo.bma.VerificationAccessRestrictions",
        "available_options": ["…"],
        "chosen_option": 0,
        "people_with_access": 0
       },
       "external_account_url": "<str>"
      }
     ],
     "verification_status": 4
    },
    "name": "<str>",
    "age": 0,
    "dob": "<str>",
    "gender": 1,
    "extended_gender": {
     "$gpb": "badoo.bma.ExtendedGender"
    },
    "is_invisible": false,
    "is_verified": true,
    "verification_status": 4,
    "photo_count": 0,
    "video_count": 0,
    "online_status": 1,
    "profile_photo": {
     "$gpb": "badoo.bma.Photo",
     "id": "<str>",
     "preview_url": "<str>",
     "large_url": "<str>",
     "large_photo_size": {
      "$gpb": "badoo.bma.PhotoSize",
      "width": 0,
      "height": 0
     },
     "face_top_left": {
      "$gpb": "badoo.bma.Point",
      "x": 0,
      "y": 0
     },
     "face_bottom_right": {
      "$gpb": "badoo.bma.Point",
      "x": 0,
      "y": 0
     },
     "preview_url_expiration_ts": 0,
     "large_url_expiration_ts": 0
    },
    "wish": "<str>",
    "albums": [
     {
      "$gpb": "badoo.bma.Album",
      "uid": "<USER_ID>",
      "name": "<str>",
      "owner_id": "<USER_ID>",
      "access_type": 0,
      "accessable": true,
      "adult": false,
      "requires_moderation": false,
      "count_of_photos": 0,
      "instruction": "<str>",
      "is_upload_forbidden": false,
      "photos": [
       {
        "$gpb": "badoo.bma.Photo",
        "id": "<str>",
        "preview_url": "<str>",
        "large_url": "<str>",
        "large_photo_size": {
         "…": "(3 chaves omitidas)"
        },
        "face_top_left": {
         "…": "(3 chaves omitidas)"
        },
        "face_bottom_right": {
         "…": "(3 chaves omitidas)"
        },
        "can_set_as_profile_photo": true,
        "is_photo_of_me": true,
        "is_profile_photo": true,
        "is_pending_moderation": false,
        "preview_url_expiration_ts": 0,
        "large_url_expiration_ts": 0,
        "photo_coaching": {
         "…": "(4 chaves omitidas)"
        }
       }
      ],
      "album_type": 2
     }
    ],
    "spoken_languages": [
     {
      "$gpb": "badoo.bma.Language",
      "uid": 0,
      "name": "<str>",
      "level": 0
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
      "required_action": 0,
      "value_list": [
       {
        "$gpb": "badoo.bma.FieldValue",
        "value": "<str>",
        "display_value": "<str>"
       }
      ]
     }
    ],
    "displayed_about_me": ["<str>"],
    "tiw_idea": {
     "$gpb": "badoo.bma.TiwIdea",
     "tiw_phrase_id": 0,
     "tiw_phrase": "<str>",
     "tiw_description": "<str>",
     "icon_url": "<str>",
     "type": 3
    },
    "received_gifts": {
     "$gpb": "badoo.bma.ReceivedGifts"
    },
    "sections": [
     {
      "$gpb": "badoo.bma.UserSection",
      "type": 19,
      "photo_id": ["<str>"],
      "show_photo_in_original_size": false,
      "footlines": [
       {
        "$gpb": "badoo.bma.UserSectionFootline",
        "message": "<str>"
       }
      ]
     }
    ],
    "edit_sections": [
     {
      "$gpb": "badoo.bma.UserSection",
      "type": 19
     }
    ]
   },
   "message_type": 404
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```

## Gate: perfil de quem te curtiu (sem premium) — bloqueado

**Testado na sessão atual** (conta grátis), com o pipeline validado (mesmo corpo/cookie/pingback retornam o perfil completo quando o alvo é o **próprio** `user_id`). Peguei os 3 `user_id` criptografados devolvidos pela folder 6 (`/liked-you`, ver [`SERVER_GET_USER_LIST.md`](SERVER_GET_USER_LIST.md#folder-6-liked-you)) e chamei `SERVER_GET_USER` para cada um.

Resultado: **os 3 retornaram** `ServerErrorMessage` `error_code:"1000"`, `error_id:"0030-0403-0001"`, `type:20` ("Internal error"). Testei variando:

- `user_id` **e** `token` como campo do id → mesmo erro;
- `client_source` 2 (perfil) e 3 (liked-you) → mesmo erro;
- corpo mínimo e corpo completo (variante 3 documentada, que funcionou para um **match** na sessão 3) → mesmo erro.

**Conclusão:** não é malformação (o `GET_USER` do próprio id, com corpo idêntico, devolve `name`/`age`/`email`/fotos reais). É um **gate server-side**: a conta grátis não consegue expandir o perfil de quem apenas a curtiu. O id criptografado vazado na folder 6 **não** serve para puxar nome/foto reais via `GET_USER`. Como a chamada é **recusada** (erro interno, não processou o perfil), presumivelmente **não registra visita** no terceiro — diferente do caso de um match (sessão 3), onde o perfil completo volta.

> Contraste: na sessão 3, `GET_USER` de um **match** (perfil mutuamente liberado) devolveu o perfil completo. O gate `1000` aqui é específico de alvo **não liberado** para a conta grátis.

### Id numérico cru não é chave (testado)

Decodificando o token do liker dá para ler o id numérico em claro (ver [`../enums.md#user-id-token`](../enums.md#user-id-token)). Passar esse inteiro como `user_id` em `GET_USER` retorna `error_code -228` "User not found" (`0030-3001-0081`), diferente do `1000` do token escopado. **A API só aceita o token criptografado como `user_id`**; o inteiro em claro não indexa ninguém. Portanto não é IDOR e o número não é acionável contra este endpoint.
