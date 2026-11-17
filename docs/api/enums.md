# Enums e tabelas numéricas

Legenda da coluna **origem**:

- **obs**: observado em tráfego real.
- **probe**: confirmado por chamada isolada fora do navegador (só leitura, no próprio usuário).
- **js**: constante nomeada encontrada no bundle.
- **inf**: inferido por alinhamento ou contexto; a confiança está indicada.

O bundle web **não publica os valores numéricos dos enums protobuf** (só os nomes dos tipos, como `FolderTypes` ou `UserField`). Por isso os nomes abaixo vêm de constantes do próprio JS ou de inferência.

---

## `message_type`

A tabela completa (792 tipos: `SERVER_*` = cliente→servidor, `CLIENT_*` = servidor→cliente) foi gerada a partir do módulo webpack `98726` e está em [`reference/message-types.md`](reference/message-types.md). Abaixo, só os que aparecem neste trabalho.

| id | nome | direção | campo no body | origem |
|---:|---|---|---|---|
| 1 | `CLIENT_SERVER_ERROR` | ← | `server_error_message` | obs (pingback inválido) |
| 2 | `SERVER_APP_STARTUP` | → | `server_app_startup` | obs |
| 3 | `CLIENT_STARTUP` | ← | `client_startup` | obs |
| 4 | `SERVER_UPDATE_LOCATION` | → | `server_update_location` | js |
| 17 | `CLIENT_LOGIN_SUCCESS` | ← | `client_login_success` | obs |
| 34 / 35 / 36 | `SERVER_GET_APP_SETTINGS` / `CLIENT_APP_SETTINGS` / `SERVER_SAVE_APP_SETTINGS` | → ← → | — / `app_settings` / `app_settings` | obs / obs / js |
| 43 | `SERVER_DELETE_ACCOUNT` | → | `server_delete_account` | js |
| 62 / 63 | `SERVER_REMOVE_PERSON_FROM_FOLDER` / `SERVER_ADD_PERSON_TO_FOLDER` | → | `server_folder_action` | js |
| 68 / 69 / 70 | `SERVER_GET_REPORT_TYPES` / `CLIENT_REPORT_TYPES` / `SERVER_SEND_USER_REPORT` | | | js |
| 80 / 132 | `SERVER_ENCOUNTERS_VOTE` / `CLIENT_ENCOUNTERS_VOTE` | → ← | `server_encounters_vote` / `client_vote_response` | js |
| 81 / 84 / 83 | `SERVER_GET_ENCOUNTERS` / `CLIENT_ENCOUNTERS` / `CLIENT_NO_MORE_ENCOUNTERS` | → ← ← | | obs (83 js) |
| 102 / 103 | `SERVER_OPEN_CHAT` / `CLIENT_OPEN_CHAT` | | | js |
| 104 / 151 | `SERVER_SEND_CHAT_MESSAGE` / `CLIENT_CHAT_MESSAGE_RECEIVED` | | `chat_message` | js |
| 124 | `CLIENT_SESSION_FAILED` | ← | `server_error_message` | obs (sem sessão) |
| 138 | `CLIENT_PERSON_NOTICE` | ← | `person_notice` | obs |
| 150 | `SERVER_VISITING_SOURCE` | → | `profile_visiting_source` | js |
| 153 | `CLIENT_PRODUCTS` | ← | `feature_product_list` | obs |
| 157 | `SERVER_REQUEST_PERSON_NOTICE` | → | `folder_request` | obs |
| 158 | `CLIENT_NOTIFICATION` | ← | `client_notification` | obs |
| 159 | `SERVER_NOTIFICATION_CONFIRMATION` | → | `p_string` | obs |
| 165 | `SERVER_GET_PRODUCT_LIST` | → | `product_request` | obs |
| 182 / 183 | `SERVER_GET_PAYMENT_SETTINGS` / `CLIENT_PAYMENT_SETTINGS` | | | obs |
| 245 / 246 | `SERVER_GET_USER_LIST` / `CLIENT_USER_LIST` | | `server_get_user_list` / `client_user_list` | obs |
| 259 | `SERVER_SECTION_USER_ACTION` | → | `server_section_user_action` | js |
| 278 | `SERVER_APP_STATS` | → | `server_app_stats` | obs |
| 279 / 280 | `SERVER_GET_CHAT_MESSAGES` / `CLIENT_CHAT_MESSAGES` | | | js |
| 377 / 378 | `SERVER_GET_PERSON_PROFILE_EDIT_FORM` / `CLIENT_PERSON_PROFILE_EDIT_FORM` | | | obs |
| 379 | `CLIENT_COMMON_SETTINGS` | ← | | obs |
| 383 | `CLIENT_COMET_CONFIG` | ← | `comet_configuration` | obs |
| 387 | `CLIENT_ACKNOWLEDGE_COMMAND` | ← | — | obs |
| 398 | `SERVER_GET_COMMON_SETTINGS` | → | — | obs |
| 403 / 404 / 405 | `SERVER_GET_USER` / `CLIENT_USER` / `SERVER_SAVE_USER` | | `server_get_user` / `user` / `server_save_user` | obs / obs / js |
| 418 / 419 | `SERVER_GET_POPULARITY` / `CLIENT_POPULARITY` | | | obs |
| 455 | `CLIENT_COMMON_SETTINGS_CHANGED` | ← | | obs |
| 460 / 461 | `SERVER_GET_NEXT_PROMO_BLOCKS` / `CLIENT_NEXT_PROMO_BLOCKS` | | | obs |
| 486 | `CLIENT_FLOATING_BUTTON_CONFIG` | ← | | obs |
| 502 / 503 / 504 | `SERVER_GET_SEARCH_SETTINGS` / `SERVER_SAVE_SEARCH_SETTINGS` / `CLIENT_SEARCH_SETTINGS` | | | obs / js / obs |
| 541 | `SERVER_USER_ACTION` | → | `server_user_action` | js |
| 555 | `SERVER_CHAT_MESSAGE_READ` | → | `chat_message_read` | js |
| 573 / 574 | `SERVER_CHECK_BALANCE` / `CLIENT_BALANCE` | | | obs |
| 583 / 584 | `SERVER_GET_PROMO_BLOCKS` / `CLIENT_PROMO_BLOCKS` | | | obs |
| 630 | `SERVER_GET_CONTEXTUAL_PAYWALL` | → | `product_request` | obs |
| 667 / 668 | `SERVER_GET_RESOURCES` / `CLIENT_RESOURCES` | | | obs |
| 687 / 692 / 693 | `CLIENT_SCREEN_STORY` / `CLIENT_SESSION_CHANGED` / `CLIENT_CURRENT_USER` | ← | | obs |
| 749 / 750 | `SERVER_SYNC_INSTANT_PAYWALLS` / `CLIENT_INSTANT_PAYWALL_LIST` | | | obs |
| 6004 | `CLIENT_RESPONSE` | ← | — (envelope com vários `body[]`) | obs |

O header `X-Message-type` é sempre igual ao `message_type` do request (**obs**, em todas as chamadas).

---

## `folder_id` (`FolderTypes`) {#folder_id}

| id | nome | onde aparece | origem |
|---:|---|---|---|
| 0 | `MESSAGES` | `SERVER_REQUEST_PERSON_NOTICE` | js (`O.MESSAGES` em `387.*.js`) + obs |
| 4 | `FAVOURITES` | person notice; `addUserToFolder` (favoritar); `removeUsers` | js + obs |
| 6 | `WANT_TO_MEET_YOU` ("curtiu você" / liked you) | `SERVER_GET_USER_LIST` em `/liked-you` (`source:3`) | js + obs |
| 8 | `VISITORS` | person notice | js + obs |
| 9 | `BLOCKED` | `SERVER_GET_USER_LIST` em `/settings` e `/settings-blocked-users`; `addUserToFolder` com 9 = bloquear | js + obs |
| 10 | `PEOPLE_NEARBY` | `SERVER_GET_USER_LIST` em `/people-nearby` | js + obs |
| 15 | `MATCHES` (aba "matches" das conexões) | `4000.*.js`: `folderType:15, model:{folderId:15}` | js |
| 31 | `COMBINED_CONNECTIONS_ALL` | `unmatchUser({personId, folderId:31})` | js |
| 41 | ? | `origin_folder` de itens da folder 56 | obs (significado desconhecido) |
| 49 | barra de matches/"novos matches" no topo de `/connections` | `SERVER_GET_USER_LIST` com `section_requests:[{section_type:1}]` | obs; nome inf (média) |
| 53, 54 | ? | person notice `[8,0,6,4,53,54]` | obs (significado desconhecido) |
| 56 | `MESSAGES_AND_ACTIVITY` | lista principal de `/connections` | js + obs |

### `UserListFilter` (`filter` / `activityFilter` em `SERVER_GET_USER_LIST`)

`387.*.js`: `FILTERS = {ALL:"ALL", ONLINE:0, UNREAD:2, CONVERSATIONS:3, FAVOURITES:6, UNREPLIED:9, SEARCH:"SEARCH"}` (`ALL`/`SEARCH` são só do cliente). O JS de `/connections` também usa `activityFilter: 9` na aba de mensagens. **Obs:** trocar o filtro da lista de conexões (Most recent / Unread / Chat requests / Online / You favorited) **não disparou request**; o filtro é aplicado no cliente sobre o cache da folder 56.

### `ListSectionType` (`section_type`)

| valor | onde | origem |
|---:|---|---|
| 1 | seções das folders 49 e 56 | obs |
| 8 | seção (vazia) da folder 6 sem premium | obs |

### `TraversalDirection` (`direction`)

| valor | uso | origem |
|---:|---|---|
| 1 | carga inicial / próxima página (default de `ServerGetUserList`) | obs + schema |
| 2 | buscar atualizações desde `sync_token` (`fetchFolderUpdates`). É o default de `ServerGetChatMessages` | js |

---

## `projection` (`UserField`) {#projection-userfield}

Como montei a tabela:

1. **probe**: 77 chamadas `SERVER_GET_USER` no **próprio** usuário, cada uma com um único id em `projection`, 3,5 s de intervalo. O campo que voltou é o nome. Campos que só existem para terceiros (voto, match…) voltam vazios no próprio perfil.
2. **inf**: para os ids que não voltaram nada, alinhei os conjuntos `projection` → chaves presentes nas respostas reais de listas e encontros. O bundle declara a mensagem `User` com 252 campos em ordem, e os ids de `UserField` crescem na mesma ordem dos campos de `User` (isso vale para todos os 43 ids confirmados). Os campos que sobram entre dois ids confirmados ficam restritos aos campos de `User` entre os dois.
3. `SERVER_SAVE_USER` no JS usa `save_field_filter.projection:[93]` para gravar `city` e `[494]` para `tiw_idea`. Isso confirma esses dois de forma independente.

| id | campo em `User` | origem | confiança |
|---:|---|---|---|
| 10 | `email` | probe | alta |
| 20 | `phone` | probe | alta |
| 40 | `account_confirmed` | probe | alta |
| 50 | `profile_complete_percent` | probe | alta |
| 60 | `allow_edit_dob` | probe | alta |
| 70 | `allow_edit_gender` | probe | alta |
| 71 | `gender_change_limit` | probe | alta |
| 80 | `allow_edit_name` | probe | alta |
| 91 | `country` | probe | alta |
| 93 | `city` | probe + js (`SERVER_SAVE_USER`) | alta |
| 100 | `verified_information` | probe | alta |
| 200 | `name` | probe | alta |
| 210 | `age` | probe | alta |
| 220 | `dob` | probe | alta |
| 230 | `gender` | probe | alta |
| 231 | `extended_gender` | probe | alta |
| 250 | `is_deleted` | probe | alta |
| 270 | `is_invisible` | probe | alta |
| 280 | `is_unread` | probe | alta |
| 290 | `is_verified` | probe | alta |
| 291 | `verification_status` | probe | alta |
| 304 | `last_riseup_time_message` | probe | alta |
| 310 | `photo_count` | probe | alta |
| 311 | `video_count` | probe | alta |
| 320 | ? (entre `video_count` e `online_status`, provavelmente `personal_info_source`) | inf | baixa |
| 330 | `online_status` | probe | alta |
| 331 | `online_status_text` | probe | alta |
| 340 | `profile_photo` | probe | alta |
| 360 | `wish` | probe | alta |
| 370 | `albums` (só volta com `request_albums`) | probe (folder 10, `[370]` + `request_albums:[{album_type:2}]` → `albums[]`) | alta |
| 420 | `interests` (lista; volta **mesmo sem** `request_interests`) | probe (folder 10, 2026-11-13, sessão 2) | alta |
| 410, 431 | `interests_total` / `interests_in_common` (ordem ainda não fechada; voltaram vazios para os 3 perfis testados, com e sem `request_interests`) | inf | baixa |
| 432 | ? (pedido em people-nearby, nunca voltou) | — | — |
| 460, 470 | ? (entre `interests` e `spoken_languages`: `social_networks`, `profile_score`…) | inf | baixa |
| 480 | `spoken_languages` | probe | alta |
| 490 | `profile_fields` | probe | alta |
| 492 | `displayed_about_me` | probe | alta |
| 494 | `tiw_idea` (intenção/"estou aqui para") | probe + js | alta |
| 540 / 570 | `distance_long` (ex.: "Was just ~20 km away") e `match_message`. Pedidos juntos nos encontros (sessão 4); a ordem dos ids segue a dos campos de `User` (inf: 540 = `distance_long`, 570 = `match_message`) | probe (par) | média |
| 541, 545 | ? (campos de distância: `distance*`, nunca voltaram) | inf | baixa |
| 550 | `my_vote` | probe (sessão 4, encontros) | alta |
| 560 | `their_vote` | probe (sessão 4, encontros) | alta |
| 580 | `is_match` | probe | alta |
| 583 | `is_crush` | inf (folder 49: única chave restante entre `is_match` e `is_removed`) | alta |
| 600 | `is_blocked` | probe | alta |
| 610 | `is_favourite` | probe | alta |
| 611 | `favourited_you` | inf (folder 56; vizinho de `is_favourite`) | alta |
| 630 | `is_conversation` | probe | alta |
| 640 | `unread_messages_count` | probe | alta |
| 643 | `last_message_status` | inf (folder 56) | média |
| 650 | `allow_add_to_favourites` | inf (folder 56) | média |
| 660 | `allow_chat` | inf (encontros; 5 ids ↔ 5 chaves em ordem) | média-alta |
| 662 | `allow_chat_from_match_screen` | inf | média-alta |
| 670 | `allow_voting` | inf | média-alta |
| 690 | `popularity_level` | probe + obs | alta |
| 700 | `display_message` | inf (folder 56) | média |
| 730 | `allow_smile` | inf | média-alta |
| 732 | `allow_crush` | inf | média-alta |
| 750 | `received_gifts` | probe | alta |
| 759 | `is_visitor` | inf (folder 56) | média |
| 790 | `is_highlighted` (campo que **não existe** no `User` do bundle; servidor mais novo que o schema do cliente) | probe | alta |
| 810 | `is_removed` | inf (folder 49) | alta |
| 820 | `update_timestamp` | inf (folder 56) | alta |
| 830 | `sort_timestamp` | inf (folders 49/56) | alta |
| 871 | `origin_folder` | inf (folder 56) | média |
| 920 | ? (entre `origin_folder` e `sections`) | — | — |
| 1110 | `sections` | probe | alta |
| 1111 | `edit_sections` | probe + obs | alta |
| 1120 | ? | — | — |
| 1423 | `connection_status_indicator` (some quando 1423 não é pedido; vizinho de 1424) | inf | média-alta |
| 1424 | `system_badges` | probe | alta |
| 1434, 1435, 1436 | ? (provavelmente `visited_at` / `liked_at` / `favourited_me_at` ou similares) | inf | baixa |
| 1457 | ? (encontros; candidatos `allow_spark`/`type`) | inf | baixa |
| 1488 | ? (adicionado aos encontros sob uma flag no JS) | js | — |

### Presets de projeção do front (`8556.*.js`, objeto com `getEncountersFilter`, `getProfileFilter`, `getFolderFilter`…)

| preset | ids |
|---|---|
| encontros (`ENCOUNTERS_PROJECTION`) | `210,370,660,732,670,431,93,541,220,230,420,410,250,610,580,290,304,550,200,330,331,310,50,490,470,750,460,560,291,100,360,492,1110,494,1424,662,730,1457` (+1488 sob flag) |
| perfil (`getProfileFilter`) | `40,210,370,60,70,80,93,91,492,220,10,230,420,270,290,200,330,320,20,310,690,50,490,340,470,750,1110,460,480,291,100,311,494,360,71,231` (+1436 se `client_source==2`) |
| folders padrão (`o`) | `700,210,230,432,545,250,790,270,580,280,290,600,200,330,340,291,494,360` |
| folder variante `h` | `230,432,200,330,340,291,494` |
| folder 6 / curtiu você (`l` = `o` + 583) | `o` + `583` |
| `_` (`client_source` 26) | `210,650,700,541,230,630,250,610,580,280,200,330,331,340,640,291,705` |
| curtiu você (`g`) | `200,210,340,871,560,370,730,662,330,290` |
| login (`SERVER_APP_STARTUP`) | `200,230,290,210,220,310,10,340,311,40,20,490` |
| remetente de chat (startup) | `200,230,330` |
| barra de matches (folder 49) | `280,200,583,580,340,230,810,830` |
| conexões (folder 56) | `200,230,700,340,650,640,280,583,580,250,610,560,611,759,630,270,330,871,920,820,830,1120,1423,1436,643,1435,1434` |

---

## `source` / `client_source` / `context` (`ClientSource`)

| valor | tela/uso observado | origem |
|---:|---|---|
| 0 | `/settings`, lista de bloqueados (folder 9) | obs |
| 1 | encontros (`context` de `SERVER_GET_ENCOUNTERS`; `SERVER_GET_USER` no encounters; contexto de promo) | obs |
| 2 | pessoas por perto (`SERVER_GET_USER` do próprio usuário em `/people-nearby`; contexto de promo) | obs |
| 3 | curtiu você (`source` da folder 6; contexto de promo) | obs |
| 8 | perfil próprio (`/own-profile`; contexto de promo) | obs |
| 10 | chat (`ChatModel`: `setContext(10)`; `voteType` no chat usa `source:10`) | js |
| 24 | `/settings-blocked-users` | obs |
| 26 | preset de projeção `_` | js |
| 32 | `/popularity` | obs |
| 89 | aceitar chat request (`SERVER_USER_ACTION`) | js |
| 117 | lista de pessoas por perto (`source` da folder 10) | obs |
| 127 | conexões (`/connections`) | obs |
| 130 | edição de perfil / fotos (`/own-profile-edit`, `/photos-and-videos`; `SERVER_GET_RESOURCES` com `context:130`) | obs + js |
| 209 | "gentle letdown" (bloqueio) | js |
| 223 | onboarding de intenção (`SERVER_SAVE_SEARCH_SETTINGS`) | js |
| 227, 237, 244 | contextos de promo nas respostas (237 = aba Atividade/`notifications`; 244 = aba Mensagens) | obs + js |

---

## Outros enums

### `VoteResultType` (`vote`, `my_vote`, `their_vote`)

| valor | significado | origem |
|---:|---|---|
| 1 | sem voto ainda | inf (perfis não votados nos encontros vêm com `my_vote:1, their_vote:1`) |
| 2 | sim / like | js (`voteType: e ? 2 : 3`) + obs (`their_vote:2` em matches) |
| 3 | não / pass | js |
| 7 | crush (superlike) | js (`7===theirVote` → `isCrushMatch`) |

### `VoteResponseType` (`client_vote_response.vote_response_type`)

| valor | significado | origem |
|---:|---|---|
| 1 | voto aceito, sem match | obs |
| 3 | match | js |
| 5 | ação exigida (`feature.required_action`: 4/9 cota esgotada, 6 pagamento, 2 fotos) | js |
| 6 | mensagem do servidor (`message`) | js |

### `SectionActionType` (`SERVER_SECTION_USER_ACTION.action`)

| valor | uso | origem |
|---:|---|---|
| 1 | remover usuários da pasta | js |
| 2 | marcar como visto | js |
| 3 | revelar usuário | js |
| 5 | bloqueio "gentle letdown" | js |
| 10 | desfazer match | js |

### `SexType` (`gender`)

| valor | significado | origem |
|---:|---|---|
| 1 | masculino | inf (média) |
| 2 | feminino | inf (média) |

### `verification_status`

`4` aparece junto de `is_verified:true` (**obs**). Os outros valores são desconhecidos.

### `online_status`

`1` aparece em usuários online ("Online now" na UI) (**obs**, média). Os outros valores são desconhecidos.

### `album_type` (em `request_albums`)

| valor | uso | origem |
|---:|---|---|
| 2 | sempre pedido para perfis e listas (provavelmente fotos do perfil) | obs; significado inf (baixa) |
| 7 | pedido em perfis e encontros (no encontro, as fotos vieram em `album_type:7`) | obs |
| 12 | com `external_provider:12`, `offset:0`, `count:24` (provavelmente fotos de rede externa, ex. Instagram) | obs; significado inf (baixa) |

### `BalanceType` (`SERVER_CHECK_BALANCE.types`)

`[12, 2, 13]` em toda página e `[1]` em `/own-profile` (**obs**). Nomes desconhecidos. Na resposta, `balances[].type` repete os valores pedidos.

### `PaymentProductType` (`product_type`)

| valor | uso | origem |
|---:|---|---|
| 1 | `/spp` (assinatura premium) | obs |
| 13 | `/credits` (créditos) | obs |
| 66 | cache de instant paywall | obs |

### `ChatMessageType` (`ChatMessage.message_type`)

| valor | uso | origem |
|---:|---|---|
| 19 | multimídia (foto) | js (`19===e.messageType` em `markMultimediaView`) |
| 20 | confirmação de visualização de multimídia | js |
| 36 | GIF | js |
| 1 | texto (o front reclassifica como `EMOJI`/`ANIMATED_EMOJI` quando só tem emoji) | js (`8819.*.js`, função `L`; `connections.*.js`) | alta |
| 10 | presente (`gift`, `PurchasedGift`) | js (`10===e.getMessageType()&&e.hasGift()`) | alta |
| 19 (áudio/vídeo) | multimídia: o preview decide entre áudio, vídeo e imagem | js (`switch(e.messageType){case 19: if(e.audio)…if(e.video)…if(e.image)`) | alta |
| 22 | imagem/foto | js (preview usa `image.src`) | média-alta |
| 23 | sticker | js (`send_sticker:23===e.messageType`) | alta |
| 28 | pedido (request; texto "X quer…" com o nome e o gênero da outra pessoa) | js (`new ChatMessage({messageType:28,toPersonId})`) | média |
| 29 | resposta a um pedido 28 (`replyToUid` = id da mensagem 28) | js | média |
| 30 | selfie (`is_selfie:30===e.messageType`) | js | alta |
| 42 | mensagem que trava o envio (o front chama `yt(true)` e muda o estado do chat para 3) | js | baixa |
| 47 | reação/mensagem ligada à foto grande do remetente (`getCachedClientOpenChat(...).largePhoto`) | js | baixa |
| 50 | pergunta do jogo de perguntas (`question.id`, `other_answer`) | js (`new ChatMessage({messageType:50,question:{id}})`) | alta |
| 7, 3, 25 | aparecem no código (7 no preview da lista de conversas; 3/25 junto com 28 em `request`) sem nome resolvido | js | — |

Os textos de UI (`m.Ay.get(N)`) são lexemas baixados do servidor, por isso os nomes acima vêm do uso no código, não de strings.

### `resource_type` (`SERVER_GET_RESOURCES`)

`25` (**obs**, em `/encounters` e `/credits`). `14` com `reference.context:130` (**js**, model `resources`).

### `MinorFeature` (`supported_minor_features` no `SERVER_APP_STARTUP`)

O bundle não traz os nomes. Valores com efeito medido (sessão 6, 2026-11-17, bisseção sobre as 235 flags do cliente web oficial):

| valor | efeito observado |
|---:|---|
| 39 | `SERVER_GET_SEARCH_SETTINGS` devolve distância numérica (`distance.end` em km, slider 2–161) em vez de valores fixos |
| 674 | adiciona os filtros estendidos `verified` e `user_intention` |
| 675 | adiciona `personality`, `zodiac`, `pet`, `education_level_array`, `belief` |
| 725 | remove o `is_locked` de todos os filtros estendidos |

As quatro juntas reproduzem o formulário do cliente web oficial. Tabela completa em [`commands/SERVER_SAVE_SEARCH_SETTINGS.md`](commands/SERVER_SAVE_SEARCH_SETTINGS.md).

Obs.: `674` também é o `message_type` de `CLIENT_LIVESTREAM_RECORD_TIMELINE`, mas são enums diferentes.

### `SelectType` (`ExtendedSearchFilter.select_type`)

| valor | UI do cliente oficial | obs |
|---:|---|---|
| 1 | radio (escolha única) | `languages`, `smoking`, `children`, `relationship`, `verified` |
| 2 | checkbox (múltipla) | `pet`, `sexuality`, `zodiac`, `belief`, `drinking`… |
| 3 | faixa: select "Minimum" (`options`) + select "Maximum" (`additional_options`) | `height` |

Correção: a sessão 5 havia registrado `2` como escolha única. Está invertido.

### `SearchType` (`context_type`)

`1` = encontros (**obs** em `SERVER_GET_SEARCH_SETTINGS`; **js** no salvamento).

### Tipos de erro (`ServerErrorMessage`)

| envelope `message_type` | `error_code` | `error_message` | quando | origem |
|---:|---|---|---|---|
| 1 `CLIENT_SERVER_ERROR` | `"9012"` (`type: 9012`) | `""` | `X-Pingback` ausente ou inválido | obs |
| 124 `CLIENT_SESSION_FAILED` | `"1"` (`type: 0`) | `"Session not found (0030-3001-0051)"` | sem cookie `session` ou sem `X-Use-Session-Cookie: 1` | obs |
| 124 `CLIENT_SESSION_FAILED` | `"1"` (`type: 0`) | `"Authorization required (0030-3001-0039)"` | cookie OK mas `User-Agent` é o padrão `python-requests/x`. **Não** é filtro de "UA de navegador": `curl/8.x`, Firefox e **UA vazio** passaram (obs, sessão 2). Parece uma lista de bloqueio de UAs de bibliotecas (inf) | obs |

| 1 `CLIENT_SERVER_ERROR` | — (`type: 15`) | — | captcha: o front abre a rota `captcha` com `captchaId = error_id` | js |
| 1 `CLIENT_SERVER_ERROR` | — (`type: 51`) | — | checagem de segurança: `SERVER_GET_SECURITY_PAGE` (523) → 524 | js |
| 1 `CLIENT_SERVER_ERROR` | — (`type: 25` ou `72`) | — | conta bloqueada (`ACCOUNT_BLOCKED`) | js |
| 1 `CLIENT_SERVER_ERROR` | — (`type: 80`) | — | só uma notificação na tela | js |
| 1 `CLIENT_SERVER_ERROR` | — (`type: 10002`) | — | erro de formulário (login/cadastro) | js |

Detalhes e ritmo recomendado em [`anti-bot.md`](anti-bot.md).

Todos vêm com HTTP 200. Campos: `error_code` (string), `error_message`, `error_id` (código interno `0030-3001-XXXX`), `error_eta` (segundos até a próxima tentativa automática: o front mostra uma contagem regressiva na tela de erro e chama `onRefresh` quando chega a zero; **default 480** quando ausente. Fonte: `7183.*.js`/`2362.*.js`, `E.current=(n?.error_eta)||480` + `setInterval(…,500)`. Valores observados: 330–540 s, inclusive em erros que não são de limite, como 9012. Não é tempo de processamento: não acompanha o RTT. **js + obs**, confiança alta para o uso no front) e `type`. No front, `7183.*.js` mapeia `ServerErrorMessage.type` para um tipo de erro de telemetria (`o.A.getType(i.type)`) e usa `mw_unknown_error` como fallback.

### Tokens de paginação (`page_token` / `sync_token`) {#tokens}

**Observado (sessão 2, 2026-11-13):** os tokens de `SERVER_GET_USER_LIST` são `base64url(0x01 + JSON)`. O primeiro byte `0x01` parece ser a versão do formato. **Não há assinatura visível**: o JSON termina no fim do token. Não testei se o servidor aceita tokens forjados.

| chave do JSON | `page_token` (`token_type: 1`) | `sync_token` (`token_type: 2`) |
|---|---|---|
| `token_type` | `1` = próxima página | `2` = sincronização incremental |
| `direction` | `1` | `2` |
| `folder_type` | folder (49, 56…) | idem |
| `section_id` | `1` | `1` |
| `created` | float (epoch com fração) | idem |
| `filters` | lista (vazia sem filtro) | idem |
| `last_user_id` | id do último usuário entregue | idem |
| `sort_timestamp` | int (cursor por ordenação) | — |
| `update_timestamp` | — | int (desde quando sincronizar) |
| `stat_data` | string opaca (estatística) | — |
| `last_contact_type` | int (só folder 56) | — |
| `version_id` | — | int (só folder 56) |

### `user_id` / `encrypted_user_id` — formato do token {#user-id-token}

**Observado (sessão atual, 2026-11-13):** os `user_id` que a API devolve (ex.: `User.user_id`, header `x-user-id`, `encrypted_user_id` do hotpanel) **não escondem o id numérico** — ele vem em **texto plano** dentro do blob. Formato:

```
'z' + base64url( [0x02] [tipo] [0x00] [0x0a = len] <id numérico em ASCII> [bloco de contexto?] [0x20 = len 32] [MAC de 32 bytes] )
```

- O id numérico real é recuperável só com base64url-decode (o primeiro char `z` é prefixo de esquema; decodificar a partir do 2º char). **Sem chave.**
- Byte de **tipo** no header varia por contexto: próprio usuário (`0x13`) vs. usuário de lista (`0x02`).
- Tokens de terceiros vindos de uma lista carregam um **bloco de contexto fixo** (ex.: likers da folder 6 trazem `08 32 2f 04 77 00 00 00 00`, igual nos 3) → o token é **escopado** ao contexto que o emitiu.
- Os últimos **32 bytes** (campo de tamanho `0x20`) são, por inferência, um **HMAC/assinatura mintado no servidor**. O cliente só recebe e reenvia o token; **não o calcula** (nenhuma chave local). Logo: dá para **ler** o id, mas não para **forjar** um token válido nem para re-escopar.
- Consequência prática: o token escopado de um liker **não** autoriza `SERVER_GET_USER` (retorna `error_code 1000`, ver `commands/SERVER_GET_USER.md`).
- **Testado:** passar o **id numérico cru** (decodificado do token) como `user_id` em `GET_USER` retorna `error_code -228` "User not found" (`0030-3001-0081`) — a API indexa usuários **pelo token criptografado**, não pelo inteiro em claro. Logo, decodificar o número **não** é acionável: não é IDOR, e sem a chave do MAC não há como re-embrulhar o número num token aceito. O número serve só para identificação/correlação, não para consultar a API.

### `delay_sec` em `ClientUserList`

Folder 56: `1` na carga normal e `10` na resposta a `sync_token` + `direction:2`. **Inferido:** é o intervalo sugerido de polling para a próxima sincronização.
