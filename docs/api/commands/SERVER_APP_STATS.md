# SERVER_APP_STATS

**Status:** observado em tráfego (27 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_APP_STATS` |
| `message_type` (request) | **278** (header `X-Message-type: 278`) |
| campo no `body[0]` | `server_app_stats` |
| tipo protobuf do request | `badoo.bma.ServerAppStats` |
| `message_type` da resposta (envelope) | 387 (`CLIENT_ACKNOWLEDGE_COMMAND`) |
| corpos (`body[].message_type`) na resposta | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| páginas / ações que disparam | `/people-nearby`, `/connections` e outras: estatística de UI disparada pelo front. |
| efeito colateral | telemetria (registra evento de estatística no servidor; não afeta terceiros) |

## O que faz

Telemetria. Observado só `common_stats {event:2, source:21, context:3}` repetido várias vezes. O JS também manda `start_source` (`new Ay(278,{start_source})`). A resposta é `CLIENT_ACKNOWLEDGE_COMMAND` (387).

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 278,
      "server_app_stats": {
        "common_stats": {
          "event": 2,
          "source": 21,
          "context": 3
        }
      }
    }
  ],
  "message_id": 1,
  "message_type": 278,
  "version": 1,
  "is_background": false
}
```

_(+6 variantes com diferenças pequenas, como `message_id` e listas de ids)_

### Schema completo de `ServerAppStats` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `start_source` | opt | message `ServerAppStatsStartSource` |  |
| `tn_source` | opt | message `TrustedNetworkStats` |  |
| `offerwall_source` | opt | message `OfferwallStats` |  |
| `sharing_stats` | opt | message `SharingStats` |  |
| `registration_stats` | opt | message `RegistrationStats` |  |
| `star_rating_stats` | opt | message `StarRatingStats` |  |
| `spotlight_stats` | opt | message `SpotlightStats` |  |
| `invite_stats` | opt | message `InviteStats` |  |
| `permission_acceptance_stats` | opt | message `PermissionAcceptanceStats` |  |
| `verification_stats` | opt | message `VerificationStats` |  |
| `rush_hour_stats` | opt | message `RushHourStats` |  |
| `image_stats` | rep | message `ImageStats` |  |
| `server_response_invalid_stats` | opt | message `ServerResponseInvalidStats` |  |
| `video_stats` | opt | message `VideoStats` |  |
| `in_app_notification_stats` | opt | message `InAppNotificationStats` |  |
| `promo_banner_stats` | opt | message `PromoBannerStats` |  |
| `client_notification_stats` | opt | message `ClientNotificationStats` |  |
| `vip_stats` | opt | message `VipStats` |  |
| `facebook_like_stats` | opt | message `FacebookLikeStats` |  |
| `common_stats` | opt | message `CommonStats` | sim |
| `promoted_video_stats` | opt | message `PromotedVideoStats` |  |
| `initial_chat_screen_stats` | opt | message `InitialChatScreenStats` |  |
| `browser_push_stats` | opt | message `BrowserPushStats` |  |
| `dwarfs_stats` | opt | message `DwarfsStats` |  |
| `united_friends_stats` | opt | message `UnitedFriendsStats` |  |
| `show_mobile_app_ovl_stats` | opt | message `ShowMobileAppOvlStats` |  |
| `phonecall_verification_stats` | opt | message `PhonecallVerificationStats` |  |
| `credits_from_friends_stats` | opt | message `CreditsFromFriendsStats` |  |
| `cloud_push_notification_stats` | rep | message `CloudPushNotificationStats` |  |
| `questions_stats` | opt | message `QuestionsStats` |  |
| `map_source_stats` | opt | message `MapSourceStats` |  |
| `profile_long_view_stats` | opt | message `ProfileLongViewStats` |  |
| `onboarding_page_stats` | opt | message `OnboardingPageStats` |  |
| `client_whats_new_stats` | opt | message `ClientWhatsNewStats` |  |
| `appsflyer_tracking_params` | rep | message `ReferralTrackingParam` |  |
| `ads_stats` | opt | message `AdvertisementStats` |  |
| `unauthorised_screen_stats` | opt | message `UnauthorisedScreenStats` |  |
| `folder_filter_stats` | opt | message `FolderFilterStats` |  |
| `cloud_push_settings_stats` | opt | message `CloudPushSettingsStats` |  |
| `photo_upload_stats` | opt | message `PhotoUploadStats` |  |
| `security_walkthrough_stats` | opt | message `SecurityWalkthroughStats` |  |
| `tooltip_stats` | rep | message `TooltipStats` |  |
| `livestream_record_stats` | opt | message `LivestreamRecordStats` |  |
| `livestream_delivery_time_stats` | opt | message `LivestreamDeliveryTimeStats` |  |
| `screen_stats` | opt | message `UIScreenStats` |  |
| `instant_paywall_stats` | opt | message `InstantPaywallStats` | sim |
| `audio_upload_stats` | opt | message `AudioUploadStats` |  |
| `http_url_stats` | opt | message `HttpUrlStats` |  |
| `ub_stats` | opt | string |  |
| `gesture_recognition_stats` | opt | message `GestureRecognitionStats` |  |
| `app_settings_menu_item_stats` | opt | message `AppSettingsMenuItemStats` |  |
| `bs_stats` | opt | int32 |  |
| `live_video_stats` | opt | message `LiveVideoStats` |  |
| `live_video_error_stats` | opt | message `LiveVideoErrorStats` |  |
| `installed_apps_stats` | opt | message `InstalledAppsStats` |  |
| `own_profile_tab_stats` | opt | message `OwnProfileTabStats` |  |
| `paywall_interaction_stats` | opt | message `PaywallInteractionStats` | sim |
| `d_stats` | opt | string |  |
| `timestamp` | opt | int64 |  |
| `apple_purchase_error` | opt | message `ApplePurchaseError` |  |
| `apple_music_api_stats` | opt | message `AppleMusicApiStats` |  |
| `apple_music_playback_stats` | opt | message `AppleMusicPlaybackStats` |  |
| `purchase_error` | opt | message `PurchaseError` |  |
| `metric_kit_metric_data_availability_stats` | opt | message `MetricKitMetricDataAvailabilityStats` |  |
| `firebase_tracking_params` | rep | message `ReferralTrackingParam` |  |
| `chat_media_viewing_stats` | opt | message `ChatMediaViewingStats` |  |
| `compliments_stats` | opt | message `ComplimentsStats` |  |
| `push_token_confirmation` | opt | message `PushTokenConfirmation` |  |
| `tab_view_stats` | opt | message `TabViewStats` |  |
| `ml_model_inference_stats` | opt | message `MlModelInferenceStats` |  |
| `match_screen_stats` | opt | message `MatchScreenStats` |  |
| `google_ucb_eea_api_stats` | opt | message `GoogleUcbEeaApiStats` |  |
| `advertising_tracking_params` | rep | message `GenericParam` |  |
| `google_pay_sdk_stats` | opt | message `GooglePaySdkStats` |  |
| `bapi_echo_service_stats` | opt | message `BapiEchoServiceStats` |  |
| `acdc_stats` | opt | message `ACDCStats` |  |
| `ai_hardware_stats` | opt | message `AIHardwareStats` |  |
| `message_moderation_consent_stats` | opt | message `MessageModerationConsentStats` |  |
| `contacts_picker_stats` | opt | message `ContactsPickerStats` |  |
| `experimental_live_photo_stats` | opt | message `ExperimentalLivePhotoStats` |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 387,
 "version": 1,
 "message_id": 0,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "message_type": 387
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
