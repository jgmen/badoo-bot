# SERVER_SAVE_APP_SETTINGS

**Status:** **observado** (sessão 4, 2026-11-13: alternou `interface_sound` para `false` e de volta para `true`; todos os escalares conferidos iguais ao original).

## Resultado real (sessão 4)

**Confirmado:** basta enviar só os campos alterados (`app_settings {interface_sound:false}`). A resposta é o envelope **35** `CLIENT_APP_SETTINGS`, com o `app_settings` completo e atualizado. `SERVER_GET_APP_SETTINGS` (34) devolve os mesmos 35 campos escalares (`notify_*`, `email_*`, `privacy_*`, `hide_account`, `interface_language`…). Use-o para guardar o estado antes e conferir depois.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SAVE_APP_SETTINGS` |
| `message_type` (request) | **36** |
| campo no `body[0]` | `app_settings` |
| tipo protobuf do request | `badoo.bma.AppSettings` |
| resposta(s) esperada(s) | 35 `CLIENT_APP_SETTINGS` |
| seção | Configurações |
| onde está no JS | `startup.*.js` / `app-init.*.js`, model `AppSettings` (`set:{message:36,response:35}`) |
| efeito colateral | Altera a configuração da conta. Não executado. |

## O que faz

Salva configurações da conta (notificações, privacidade, modo invisível…). O body é `app_settings` (`badoo.bma.AppSettings`), o mesmo tipo lido em `SERVER_GET_APP_SETTINGS`. **Inferido:** envia só os campos alterados.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 36,
      "app_settings": {
        "$gpb": "badoo.bma.AppSettings",
        "…": "campos alterados"
      }
    }
  ],
  "message_id": 18,
  "message_type": 36,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `AppSettings` (bundle)

| campo | label | tipo | |
|---|---|---|
| `interface_language` | opt | int32 |
| `interface_sound` | opt | bool |
| `interface_metric` | opt | bool |
| `notify_messages` | opt | bool |
| `notify_visitors` | opt | bool |
| `notify_want_you` | opt | bool |
| `notify_mutual` | opt | bool |
| `privacy_show_distance` | opt | bool |
| `notify_alerts` | opt | bool |
| `privacy_show_online_status` | opt | bool |
| `email_messages` | opt | bool |
| `email_gifts` | opt | bool |
| `email_alerts` | opt | bool |
| `email_news` | opt | bool |
| `email_matches` | opt | bool |
| `email_visitors` | opt | bool |
| `notify_photoratings` | opt | bool |
| `email_photoratings` | opt | bool |
| `notify_favorites` | opt | bool |
| `email_favorites` | opt | bool |
| `verification_hide_details` | opt | bool |
| `verification_only_verified_messages` | opt | bool |
| `use_secure_connection` | opt | bool |
| `only_social_network_chat` | opt | bool |
| `confirmation_text_for_reset_nt` | opt | string |
| `privacy_show_in_search_results` | opt | bool |
| `privacy_show_in_public_search` | opt | bool |
| `privacy_show_in_hot_list` | opt | bool |
| `notify_bumped_into` | opt | bool |
| `privacy_bumped_into` | opt | bool |
| `privacy_is_visible_for_auth_only` | opt | bool |
| `hide_account` | opt | bool |
| `let_other_users_share_my_profile` | opt | bool |
| `in_app_notify_people_online` | opt | bool |
| `privacy_show_only_to_people_i_like_or_visit` | opt | bool |
| `privacy_vote_only_on_friends_already_on_badoo` | opt | bool |
| `privacy_enable_secret_comments` | opt | bool |
| `skip_upload_rules_alert` | opt | bool |
| `skip_non_moderated_alert` | opt | bool |
| `notify_gifts` | opt | bool |
| `notify_friend_request` | opt | bool |
| `email_friend_request` | opt | bool |
| `email_bumped_into` | opt | bool |
| `email_want_you` | opt | bool |
| `privacy_conceal_my_presence` | opt | bool |
| `privacy_dont_list_me` | opt | bool |
| `privacy_dont_show_spp` | opt | bool |
| `facebook_notify` | opt | bool |
| `notification_settings` | rep | message `NotificationSetting` |
| `privacy_allow_search_by_email` | opt | bool (default True) |
| `menu` | opt | message `AppSettingsMenu` |
| `privacy_enable_targeted_ads` | opt | bool |
| `enabled_game_modes` | rep | message `EnabledGameMode` |
| `privacy_show_me_in_lookalikes` | opt | bool |
| `privacy_ads_state` | opt | enum `AppSettingState` |
| `notifications_menu` | opt | message `AppSettingsMenu` |
| `invisible_mode` | opt | message `AppSetting` |
| `privacy_hide_my_name` | opt | bool |
| `privacy_show_gender` | opt | bool |
| `confirmations` | rep | message `PromoBlock` |
| `payment_settings` | rep | message `PaymentSettings` |
| `screen_context` | opt | message `ScreenContext` |
| `privacy_collect_installed_apps` | opt | bool |
| `billing_email` | opt | string |
| `show_advertisement_tracking_menu` | opt | bool |
| `personalised_privacy_settings_section` | opt | message `AppSettingsMenuSection` |
| `show_your_life_in_bff_profile` | opt | bool |
| `show_your_interests_in_bff_profile` | opt | bool |
| `show_your_relationship_in_bff_profile` | opt | bool |
| `photo_enhancement_enabled` | opt | bool |
| `autoplay_video_settings` | opt | message `VideoAutoplaySettings` |
| `privacy_show_current_location` | opt | message `AppSetting` |
| `bumble_spotlight_automatic_activation` | opt | message `AppSetting` |
| `astrology_cosmic_connections` | opt | message `AppSetting` |
| `privacy_device_has_passkey` | opt | bool |
| `browsing_location_settings` | opt | message `BrowsingLocationSettings` |
| `context` | opt | enum `ClientSource` (default 25) |  |
