# SERVER_GET_APP_SETTINGS

**Status:** observado em tráfego (10 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_APP_SETTINGS` |
| `message_type` (request) | **34** (header `X-Message-type: 34`) |
| campo no `body[0]` | — (body só com `message_type`) |
| tipo protobuf do request | — |
| `message_type` da resposta (envelope) | 35 (`CLIENT_APP_SETTINGS`) |
| corpos (`body[].message_type`) na resposta | 35 `CLIENT_APP_SETTINGS` |
| páginas / ações que disparam | `/settings*`, `/people-nearby`. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê as configurações da conta (`AppSettings`: notificações, privacidade etc.). O body vai sem campo, só `{message_type:34}`. A resposta `CLIENT_APP_SETTINGS` (35) traz `app_settings`. O par de escrita é `SERVER_SAVE_APP_SETTINGS` (36), não executado. No JS, o model `AppSettings` declara `{get:{message:34,response:35}, set:{message:36,response:35}}`.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 34
    }
  ],
  "message_id": 1,
  "message_type": 34,
  "version": 1,
  "is_background": false
}
```

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 35,
 "version": 1,
 "message_id": 0,
 "object_type": 30,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "app_settings": {
    "$gpb": "badoo.bma.AppSettings",
    "interface_language": 0,
    "interface_sound": true,
    "interface_metric": true,
    "notify_messages": true,
    "notify_visitors": true,
    "notify_want_you": true,
    "notify_mutual": true,
    "privacy_show_distance": true,
    "notify_alerts": true,
    "privacy_show_online_status": true,
    "email_messages": true,
    "email_gifts": true,
    "email_alerts": false,
    "email_news": false,
    "email_matches": true,
    "email_visitors": true,
    "notify_photoratings": true,
    "email_photoratings": true,
    "notify_favorites": true,
    "email_favorites": true,
    "verification_hide_details": false,
    "verification_only_verified_messages": false,
    "confirmation_text_for_reset_nt": "<str>",
    "hide_account": false,
    "privacy_show_only_to_people_i_like_or_visit": false,
    "skip_non_moderated_alert": false,
    "notify_gifts": true,
    "email_want_you": true,
    "privacy_conceal_my_presence": false,
    "privacy_dont_list_me": false,
    "privacy_dont_show_spp": false,
    "contact_not_interest_action": 0,
    "privacy_allow_search_by_email": true,
    "menu": {
     "$gpb": "badoo.bma.AppSettingsMenu",
     "sections": [
      {
       "$gpb": "badoo.bma.AppSettingsMenuSection",
       "items": [
        {
         "$gpb": "badoo.bma.AppSettingsMenuItem",
         "type": 1,
         "name": "<str>",
         "stats_required": ["…"]
        }
       ]
      }
     ]
    },
    "privacy_enable_targeted_ads": false,
    "privacy_ads_state": 0,
    "notifications_menu": {
     "$gpb": "badoo.bma.AppSettingsMenu",
     "sections": [
      {
       "$gpb": "badoo.bma.AppSettingsMenuSection",
       "items": [
        {
         "$gpb": "badoo.bma.AppSettingsMenuItem",
         "type": 101,
         "name": "<str>",
         "text": "<str>",
         "notification_setting": {
          "…": "(6 chaves omitidas)"
         }
        }
       ]
      }
     ]
    },
    "privacy_show_gender": false,
    "privacy_device_has_passkey": false,
    "context": 25
   },
   "message_type": 35
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
