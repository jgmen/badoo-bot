# SERVER_GET_COMMON_SETTINGS

**Status:** observado em tráfego (3 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_COMMON_SETTINGS` |
| `message_type` (request) | **398** (header `X-Message-type: 398`) |
| campo no `body[0]` | — (body só com `message_type`) |
| tipo protobuf do request | — |
| `message_type` da resposta (envelope) | 379 (`CLIENT_COMMON_SETTINGS`) |
| corpos (`body[].message_type`) na resposta | 379 `CLIENT_COMMON_SETTINGS` |
| páginas / ações que disparam | Algumas cargas (`/connections`, `/encounters`, `/credits`). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê configurações comuns e flags de experimento. O body vai sem campo. A resposta é `CLIENT_COMMON_SETTINGS` (379).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 398
    }
  ],
  "message_id": 1,
  "message_type": 398,
  "version": 1,
  "is_background": false
}
```

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 379,
 "version": 1,
 "message_id": 0,
 "object_type": 247,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_common_settings": {
    "$gpb": "badoo.bma.ClientCommonSettings",
    "partner_id": 0,
    "change_host": {
     "…": "(4 chaves omitidas)"
    },
    "language_id": 0,
    "application_features": ["…"],
    "allow_review": true,
    "external_endpoints": ["…"],
    "dev_features": ["…"],
    "user_country": {
     "…": "(7 chaves omitidas)"
    },
    "phone_verification_force_pin": true,
    "server_get_social_friends_connections_period": 0,
    "allow_facebook_like_on_review": true,
    "default_unit_type": 0,
    "language_iso_code": "<str>",
    "max_requested_users_count": 0,
    "required_checks": ["…"],
    "report_long_profile_view_milliseconds": ["…"],
    "encounters_queue_settings": {
     "…": "(4 chaves omitidas)"
    },
    "show_client_whats_new": false,
    "show_server_whats_new": false,
    "freeze_connections_threshold": {
     "…": "(3 chaves omitidas)"
    },
    "freeze_connections_enabled": true,
    "allow_fullscreen_photos_in_other_profiles": true,
    "signin_providers": ["…"],
    "photo_upload_settings": {
     "…": "(4 chaves omitidas)"
    },
    "web_push_init_params": {
     "…": "(5 chaves omitidas)"
    },
    "sdk_integrations": ["…"],
    "video_upload_settings": {
     "…": "(7 chaves omitidas)"
    },
    "badge_in_profile_tab_bar": 0,
    "badge_in_settings": 0,
    "own_profile_settings": {
     "…": "(3 chaves omitidas)"
    },
    "chat_settings": {
     "…": "(5 chaves omitidas)"
    },
    "tooltip_configs": ["…"],
    "livestream_settings": {
     "…": "(5 chaves omitidas)"
    },
    "push_offer_id": "<str>",
    "email_domains": ["…"],
    "date_format": {
     "…": "(4 chaves omitidas)"
    },
    "group_chats_settings": {
     "…": "(4 chaves omitidas)"
    },
    "combined_connections_settings": {
     "…": "(3 chaves omitidas)"
    },
    "live_video_settings": {
     "…": "(4 chaves omitidas)"
    },
    "hide_your_turn_badge_after_sec": 0,
    "max_number_of_login_methods": 0,
    "max_number_of_selected_interests": 0,
    "interests_placeholder": ["…"],
    "snap_camera_settings": ["…"],
    "header_configs": ["…"],
    "is_moderation_consent_required": true,
    "experimental_show_external_ads": true
   },
   "message_type": 379
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
