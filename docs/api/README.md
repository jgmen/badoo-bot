# API web do Badoo (`mwebapi.phtml`)

Engenharia reversa da API que o front mobile-web do Badoo (build `6.2925.0`, analisado em 2026-11-13) usa. O trabalho foi **somente leitura** na conta, nas duas sessões (a segunda, de 2026-11-13, cobriu paginação, comet, projeções, UA e `error_eta`; veja `open-questions.md`). O que foi **observado** (tráfego real) está separado do que foi **inferido** (análise estática do JS/protobuf ou dedução).

## Índice dos arquivos

A implementação consumível pelo frontend está em [`backend/`](../../backend/README.md), com documentação executável protegida em `/api/docs`. Ela expõe um subconjunto de consulta deste protocolo; o catálogo de pesquisa não é um proxy executável de todos os comandos.

| arquivo | conteúdo |
|---|---|
| [`x-pingback.md`](x-pingback.md) | Como o header `X-Pingback` é gerado: algoritmo, JS de origem, validação e testes fora do navegador |
| [`pingback.md`](pingback.md) | Atalho para `x-pingback.md` |
| [`enums.md`](enums.md) | `message_type`, `folder_id`, `projection` (`UserField`), `ClientSource`, votos, erros e outros |
| [`commands/`](commands/) | Um arquivo por comando: 20 observados em tráfego + 16 inferidos estaticamente (escrita/sensíveis) |
| [`reference/message-types.md`](reference/message-types.md) | Tabela completa dos 792 `message_type`, gerada do bundle |
| [`reference/proto-messages.md`](reference/proto-messages.md) | Os 1410 schemas `badoo.bma.*` (campos, label e tipo), gerados do bundle |
| [`commands/COMET.md`](commands/COMET.md) | Canal em tempo real (`/pcomet/…`, EventSource): configuração, frames, eventos, uso fora do navegador |
| [`auth.md`](auth.md) | Cookie `session` (renovação, validade, extração do perfil), sessão inválida e fluxo de login pela API (screen stories + Arkose) |
| [`anti-bot.md`](anti-bot.md) | Sinais de captcha/segurança/bloqueio, `error_eta`, UA e ritmo recomendado |
| [`liked-you-photo-bypass.md`](liked-you-photo-bypass.md) | Técnica provada: achar um liker no feed de busca (onde a foto é real) para contornar o borrão do "Curtiu você" |
| [`open-questions.md`](open-questions.md) | Pendências, hipóteses e o que não foi testado |
| [`scripts/pingback.py`](scripts/pingback.py) | Cálculo e verificação do `X-Pingback` |
| [`scripts/mwebapi_client.py`](scripts/mwebapi_client.py) | Cliente mínimo, só de leitura, fora do navegador (allowlist de comandos de leitura) |
| [`scripts/capture_mwebapi.py`](scripts/capture_mwebapi.py) | Captura do tráfego mwebapi via CDP, a partir do Chromium logado |
| [`scripts/fetch_pingback_secret.py`](scripts/fetch_pingback_secret.py) | Extrai a constante do `X-Pingback` do `main.*.js` atual, sem cookie (use quando aparecer o erro 9012 em todas as chamadas) |
| [`scripts/extract_proto.py`](scripts/extract_proto.py) | Regenera `reference/` a partir de um bundle novo |
| [`scripts/liked_you.py`](scripts/liked_you.py) | Lê a folder 6 ("Curtiu você") via cookie do CDP: id, nome (álbum) e `profile_fields` de quem te curtiu; `--download` baixa a foto (censurada no liked-you) |
| [`scripts/search_people.py`](scripts/search_people.py) | Localiza usuários pelo id no feed de busca (foto real), adaptando temporariamente as SearchSettings e restaurando no fim; ver [`liked-you-photo-bypass.md`](liked-you-photo-bypass.md) |

## Transporte

- **Endpoint único:** `POST https://<host>/mwebapi.phtml?<COMANDO>`. A query string é só o nome do comando (`SERVER_GET_USER_LIST`); o servidor usa o `message_type` do corpo.
- **Host regional:** a sessão observada usa `usc1.badoo.com`. Em `badoo.com/connections` o front redireciona para `https://usc1.badoo.com/en-us/connections`. O host aparece em `app_domain: "com.badoo.usc1"` no startup e no cookie `HDR-X-User-id`. **Não fixe o host.** No JS, a URL é `getHost() + (bmaAPIUrl || "/mwebapi.phtml")` (`main.*.js`). Ao identificar chamadas capturadas, compare path+query para aceitar os hosts regionais.
- **HTTP:** sempre `200`. Erros vêm dentro do envelope (veja abaixo).
- Respostas `gzip`, `content-type: application/json`. Headers úteis da resposta: `x-bma-server` (nó, ex. `wwwbma4`), `x-mapi-endpoint: mwebapi`, `x-user-id` (id criptografado do usuário logado), `set-cookie` renovando `session` (validade de 1 ano).
- Assets JS: `https://usc1.ecdn2.badoocdn.com/i/aco/usc1.badoo.com/v2/-/mobileweb/webdist/js/es5/<chunk>.<hash>.js` (públicos, sem cookie).

## Envelope (`badoo.bma.BadooMessage`)

Request (observado):

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {"message_type": 245, "server_get_user_list": {"$gpb": "badoo.bma.ServerGetUserList", "folder_id": 49, "...": "..."}}
  ],
  "message_id": 5,
  "message_type": 245,
  "version": 1,
  "is_background": false
}
```

- `body` é uma lista de `MessageBody`. Cada item tem `message_type` e **um** campo cujo nome é o do tipo (`server_get_user_list`, `folder_request`, `p_string`…). O mapeamento id → campo está em [`reference/message-types.md`](reference/message-types.md) e vem do módulo webpack `98726` (`r[245]=["SERVER_GET_USER_LIST","server_get_user_list"]`). Comandos sem payload mandam só `{"message_type": 34}`.
- `$gpb` (nome do tipo protobuf) é opcional: o front envia nos objetos criados por classes e omite nos objetos literais. O servidor aceita os dois (**obs**).
- `message_id`: contador incremental por página (1, 2, 3…). O servidor o **ecoa** na resposta (**obs**, inclusive com valores arbitrários como 77 fora do navegador). Não é validado contra sessão (**obs**).
- `version: 1`, `is_background: false` (o JS permite `true` para requisições de fundo).
- O corpo do `SERVER_APP_STARTUP` é especial: montado à mão, sem `$gpb` e com outra ordem de chaves.

Resposta:

```json
{"$gpb":"badoo.bma.BadooMessage","message_type":246,"version":1,"message_id":5,"object_type":135,
 "body":[{"$gpb":"badoo.bma.MessageBody","message_type":246,"client_user_list":{"...":"..."}}],
 "responses_count":1,"is_background":false,"vhost":"<str>"}
```

- Quando o servidor devolve mais de um corpo (ex.: lista + notificação), o envelope vem com `message_type: 6004` (`CLIENT_RESPONSE`), e `body[]` traz cada parte com o seu tipo.
- **Erro:** `body[0].server_error_message` com envelope `1` (`CLIENT_SERVER_ERROR`) ou `124` (`CLIENT_SESSION_FAILED`). Formatos em [`enums.md#tipos-de-erro-servererrormessage`](enums.md#tipos-de-erro-servererrormessage).
- Os campos de usuário só aparecem se foram pedidos em `user_field_filter.projection` (ids numéricos de `UserField`; veja [`enums.md`](enums.md#projection-userfield)). Cada `User` devolve a `projection` como eco.

## Headers do request

| header | valor | necessário? (testado fora do navegador) |
|---|---|---|
| `Content-Type` | `application/json` (o startup usa `json`) | sim |
| `X-Pingback` | `md5(corpo + "whitetelevisionbulbelectionroofhorseflying")`; veja [`x-pingback.md`](x-pingback.md) | **sim**; sem ele, erro 9012 |
| `X-Use-Session-Cookie` | `1` | **sim**; sem ele o cookie é ignorado ("Session not found") |
| `Cookie` | `session=<REDACTED>` | **sim**; os outros cookies não foram necessários |
| `User-Agent` | qualquer um, **menos** o padrão `python-requests/x` | o padrão do `python-requests` dá "Authorization required". `curl/8.x`, Firefox, Chrome e até UA vazio passaram (obs, sessão 2) |
| `X-Message-type` | igual ao `message_type` | não foi necessário; o front sempre envia |
| `X-User-Agent` | `navigator.userAgent` | não foi necessário; o front sempre envia |
| `Origin` / `Referer` | origem regional | não testado sem; o front envia |

## Autenticação

- A sessão é o cookie **`session`** (`HttpOnly`, `domain=.badoo.com`, 1 ano, renovado a cada resposta). Também existem os cookies `HDR-X-User-id`, `device_id`, `aid`, `uid` e outros de consentimento e analytics, nenhum deles necessário para as chamadas testadas.
- **Ciclo de vida, extração do cookie e login sem navegador:** veja [`auth.md`](auth.md). Em resumo: a validade é deslizante (o servidor renova o `Max-Age` de 1 ano em toda resposta), o envelope `124` indica sessão morta, e o login direto passa pelo Arkose (FunCaptcha), então o recomendado é logar uma vez no Chromium do projeto e reaproveitar o cookie.
- `SERVER_APP_STARTUP` inicia/retoma a sessão e devolve `CLIENT_LOGIN_SUCCESS` com o usuário logado.
- **Fora do navegador funciona** (observado, mais de 80 chamadas de leitura aceitas): basta o cookie `session` + `X-Use-Session-Cookie: 1` + um User-Agent que não seja o padrão `python-requests/x` (sessão 2: curl, Firefox e UA vazio passaram) + `X-Pingback` correto. Veja [`x-pingback.md`](x-pingback.md#3-testes-fora-do-navegador-observado).

## Mapa de páginas → comandos (observado)

Todas as cargas de página do SPA disparam: `SERVER_APP_STARTUP`, `SERVER_CHECK_BALANCE`, `SERVER_REQUEST_PERSON_NOTICE`, `SERVER_SYNC_INSTANT_PAYWALLS` e quase sempre `SERVER_GET_USER` (o próprio usuário). Abaixo, só o que é específico de cada página.

| página (rota SPA) | comandos específicos |
|---|---|
| `/connections` (conversas + atividade) | `SERVER_GET_USER_LIST` folder 49 (barra de matches) e folder 56 (lista), `SERVER_GET_NEXT_PROMO_BLOCKS` (context 127), `SERVER_GET_USER` proj `[690]` (popularidade) |
| `/connections` → filtros (Most recent / Unread / Chat requests / Online / You favorited) | nenhum; filtro no cliente |
| `/connections/notifications` (botão "activity inbox") | `SERVER_GET_USER_LIST` folder 49 |
| `/encounters` | `SERVER_GET_ENCOUNTERS`, `SERVER_NOTIFICATION_CONFIRMATION` (`tooltip/2`, `tooltip/127`), `SERVER_GET_PROMO_BLOCKS`, `SERVER_GET_RESOURCES`, `SERVER_GET_COMMON_SETTINGS`, `SERVER_APP_STATS` |
| `/encounters` → ícone de filtros | `SERVER_GET_SEARCH_SETTINGS` (`context_type:1`) |
| `/people-nearby` (+ rolagem) | `SERVER_GET_USER_LIST` folder 10 (`offset` 0/90/180), `SERVER_GET_APP_SETTINGS`, `SERVER_NOTIFICATION_CONFIRMATION`, `SERVER_APP_STATS` |
| `/liked-you` | `SERVER_GET_USER_LIST` folder 6. Sem premium, redireciona para `/encounters` |
| `/visitors` | alias de `/connections` (rota SPA `CONNECTIONS`, alias `visitors`/`matched`) |
| `/own-profile` | `SERVER_GET_PROMO_BLOCKS` (context 8), `SERVER_CHECK_BALANCE` (`types:[1]`) |
| `/own-profile-edit` | `SERVER_GET_PERSON_PROFILE_EDIT_FORM`, `SERVER_GET_USER` proj `[1111]` |
| `/popularity` | `SERVER_GET_POPULARITY` |
| `/photos-and-videos` | só os globais |
| `/settings`, `/settings-account`, `-notifications`, `-privacy`, `-invisible-mode`, `-verification`, `-privacy-ads` | `SERVER_GET_APP_SETTINGS`; `/settings` também `SERVER_GET_USER_LIST` folder 9 |
| `/settings-blocked-users` | `SERVER_GET_USER_LIST` folder 9 (`source:24`) |
| `/settings-payments` | `SERVER_GET_PAYMENT_SETTINGS` |
| `/credits` | `SERVER_GET_CONTEXTUAL_PAYWALL` + `SERVER_GET_PRODUCT_LIST` (`product_type:13`); redireciona para `/pay-overlay/…` |
| `/spp` (premium) | `SERVER_GET_CONTEXTUAL_PAYWALL` (`product_type:1`) |
| chat (`/messenger`/conversa) | **não aberto** (marcaria lido para terceiros); veja `SERVER_OPEN_CHAT` |
| perfil de terceiros | **não aberto** (registraria visita); veja `SERVER_VISITING_SOURCE` |

As rotas do SPA (`startup.*.js`, tabela `{name:N.x.X, alias, accessibleByUrl}`) incluem `encounters`, `people-nearby`, `connections` (alias `visitors`, `matched`), `liked-you`, `fan`, `profile`, `own-profile`, `own-profile-edit`, `settings-*`, `popularity`, `photos-and-videos`, `credits`, `spp`, `pay`, `gift-store` e `send-gift`, entre outras.

## Tempo real

Mensagens e notificações novas chegam por um canal comet separado (`GET /pcomet/<N>/<N>/init?...`, `text/event-stream`), configurado por `CLIENT_COMET_CONFIG` (383) no startup. Veja [`commands/COMET.md`](commands/COMET.md). Alternativa por polling: folder 56 com `sync_token` + `direction:2` (veja `commands/SERVER_GET_USER_LIST.md#paginação-observado-na-sessão-2-2026-11-13-fora-do-navegador`).

## Console do navegador (observado)

Nenhum erro da aplicação Badoo. Só ruído de terceiros: CSP bloqueando `connect.facebook.net/app_config`, aviso de depreciação do Google Publisher Tag (`enableLazyLoad`), fallback de WebGL por software (efeito de `--disable-gpu`), um 404 de recurso, e logs do script de consentimento (`Messaging without detection successfully executed.`, `interaction complete`). Os erros da API não aparecem no console; vêm no envelope (veja acima).

## Índice dos comandos

**Totais:** 20 comandos **observados** em tráfego, todos documentados em `commands/`. O front referencia **137** comandos `SERVER_*` (extraídos de `getRequestMessageType`, `setRequestMessageType`, `fetch_(N,…)`, `new Ay(N,…)` e `{message:N}` em 92 chunks). Desses, 117 só foram vistos estaticamente; 16 deles (os de escrita mais relevantes) têm arquivo próprio marcado "inferido, não executado". O protocolo completo tem 453 tipos `SERVER_*` (veja `reference/message-types.md`).

### Comandos de escrita/sensíveis com arquivo próprio

Atualização (sessões 3 e 4): **já foram executados e estão observados** `SERVER_GET_CHAT_MESSAGES`, `SERVER_OPEN_CHAT`, `SERVER_SEND_CHAT_MESSAGE`, `SERVER_CHAT_MESSAGE_READ`, `SERVER_ENCOUNTERS_VOTE`, `SERVER_ADD_PERSON_TO_FOLDER`, `SERVER_REMOVE_PERSON_FROM_FOLDER`, `SERVER_SAVE_SEARCH_SETTINGS`, `SERVER_SAVE_APP_SETTINGS` e `SERVER_GET_USER` de terceiro. Continuam só inferidos: `SERVER_SECTION_USER_ACTION`, `SERVER_USER_ACTION`, `SERVER_VISITING_SOURCE`, `SERVER_SAVE_USER`, `SERVER_UPDATE_LOCATION`, `SERVER_SEND_USER_REPORT` e `SERVER_DELETE_ACCOUNT`. A tabela abaixo mostra o estado original da sessão 1.

| comando | id | seção | efeito |
|---|---:|---|---|
| [`SERVER_ENCOUNTERS_VOTE`](commands/SERVER_ENCOUNTERS_VOTE.md) | 80 | Encontros | like/pass (afeta terceiros) |
| [`SERVER_SAVE_SEARCH_SETTINGS`](commands/SERVER_SAVE_SEARCH_SETTINGS.md) | 503 | Encontros/busca | salva filtros |
| [`SERVER_SECTION_USER_ACTION`](commands/SERVER_SECTION_USER_ACTION.md) | 259 | Listas | remover, marcar visto, revelar, bloquear, unmatch |
| [`SERVER_ADD_PERSON_TO_FOLDER`](commands/SERVER_ADD_PERSON_TO_FOLDER.md) | 63 | Listas | favoritar (4) / bloquear (9) |
| [`SERVER_REMOVE_PERSON_FROM_FOLDER`](commands/SERVER_REMOVE_PERSON_FROM_FOLDER.md) | 62 | Listas | remover de pasta (legado?) |
| [`SERVER_OPEN_CHAT`](commands/SERVER_OPEN_CHAT.md) | 102 | Chat | abre conversa |
| [`SERVER_GET_CHAT_MESSAGES`](commands/SERVER_GET_CHAT_MESSAGES.md) | 279 | Chat | histórico |
| [`SERVER_SEND_CHAT_MESSAGE`](commands/SERVER_SEND_CHAT_MESSAGE.md) | 104 | Chat | envia mensagem |
| [`SERVER_CHAT_MESSAGE_READ`](commands/SERVER_CHAT_MESSAGE_READ.md) | 555 | Chat | recibo de leitura |
| [`SERVER_USER_ACTION`](commands/SERVER_USER_ACTION.md) | 541 | Chat | aceitar chat request |
| [`SERVER_VISITING_SOURCE`](commands/SERVER_VISITING_SOURCE.md) | 150 | Perfil de terceiros | registra visita |
| [`SERVER_SAVE_USER`](commands/SERVER_SAVE_USER.md) | 405 | Perfil próprio | salva campos |
| [`SERVER_SAVE_APP_SETTINGS`](commands/SERVER_SAVE_APP_SETTINGS.md) | 36 | Configurações | salva configurações |
| [`SERVER_UPDATE_LOCATION`](commands/SERVER_UPDATE_LOCATION.md) | 4 | Localização | atualiza geolocalização |
| [`SERVER_SEND_USER_REPORT`](commands/SERVER_SEND_USER_REPORT.md) | 70 | Segurança | denúncia |
| [`SERVER_DELETE_ACCOUNT`](commands/SERVER_DELETE_ACCOUNT.md) | 43 | Conta | apaga a conta |

### Por seção (observados × referenciados estaticamente)

### Sessão, startup e conta — 1 observados, 34 só estáticos

Observados: [`SERVER_APP_STARTUP`](commands/SERVER_APP_STARTUP.md) (2)

Referenciados no JS (não executados): `SERVER_REGISTRATION` (21), [`SERVER_DELETE_ACCOUNT`](commands/SERVER_DELETE_ACCOUNT.md) (43), `SERVER_SIGNOUT` (44), `SERVER_GET_LANGUAGES` (65), `SERVER_GET_TERMS` (76), `SERVER_UPDATE_SESSION` (199), `SERVER_SET_LOCALE` (230), `SERVER_GET_DELETE_ACCOUNT_INFO` (338), `SERVER_GET_CAPTCHA` (340), `SERVER_CAPTCHA_ATTEMPT` (342), `SERVER_LOGIN_BY_EXTERNAL_PROVIDER` (370), `SERVER_GET_DELETE_ACCOUNT_ALTERNATIVES` (399), `SERVER_DELETE_ACCOUNT_ALTERNATIVE` (401), `SERVER_RESEND_CONFIRMATION_EMAIL` (462), `SERVER_GET_PRODUCT_TERMS_BY_PAYMENT_PRODUCT` (490), `SERVER_SWITCH_REGISTRATION_LOGIN` (511), `SERVER_GET_SECURITY_PAGE` (523), `SERVER_GET_DEEP_LINK` (599), `SERVER_START_SECURITY_WALKTHROUGH` (623), `SERVER_AB_TEST_HITS` (635), `SERVER_VALIDATE_PHONE_NUMBER` (640), `SERVER_SUBMIT_PHONE_NUMBER` (678), `SERVER_SUBMIT_EMAIL` (694), `SERVER_CHECK_PHONE_CALL` (714), `SERVER_SCREEN_STORY_FLOW_ACTION` (723), `SERVER_GET_TIME_SETTINGS` (778), `SERVER_CHECK_VERIFICATION_PIN` (968), `SERVER_WARNING_ACKNOWLEDGED` (977), `SERVER_PASSKEY_REGISTRATION_START` (980), `SERVER_PASSKEY_REGISTRATION_CREDENTIAL` (982), `SERVER_PASSKEY_AUTHORIZATION_START` (984), `SERVER_PASSKEY_AUTHORIZATION_CREDENTIAL` (986), `SERVER_SEND_ARKOSE_TOKEN` (1014), `SERVER_SEND_ARKOSE_ENCRYPTED_DATA` (1029)

### Localização — 0 observados, 5 só estáticos

Referenciados no JS (não executados): [`SERVER_UPDATE_LOCATION`](commands/SERVER_UPDATE_LOCATION.md) (4), `SERVER_SEARCH_LOCATIONS` (29), `SERVER_GET_CITY` (309), `SERVER_GET_COUNTRIES` (410), `SERVER_GET_REGIONS` (412)

### Configurações — 3 observados, 4 só estáticos

Observados: [`SERVER_GET_APP_SETTINGS`](commands/SERVER_GET_APP_SETTINGS.md) (34), [`SERVER_NOTIFICATION_CONFIRMATION`](commands/SERVER_NOTIFICATION_CONFIRMATION.md) (159), [`SERVER_GET_COMMON_SETTINGS`](commands/SERVER_GET_COMMON_SETTINGS.md) (398)

Referenciados no JS (não executados): [`SERVER_SAVE_APP_SETTINGS`](commands/SERVER_SAVE_APP_SETTINGS.md) (36), `SERVER_FEEDBACK_FORM` (73), `SERVER_GET_WHATS_NEW` (396), `SERVER_SURVEY_SUBMIT` (450)

### Listas / conexões / pessoas por perto / curtidas / visitantes — 3 observados, 4 só estáticos

Observados: [`SERVER_REQUEST_PERSON_NOTICE`](commands/SERVER_REQUEST_PERSON_NOTICE.md) (157), [`SERVER_GET_USER_LIST`](commands/SERVER_GET_USER_LIST.md) (245), [`SERVER_GET_POPULARITY`](commands/SERVER_GET_POPULARITY.md) (418)

Referenciados no JS (não executados): [`SERVER_ADD_PERSON_TO_FOLDER`](commands/SERVER_ADD_PERSON_TO_FOLDER.md) (63), [`SERVER_VISITING_SOURCE`](commands/SERVER_VISITING_SOURCE.md) (150), [`SERVER_SECTION_USER_ACTION`](commands/SERVER_SECTION_USER_ACTION.md) (259), [`SERVER_USER_ACTION`](commands/SERVER_USER_ACTION.md) (541)

### Verificação e segurança — 0 observados, 6 só estáticos

Referenciados no JS (não executados): `SERVER_GET_REPORT_TYPES` (68), [`SERVER_SEND_USER_REPORT`](commands/SERVER_SEND_USER_REPORT.md) (70), `SERVER_USER_VERIFIED_GET` (260), `SERVER_USER_VERIFY` (262), `SERVER_USER_REMOVE_VERIFY` (264), `SERVER_SET_VERIFICATION_ACCESS_RESTRICTIONS` (507)

### Encontros e busca — 2 observados, 4 só estáticos

Observados: [`SERVER_GET_ENCOUNTERS`](commands/SERVER_GET_ENCOUNTERS.md) (81), [`SERVER_GET_SEARCH_SETTINGS`](commands/SERVER_GET_SEARCH_SETTINGS.md) (502)

Referenciados no JS (não executados): [`SERVER_ENCOUNTERS_VOTE`](commands/SERVER_ENCOUNTERS_VOTE.md) (80), [`SERVER_SAVE_SEARCH_SETTINGS`](commands/SERVER_SAVE_SEARCH_SETTINGS.md) (503), `SERVER_USER_SUBSTITUTE_ACTION` (582), `SERVER_GET_USER_SUBSTITUTE` (696)

### Perfil (próprio e de terceiros), fotos, interesses — 2 observados, 30 só estáticos

Observados: [`SERVER_GET_PERSON_PROFILE_EDIT_FORM`](commands/SERVER_GET_PERSON_PROFILE_EDIT_FORM.md) (377), [`SERVER_GET_USER`](commands/SERVER_GET_USER.md) (403)

Referenciados no JS (não executados): `SERVER_GET_ALBUM` (86), `SERVER_UPLOAD_PHOTO` (93), `SERVER_DELETE_PHOTO` (117), `SERVER_INTERESTS_GROUPS_GET` (231), `SERVER_INTERESTS_GET` (233), `SERVER_INTERESTS_UPDATE` (236), `SERVER_INTERESTS_CREATE` (238), `SERVER_IMAGE_ACTION` (329), `SERVER_GET_MODERATED_PHOTOS` (352), `SERVER_ACKNOWLEDGE_MODERATED_PHOTOS` (354), `SERVER_GET_EXTERNAL_PROVIDERS` (362), `SERVER_START_EXTERNAL_PROVIDER_IMPORT` (364), `SERVER_CHECK_EXTERNAL_PROVIDER_IMPORT_PROGRESS` (366), `SERVER_FINISH_EXTERNAL_PROVIDER_IMPORT` (367), `SERVER_ORDER_ALBUM_PHOTOS` (392), [`SERVER_SAVE_USER`](commands/SERVER_SAVE_USER.md) (405), `SERVER_MOVE_PHOTO` (426), `SERVER_GET_EXTERNAL_PROVIDER_IMPORTED_DATA` (481), `SERVER_VALIDATE_USER_FIELD` (488), `SERVER_MULTI_UPLOAD_PHOTO` (495), `SERVER_UNLINK_EXTERNAL_PROVIDER` (533), `SERVER_GET_EXPERIENCE_FORM` (608), `SERVER_EXPERIENCE_ACTION` (616), `SERVER_LINK_EXTERNAL_PROVIDER_AND_RELOAD_ONBOARDING` (633), `SERVER_SEARCH_INTERESTS` (751), `SERVER_ACKNOWLEDGE_CONTENT_REMOVED` (1008), `SERVER_PHOTO_BLUR_CHOICE` (1010), `SERVER_APPEAL_CONTENT_REMOVED` (1011), `SERVER_ACKNOWLEDGE_CONTENT_REMOVED_BY_ID` (1012), `SERVER_RES_ICR_SUBMIT_APPEAL` (1028)

### Chat — 0 observados, 11 só estáticos

Referenciados no JS (não executados): [`SERVER_OPEN_CHAT`](commands/SERVER_OPEN_CHAT.md) (102), [`SERVER_SEND_CHAT_MESSAGE`](commands/SERVER_SEND_CHAT_MESSAGE.md) (104), [`SERVER_GET_CHAT_MESSAGES`](commands/SERVER_GET_CHAT_MESSAGES.md) (279), `SERVER_DELETE_CHAT_MESSAGE` (373), `SERVER_ACCESS_REQUEST` (509), `SERVER_ACCESS_RESPONSE` (510), `SERVER_GET_QUESTIONS` (537), [`SERVER_CHAT_MESSAGE_READ`](commands/SERVER_CHAT_MESSAGE_READ.md) (555), `SERVER_CHAT_MESSAGE_ACTION` (606), `SERVER_UPDATE_CHAT_MESSAGE` (705), `SERVER_UPDATE_CHAT_PRIVATE_DETECTOR` (737)

### Pagamentos, créditos e presentes — 5 observados, 16 só estáticos

Observados: [`SERVER_GET_PRODUCT_LIST`](commands/SERVER_GET_PRODUCT_LIST.md) (165), [`SERVER_GET_PAYMENT_SETTINGS`](commands/SERVER_GET_PAYMENT_SETTINGS.md) (182), [`SERVER_CHECK_BALANCE`](commands/SERVER_CHECK_BALANCE.md) (573), [`SERVER_GET_CONTEXTUAL_PAYWALL`](commands/SERVER_GET_CONTEXTUAL_PAYWALL.md) (630), [`SERVER_SYNC_INSTANT_PAYWALLS`](commands/SERVER_SYNC_INSTANT_PAYWALLS.md) (749)

Referenciados no JS (não executados): `SERVER_PURCHASE_RECEIPT` (154), `SERVER_PURCHASE_TRANSACTION` (166), `SERVER_UNSUBSCRIBE_CREDITS_AUTO_TOPUP` (195), `SERVER_REMOVE_STORED_CC` (197), `SERVER_GET_GIFT_PRODUCT_LIST` (443), `SERVER_PURCHASED_GIFT_ACTION` (445), `SERVER_PAYMENT_UNSUBSCRIBE` (464), `SERVER_GET_PROMOTED_VIDEO` (470), `SERVER_GET_SPP_PROMO` (472), `SERVER_PAYMENT_SETTINGS_REMOVE_MSISDN` (492), `SERVER_GET_PRODUCT_EXPLANATION` (493), `SERVER_GET_INSTANT_PAYWALL` (627), `SERVER_GET_INSTANT_PAYWALLS` (628), `SERVER_GET_CONTEXTUAL_ONE_CLICK_PAYWALL` (644), `SERVER_VALIDATE_PURCHASE` (738), `SERVER_GET_PLAID_INSTITUTIONS` (889)

### Promo, recursos e telemetria — 4 observados, 3 só estáticos

Observados: [`SERVER_APP_STATS`](commands/SERVER_APP_STATS.md) (278), [`SERVER_GET_NEXT_PROMO_BLOCKS`](commands/SERVER_GET_NEXT_PROMO_BLOCKS.md) (460), [`SERVER_GET_PROMO_BLOCKS`](commands/SERVER_GET_PROMO_BLOCKS.md) (583), [`SERVER_GET_RESOURCES`](commands/SERVER_GET_RESOURCES.md) (667)

Referenciados no JS (não executados): `SERVER_PROMO_INVITE_CLICK` (214), `SERVER_GET_SOCIAL_SHARING_PROVIDERS` (358), `SERVER_PROMO_ACCEPTED` (402)
