# SERVER_APP_STARTUP

**Status:** observado em tráfego (31 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_APP_STARTUP` |
| `message_type` (request) | **2** (header `X-Message-type: 2`) |
| campo no `body[0]` | `server_app_startup` |
| tipo protobuf do request | `badoo.bma.ServerAppStartup` |
| `message_type` da resposta (envelope) | 6004 (`CLIENT_RESPONSE`) |
| corpos (`body[].message_type`) na resposta | 3 `CLIENT_STARTUP`, 17 `CLIENT_LOGIN_SUCCESS`, 35 `CLIENT_APP_SETTINGS`, 158 `CLIENT_NOTIFICATION`, 379 `CLIENT_COMMON_SETTINGS`, 383 `CLIENT_COMET_CONFIG`, 387 `CLIENT_ACKNOWLEDGE_COMMAND`, 687 `CLIENT_SCREEN_STORY`, 692 `CLIENT_SESSION_CHANGED`, 693 `CLIENT_CURRENT_USER` |
| páginas / ações que disparam | Toda carga de página do SPA (bootstrap). É a primeira chamada, feita por XHR cru em `main.*.js`, antes do app carregar. |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Abre/retoma a sessão e devolve tudo o que o app precisa no boot: usuário logado, configurações, A/B tests, configuração de comet (push) etc. O corpo **não tem `$gpb`** e começa com `{"version":1,"message_type":2,"message_id":1,...}`, porque é montado à mão no bootstrap e não pela classe `GpbMessagePlain` (veja `../x-pingback.md`). O pingback é calculado sobre esse texto.

A resposta vem sempre embrulhada em `CLIENT_RESPONSE` (6004), com vários `body[]`:

| body.message_type | campo | conteúdo (observado) |
|---|---|---|
| 3 `CLIENT_STARTUP` | `client_startup` | configuração do cliente, features habilitadas |
| 379 `CLIENT_COMMON_SETTINGS` | `client_common_settings` | flags/experimentos |
| 17 `CLIENT_LOGIN_SUCCESS` | `client_login_success` | `user_info` com o usuário logado, projetado pelos ids de `user_field_filter_client_login_success` (email, telefone, nome, idade… **dados pessoais**) |
| 687 `CLIENT_SCREEN_STORY` | `client_screen_story` | telas de onboarding |
| 692 `CLIENT_SESSION_CHANGED` | `client_session_changed` | info da sessão |
| 693 `CLIENT_CURRENT_USER` | `user` | usuário corrente |
| 35 `CLIENT_APP_SETTINGS` | `app_settings` | igual a `SERVER_GET_APP_SETTINGS` |
| 387 `CLIENT_ACKNOWLEDGE_COMMAND` | — | ack |
| 383 `CLIENT_COMET_CONFIG` | `comet_configuration` | configuração do canal de push |
| 158 `CLIENT_NOTIFICATION` | `client_notification` | às vezes; tooltips/notificações |

`supported_minor_features`, `supported_features` e `supported_promo_blocks` declaram ao servidor o que este cliente sabe renderizar. **Inferido:** se esses valores mudarem, o servidor muda o que devolve.

**Confirmado (sessão 6, 2026-11-17):** `supported_minor_features` muda o que outros comandos devolvem na mesma sessão. Com `MinorFeature` `39, 674, 675, 725` o `SERVER_GET_SEARCH_SETTINGS` passa a devolver o formulário do cliente oficial (14 filtros, nenhum travado, distância numérica em km); o papel de cada flag está em `SERVER_SAVE_SEARCH_SETTINGS.md`. Sem essas flags o servidor devolve o formulário legado (7 filtros, 4 travados, distância em valores fixos) e os filtros estendidos salvos **não são aplicados**. O cliente web oficial (`app_version 6.2928.0`) envia 235 flags; o `supported_features` dele é idêntico ao do projeto, e a versão do app não altera o resultado. Detalhes em [`SERVER_SAVE_SEARCH_SETTINGS.md`](SERVER_SAVE_SEARCH_SETTINGS.md#sessão-6-2026-11-17-filtros-avançados-funcionam-na-conta-grátis--observado-no-cliente-oficial).

Também observado: um startup **sem o campo `user_agent`** no corpo é respondido com envelope 124 (`CLIENT_SESSION_FAILED`). O cliente oficial captura também envia `open_udid`, `device_info`, `start_source`, `is_cold_start`, `supported_screens`, `supported_promo_blocks` e outros; nenhum deles foi necessário para os filtros.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "version": 1,
  "message_type": 2,
  "message_id": 1,
  "body": [
    {
      "message_type": 2,
      "server_app_startup": {
        "$gpb": "badoo.bma.ServerAppStartup",
        "open_udid": "<REDACTED>",
        "screen_height": 0,
        "screen_width": 0,
        "app_version": "6.2925.0",
        "locale": "en-us",
        "system_locale": "en-US",
        "language": 0,
        "user_agent": "Mozilla/5.0 (X11; Linux x86_64) … Chrome/136.0.0.0 Safari/537.36",
        "can_send_sms": false,
        "external_provider_redirect_url": "https://usc1.badoo.com/cb.html",
        "a_b_testing_settings": {
          "…": "(1 chaves omitidas)"
        },
        "app_platform_type": 4,
        "app_product_type": 100,
        "app_build": "Webapp",
        "app_name": "BMA/Webapp",
        "app_domain": "com.badoo.usc1",
        "external_provider_apps": ["…"],
        "user_field_filter_client_login_success": {
          "…": "(1 chaves omitidas)"
        },
        "user_field_filter_chat_message_from": {
          "…": "(1 chaves omitidas)"
        },
        "build_configuration": 2,
        "start_source": {
          "…": "(4 chaves omitidas)"
        },
        "supported_minor_features": ["…"],
        "supported_features": ["…"],
        "supported_promo_blocks": ["…"],
        "supported_notifications": ["…"],
        "supported_onboarding_types": ["…"],
        "supported_payment_providers": ["…"],
        "supported_screens": ["…"],
        "supported_user_substitutes": ["…"],
        "hotpanel_session_id": "<REDACTED>",
        "photo_size_config": {
          "…": "(2 chaves omitidas)"
        },
        "device_info": {
          "…": "(3 chaves omitidas)"
        },
        "verification_provider_support": ["…"],
        "dev_features": ["…"],
        "build_fingerprint": "6.2925.0",
        "time_settings": {
          "…": "(1 chaves omitidas)"
        },
        "is_cold_start": true
      }
    }
  ],
  "is_background": false
}
```

_(+30 variantes com diferenças pequenas, como `message_id` e listas de ids)_

## Campos do request (observado/inferido)

| campo | valor observado | significado |
|---|---|---|
| `open_udid` | UUID por navegador | id do dispositivo (**segredo**; parece ser estável por perfil) |
| `app_version` | `6.2925.0` | build do front |
| `app_platform_type` | 4 | web (inferido) |
| `app_product_type` | 100 | Badoo (inferido) |
| `app_build` / `app_name` / `app_domain` | `Webapp` / `BMA/Webapp` / `com.badoo.usc1` | identificação do cliente. O `app_domain` contém o host regional |
| `user_field_filter_client_login_success.projection` | `[200,230,290,210,220,310,10,340,311,40,20,490]` | campos do usuário logado devolvidos em `client_login_success` |
| `user_field_filter_chat_message_from.projection` | `[200,230,330]` | campos do remetente em mensagens de chat que chegam por push |
| `start_source.current_url` | URL da página | página de entrada |
| `build_configuration` | 2 | produção (inferido) |

### Schema completo de `ServerAppStartup` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `app_version` | req | string | sim |
| `app_build` | opt | string | sim |
| `user_agent` | req | string | sim |
| `screen_height` | req | int32 | sim |
| `screen_width` | req | int32 | sim |
| `language` | req | int32 | sim |
| `locale` | opt | string | sim |
| `app_name` | opt | string | sim |
| `country_code` | opt | string |  |
| `device_id` | opt | string |  |
| `session_id` | opt | string |  |
| `background_session` | opt | bool |  |
| `app_type` | opt | string |  |
| `user_id` | opt | string |  |
| `referrer` | opt | string |  |
| `supported_payment_providers` | rep | enum `PaymentProviderType` | sim |
| `affiliate` | opt | string |  |
| `timezone_location` | opt | string |  |
| `timezone_gmt_offset` | opt | int32 |  |
| `sms_verification_code` | opt | string |  |
| `invcred_id` | opt | string |  |
| `open_udid` | opt | string | sim |
| `imsi` | opt | string |  |
| `deactivate_other_user` | opt | bool |  |
| `can_send_sms` | opt | bool | sim |
| `hon_badoo_continue_url` | opt | string |  |
| `vendor_id` | opt | string |  |
| `advertising_id` | opt | string |  |
| `a_b_testing_settings` | opt | message `ABTestingSettings` | sim |
| `access_token` | opt | string | sim |
| `radio_type` | opt | enum `RadioType` |  |
| `build_configuration` | opt | enum `BuildConfiguration` | sim |
| `aps_token` | opt | string |  |
| `device_regid` | opt | string |  |
| `ms_push_channel_uri` | opt | string |  |
| `android_id` | opt | string |  |
| `mcc` | opt | string |  |
| `mnc` | opt | string |  |
| `msisdn` | opt | string |  |
| `supported_minor_features` | rep | enum `MinorFeature` | sim |
| `supported_features` | rep | enum `FeatureType` | sim |
| `embedded_mobile_web` | opt | bool |  |
| `start_source` | opt | message `ServerAppStatsStartSource` | sim |
| `dev_features` | rep | string | sim |
| `external_provider_redirect_url` | opt | string | sim |
| `native_external_provider_support` | rep | enum `ExternalProviderType` |  |
| `verification_provider_support` | rep | enum `ExternalProviderType` | sim |
| `web_push_config` | opt | message `WebPushConfig` |  |
| `support_client_maps` | opt | bool |  |
| `photo_size_config` | opt | message `PhotoSizeConfig` | sim |
| `user_field_filter_client_login_success` | opt | message `UserFieldFilter` | sim |
| `user_field_filter_chat_message_from` | opt | message `UserFieldFilter` | sim |
| `hotpanel_session_id` | opt | string | sim |
| `supported_notifications` | rep | enum `ClientNotificationType` | sim |
| `app_platform_type` | opt | enum `PlatformType` | sim |
| `app_product_type` | opt | enum `AppProductType` | sim |
| `respond_external_providers_for_contexts` | rep | enum `ExternalProviderContext` |  |
| `device_info` | opt | message `DeviceInfo` | sim |
| `network_operator_name` | opt | string |  |
| `supported_promo_blocks` | rep | message `SupportedPromoBlockTypes` | sim |
| `external_provider_apps` | rep | enum `ExternalProviderType` | sim |
| `lexemes_version` | opt | string |  |
| `connection_info` | opt | message `ConnectionInfo` |  |
| `fingerprint` | opt | string |  |
| `is_first_launch` | opt | bool |  |
| `user_field_filter_webrtc_start_call` | opt | message `UserFieldFilter` |  |
| `time_settings` | opt | message `TimeSettings` | sim |
| `google_advertising_limited_ad_tracking` | opt | bool |  |
| `supported_server_sharing_contexts` | rep | enum `ClientSource` |  |
| `supported_onboarding_types` | rep | enum `OnboardingPageType` | sim |
| `supported_user_substitutes` | rep | message `SupportedUserSubstituteTypes` | sim |
| `acquired_permissions` | rep | enum `PermissionType` |  |
| `appstore_currency` | opt | string |  |
| `appstore_country` | opt | string |  |
| `anonymous_session_id` | opt | string |  |
| `call_id` | opt | string |  |
| `voip_push_token` | opt | string |  |
| `testing_properties` | opt | message `TestingProperties` |  |
| `permissions` | rep | message `PermissionAcceptanceStats` |  |
| `app_domain` | opt | string | sim |
| `hotpanel_device_id` | opt | string |  |
| `cloud_push_settings_stats` | opt | message `CloudPushSettingsStats` |  |
| `appsflyer_device_id` | opt | string |  |
| `web_tracking_params` | rep | message `ReferralTrackingParam` |  |
| `supported_streaming_sdk` | rep | enum `SdkType` |  |
| `wetrend_callback_url` | opt | string |  |
| `cached_resources` | rep | message `Resource` |  |
| `is_cold_start` | opt | bool | sim |
| `supported_screens` | rep | message `UIScreen` | sim |
| `system_locale` | opt | string | sim |
| `current_user_field_filter` | opt | message `UserFieldFilter` |  |
| `supported_landings` | rep | message `Landing` |  |
| `webrtc_client_state` | opt | enum `WebrtcClientState` |  |
| `pin_code` | opt | message `PinCode` |  |
| `supported_rewarded_videos` | rep | message `RewardedVideoRequest` |  |
| `sdk_versions` | rep | message `SdkVersion` |  |
| `conversation_fields_filter` | opt | message `ConversationFieldFilter` |  |
| `is_biometric_login_enabled` | opt | bool |  |
| `build_fingerprint` | opt | string | sim |
| `supported_credit_card_scanners` | rep | enum `CreditCardScannerType` |  |
| `supported_tooltips` | rep | message `SupportedTooltips` |  |
| `google_iap_sku_name` | opt | string |  |
| `google_iap_sku_price` | opt | string |  |
| `google_iap_sku_currency` | opt | string |  |
| `supported_resubscription_flows` | rep | enum `ResubscriptionFlow` |  |
| `is_reconnect_on_change_host` | opt | bool |  |
| `supported_product_list_view_modes` | rep | enum `ProductListViewMode` |  |
| `supported_ad_formats` | rep | enum `AdFormat` |  |
| `supported_direct_ad_contexts` | rep | message `SupportedDirectAdContext` |  |
| `google_iap_sku_price_micros` | opt | int64 |  |
| `firebase_analytics_app_instance_id` | opt | string |  |
| `firebase_installation_id` | opt | string |  |
| `google_services_status` | opt | int32 |  |
| `supported_external_ad_platform_types` | rep | enum `ExternalAdPlatformType` |  |
| `android_keyguard_is_secured` | opt | bool |  |
| `google_billing_country` | opt | message `GoogleBillingCountry` |  |
| `supported_themes` | rep | enum `SeasonalThemingTheme` |  |
| `supported_match_screen_themes` | rep | enum `MatchScreenTheme` |  |
| `update_location` | opt | message `ServerUpdateLocation` |  |
| `get_encounters` | opt | message `ServerGetEncounters` |  |
| `supported_empower_theme_config` | rep | enum `EmpowerThemeConfig` |  |
| `xpi_gates` | rep | string |  |
| `xpi_experiments` | rep | string |  |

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
   "client_startup": {
    "$gpb": "badoo.bma.ClientStartup",
    "host": ["…"],
    "location_services": ["…"],
    "language_id": 0,
    "startup_type": 0,
    "allow_review": true,
    "full_site_url": "<str>",
    "forbid_register_via_sms": false,
    "change_host": {
     "…": "(4 chaves omitidas)"
    },
    "is_push_enabled": false,
    "startup_settings": {
     "…": "(2 chaves omitidas)"
    },
    "platform_id": 0,
    "registration_settings": {
     "…": "(6 chaves omitidas)"
    },
    "time_settings": {
     "…": "(4 chaves omitidas)"
    }
   },
   "message_type": 3,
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
   "client_login_success": {
    "$gpb": "badoo.bma.ClientLoginSuccess",
    "session_id": "<str>",
    "deprecated_new_people": 0,
    "deprecated_new_messages": 0,
    "is_first_login": false,
    "host": ["…"],
    "allow_review": false,
    "user_info": {
     "…": "(17 chaves omitidas)"
    },
    "encrypted_user_id": "<USER_ID>",
    "external_provider_token_refresh": 0
   },
   "client_screen_story": {
    "$gpb": "badoo.bma.ClientScreenStory",
    "presenting_style": 0,
    "screen_story": {
     "…": "(2 chaves omitidas)"
    }
   },
   "client_session_changed": {
    "$gpb": "badoo.bma.ClientSessionChanged",
    "new_session_id": "<str>",
    "is_registration_session": false
   },
   "user": {
    "$gpb": "badoo.bma.User",
    "user_id": "<USER_ID>",
    "projection": ["…"],
    "client_source": 0,
    "access_level": 10,
    "email": "<str>",
    "phone": "<str>",
    "account_confirmed": true,
    "name": "<str>",
    "age": 0,
    "dob": "<str>",
    "gender": 1,
    "is_verified": true,
    "photo_count": 0,
    "video_count": 0,
    "profile_photo": {
     "…": "(9 chaves omitidas)"
    },
    "profile_fields": ["…"]
   },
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
     "…": "(2 chaves omitidas)"
    },
    "privacy_enable_targeted_ads": false,
    "privacy_ads_state": 0,
    "notifications_menu": {
     "…": "(2 chaves omitidas)"
    },
    "privacy_show_gender": false,
    "privacy_device_has_passkey": false,
    "context": 25
   },
   "comet_configuration": {
    "$gpb": "badoo.bma.CometConfiguration",
    "path": "<str>",
    "sequence": "<str>"
   },
   "client_notification": {
    "$gpb": "badoo.bma.ClientNotification",
    "id": "<str>",
    "action": 1,
    "type": 96,
    "blocking": false,
    "tooltip_config": {
     "…": "(3 chaves omitidas)"
    }
   }
  }
 ],
 "responses_count": 9
}
```
