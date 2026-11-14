# Mensagens protobuf `badoo.bma.*` (geradas)

Gerado por `scripts/extract_proto.py` a partir de `proto.*.js`. **Origem: estática (bundle)**. Números de campo não estão no bundle; a ordem é a de declaração. Os enums aparecem só pelo nome do tipo (os valores numéricos não são publicados no bundle — veja `../enums.md`).

Total: 1410 mensagens.

## ABTest

| campo | label | tipo |
|---|---|---|
| `test_id` | optional | string |
| `variation_id` | optional | string |
| `settings_id` | optional | string |

## ABTestingSettings

| campo | label | tipo |
|---|---|---|
| `tests` | repeated | message `ABTest` |
| `lexeme_tests` | repeated | message `ABTest` |
| `applied_tests` | repeated | message `ABTest` |

## ACDCStats

| campo | label | tipo |
|---|---|---|
| `value_1` | optional | string |

## AIHardwareStats

| campo | label | tipo |
|---|---|---|
| `is_compatible_with_ai_photo_picker` | optional | bool |

## Action

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ActionType` |
| `redirect_page` | optional | message `RedirectPage` |
| `ui_element` | optional | message `UIElement` |
| `permission_type` | optional | enum `PermissionType` |
| `external_provider` | optional | message `ExternalProvider` |

## ActivityCounter

| campo | label | tipo |
|---|---|---|
| `counter_type` | optional | enum `ActivityCounterType` |
| `folder_type` | optional | enum `FolderTypes` |
| `user_id` | optional | string |
| `person_notice_type` | optional | enum `PersonNoticeType` |
| `value` | optional | int32 |

## AdvertisementStats

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `token` | optional | string |

## AiPhotoPickerConfig

| campo | label | tipo |
|---|---|---|
| `max_photos_to_scan_count` | optional | int32 |
| `max_faces_in_photo_to_detect_count` | optional | int32 |
| `min_face_size_to_photo_size_ratio` | optional | float |
| `min_eye_height_to_width_ratio` | optional | float |
| `top_solo_photos_above_median_limit_count` | optional | int32 |
| `top_group_photos_above_median_limit_count` | optional | int32 |
| `min_results_count` | optional | int32 |
| `max_results_count` | optional | int32 |

## Album

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `name` | required | string |
| `owner_id` | required | string |
| `preview_image_id` | optional | string |
| `access_type` | optional | int32 |
| `accessable` | required | bool |
| `adult` | required | bool |
| `requires_moderation` | optional | bool |
| `allow_edit` | optional | bool |
| `count_of_photos` | optional | int32 |
| `instruction` | optional | string |
| `is_upload_forbidden` | optional | bool |
| `photos` | repeated | message `Photo` |
| `album_type` | optional | enum `AlbumType` |
| `access_level` | optional | enum `AlbumAccessLevel` |
| `caption` | optional | string |
| `album_blocker` | optional | message `PromoBlock` |
| `external_provider` | optional | enum `ExternalProviderType` |
| `game_mode` | optional | enum `GameMode` |
| `screen_context` | optional | message `ScreenContext` |

## AlbumAccess

| campo | label | tipo |
|---|---|---|
| `level` | required | enum `AlbumAccessLevel` |
| `error_message` | optional | string |
| `error_title` | optional | string |
| `url` | optional | string |

## AllowUploadCameraVideoConfig

| campo | label | tipo |
|---|---|---|
| `min_length` | optional | int32 |
| `max_length` | optional | int32 |
| `providers` | repeated | message `ExternalProvider` |

## AllowWebrtcCallConfig

| campo | label | tipo |
|---|---|---|
| `dialing_timeout` | optional | int32 |
| `busy_tone_length` | optional | int32 |
| `allow_turn_off_camera` | optional | bool |
| `allow_mute_mic` | optional | bool |
| `max_non_fatal_retries` | optional | int32 |
| `state_polling_period_sec` | optional | int32 |

## AmazonSlot

| campo | label | tipo |
|---|---|---|
| `width` | optional | int32 |
| `height` | optional | int32 |
| `slot_id` | optional | string |

## AnalyticsEvent

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `AnalyticsEventType` |

## AndroidInboxItem

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `text` | optional | string |

## AndroidPushInfo

| campo | label | tipo |
|---|---|---|
| `inbox_items` | repeated | message `AndroidInboxItem` |
| `large_image_urls` | repeated | string |
| `num` | optional | int32 |
| `channel_id` | optional | string |

## AndroidWifi

| campo | label | tipo |
|---|---|---|
| `name` | required | string |
| `ssid` | required | string |
| `signal_strength` | optional | int32 |
| `connected` | optional | bool |
| `timestamp` | optional | int64 |

## Animation

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `format` | optional | enum `AnimationFormat` |
| `area` | optional | enum `AnimationArea` |
| `loops` | optional | int32 |
| `lottie_params` | optional | message `LottieAnimationParams` |

## ApmEventSampling

| campo | label | tipo |
|---|---|---|
| `event_type` | optional | enum `ApmEventType` |
| `sampling_rate` | optional | double |

## AppSetting

| campo | label | tipo |
|---|---|---|
| `state` | optional | enum `AppSettingState` |
| `toggling_options` | repeated | message `TogglingOption` |
| `applied_option` | optional | message `TogglingOption` |
| `toggling_reasons` | repeated | message `TogglingReason` |
| `applied_reason` | optional | message `TogglingReason` |
| `value` | optional | string |
| `name` | optional | string |
| `description` | optional | string |
| `is_new` | optional | bool |

## AppSettingPartnersDetails

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `text` | optional | string |
| `buttons` | repeated | message `CallToAction` |

## AppSettings

| campo | label | tipo |
|---|---|---|
| `interface_language` | optional | int32 |
| `interface_sound` | optional | bool |
| `interface_metric` | optional | bool |
| `notify_messages` | optional | bool |
| `notify_visitors` | optional | bool |
| `notify_want_you` | optional | bool |
| `notify_mutual` | optional | bool |
| `privacy_show_distance` | optional | bool |
| `notify_alerts` | optional | bool |
| `privacy_show_online_status` | optional | bool |
| `email_messages` | optional | bool |
| `email_gifts` | optional | bool |
| `email_alerts` | optional | bool |
| `email_news` | optional | bool |
| `email_matches` | optional | bool |
| `email_visitors` | optional | bool |
| `notify_photoratings` | optional | bool |
| `email_photoratings` | optional | bool |
| `notify_favorites` | optional | bool |
| `email_favorites` | optional | bool |
| `verification_hide_details` | optional | bool |
| `verification_only_verified_messages` | optional | bool |
| `use_secure_connection` | optional | bool |
| `only_social_network_chat` | optional | bool |
| `confirmation_text_for_reset_nt` | optional | string |
| `privacy_show_in_search_results` | optional | bool |
| `privacy_show_in_public_search` | optional | bool |
| `privacy_show_in_hot_list` | optional | bool |
| `notify_bumped_into` | optional | bool |
| `privacy_bumped_into` | optional | bool |
| `privacy_is_visible_for_auth_only` | optional | bool |
| `hide_account` | optional | bool |
| `let_other_users_share_my_profile` | optional | bool |
| `in_app_notify_people_online` | optional | bool |
| `privacy_show_only_to_people_i_like_or_visit` | optional | bool |
| `privacy_vote_only_on_friends_already_on_badoo` | optional | bool |
| `privacy_enable_secret_comments` | optional | bool |
| `skip_upload_rules_alert` | optional | bool |
| `skip_non_moderated_alert` | optional | bool |
| `notify_gifts` | optional | bool |
| `notify_friend_request` | optional | bool |
| `email_friend_request` | optional | bool |
| `email_bumped_into` | optional | bool |
| `email_want_you` | optional | bool |
| `privacy_conceal_my_presence` | optional | bool |
| `privacy_dont_list_me` | optional | bool |
| `privacy_dont_show_spp` | optional | bool |
| `facebook_notify` | optional | bool |
| `notification_settings` | repeated | message `NotificationSetting` |
| `privacy_allow_search_by_email` | optional | bool (default True) |
| `menu` | optional | message `AppSettingsMenu` |
| `privacy_enable_targeted_ads` | optional | bool |
| `enabled_game_modes` | repeated | message `EnabledGameMode` |
| `privacy_show_me_in_lookalikes` | optional | bool |
| `privacy_ads_state` | optional | enum `AppSettingState` |
| `notifications_menu` | optional | message `AppSettingsMenu` |
| `invisible_mode` | optional | message `AppSetting` |
| `privacy_hide_my_name` | optional | bool |
| `privacy_show_gender` | optional | bool |
| `confirmations` | repeated | message `PromoBlock` |
| `payment_settings` | repeated | message `PaymentSettings` |
| `screen_context` | optional | message `ScreenContext` |
| `privacy_collect_installed_apps` | optional | bool |
| `billing_email` | optional | string |
| `show_advertisement_tracking_menu` | optional | bool |
| `personalised_privacy_settings_section` | optional | message `AppSettingsMenuSection` |
| `show_your_life_in_bff_profile` | optional | bool |
| `show_your_interests_in_bff_profile` | optional | bool |
| `show_your_relationship_in_bff_profile` | optional | bool |
| `photo_enhancement_enabled` | optional | bool |
| `autoplay_video_settings` | optional | message `VideoAutoplaySettings` |
| `privacy_show_current_location` | optional | message `AppSetting` |
| `bumble_spotlight_automatic_activation` | optional | message `AppSetting` |
| `astrology_cosmic_connections` | optional | message `AppSetting` |
| `privacy_device_has_passkey` | optional | bool |
| `browsing_location_settings` | optional | message `BrowsingLocationSettings` |
| `context` | optional | enum `ClientSource` (default 25) |

## AppSettingsMenu

| campo | label | tipo |
|---|---|---|
| `sections` | repeated | message `AppSettingsMenuSection` |
| `title` | optional | string |

## AppSettingsMenuItem

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `AppSettingsMenuItemType` |
| `name` | optional | string |
| `text` | optional | string |
| `stats_required` | repeated | enum `CommonStatsEventType` |
| `partners_details` | repeated | message `AppSettingPartnersDetails` |
| `buttons` | repeated | message `CallToAction` |
| `other_text` | optional | string |
| `notification_setting` | optional | message `NotificationSetting` |
| `setting` | optional | message `AppSetting` |

## AppSettingsMenuItemStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `item_type` | optional | enum `AppSettingsMenuItemType` |

## AppSettingsMenuSection

| campo | label | tipo |
|---|---|---|
| `items` | repeated | message `AppSettingsMenuItem` |
| `name` | optional | string |
| `text` | optional | string |
| `buttons` | repeated | message `CallToAction` |

## AppleMusicApiStats

| campo | label | tipo |
|---|---|---|
| `request_type` | optional | enum `AppleMusicRequestType` |
| `status_code` | optional | int32 |
| `error_json` | optional | string |

## AppleMusicPlaybackStats

| campo | label | tipo |
|---|---|---|
| `playback_type` | optional | enum `AppleMusicPlaybackType` |
| `contact_user_id` | optional | string |
| `track_id` | optional | string |
| `is_authorized` | optional | bool |
| `is_passive` | optional | bool |

## AppleOffer

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `key_id` | optional | string |
| `nonce` | optional | string |
| `username` | optional | string |
| `signature` | optional | string |
| `timestamp_ms` | optional | int64 |

## ApplePurchaseError

| campo | label | tipo |
|---|---|---|
| `product_id` | optional | string |
| `offer_id` | optional | string |
| `error_type` | optional | enum `ApplePurchaseErrorType` |
| `error_code` | optional | string |
| `error_message` | optional | string |

## ApplePushInfo

| campo | label | tipo |
|---|---|---|
| `category` | optional | string |
| `message_text` | optional | string |

## AppleReceiptData

| campo | label | tipo |
|---|---|---|
| `receipt_data` | optional | string |

## ApplicationFeature

| campo | label | tipo |
|---|---|---|
| `feature` | optional | enum `FeatureType` (default 0) |
| `enabled` | required | bool |
| `required_action` | optional | enum `ActionType` |
| `display_message` | optional | string |
| `display_title` | optional | string |
| `display_action` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |
| `display_images` | repeated | message `ApplicationFeaturePicture` |
| `block_reason_id` | optional | string |
| `display_comment` | optional | string |
| `goal_progress` | optional | message `GoalProgress` |
| `display_number` | optional | int32 |
| `promo_type` | optional | enum `PromoType` |
| `payment_amount` | optional | int32 |
| `url` | optional | string |
| `credits_for_product` | optional | enum `PaymentProductType` |
| `allow_upload_camera_video_config` | optional | message `AllowUploadCameraVideoConfig` |
| `allow_webrtc_call_config` | optional | message `AllowWebrtcCallConfig` |
| `folder_config` | optional | message `FolderConfig` |
| `show_new_badge` | optional | bool |
| `chat_history_sync_config` | optional | message `ChatHistorySyncConfig` |
| `duration_sec` | optional | int32 |
| `enabled_until` | optional | int64 |
| `folder_history_sync_config` | optional | message `FolderHistorySyncConfig` |
| `flow_id` | optional | string |
| `external_provider` | optional | message `ExternalProvider` |
| `status_text` | optional | string |
| `image_load_optimisation_config` | optional | message `ImageLoadOptimisationConfig` |
| `metric_kit_config` | optional | message `MetricKitConfig` |
| `debug_level` | optional | enum `FeatureDebugLevel` |
| `debug_info` | optional | string |
| `experimental_gender` | optional | enum `SexType` |
| `experimental_request_ids` | optional | string |

## ApplicationFeaturePicture

| campo | label | tipo |
|---|---|---|
| `display_images` | required | string |
| `online_status` | optional | enum `OnlineStatus` |
| `photo_count` | optional | int32 |
| `name` | optional | string |
| `online_status_text` | optional | string |
| `badge_type` | optional | enum `NotificationBadgeType` |
| `photo_id` | optional | string |
| `badge_text` | optional | string |
| `disable_masking` | optional | bool |
| `significance` | optional | enum `PictureSignificance` |
| `video` | optional | message `EmbeddedVideo` |
| `user_id` | optional | string |
| `header` | optional | string |
| `text` | optional | string |
| `animation` | optional | message `Animation` |
| `icon` | optional | enum `IconType` |
| `photo_tip` | optional | message `PhotoTip` |
| `background_color` | optional | int32 |
| `header_color` | optional | int32 |
| `text_color` | optional | int32 |
| `accessibility_text` | optional | string |
| `color` | optional | message `Color` |
| `gradient` | optional | message `Gradient` |
| `badge_icon_id` | optional | string |

## ApplicationMonitoringSamplingConfig

| campo | label | tipo |
|---|---|---|
| `apm_event_sampling` | repeated | message `ApmEventSampling` |
| `traces_sampling_group` | repeated | message `TracesSamplingGroup` |
| `custom_event_sampling` | repeated | message `CustomEventSampling` |

## ArkoseAuthMethod

| campo | label | tipo |
|---|---|---|
| `auth_method` | optional | enum `ExternalProviderType` |
| `timeout` | optional | int32 |
| `api_key` | optional | string |

## ArrayInt64

| campo | label | tipo |
|---|---|---|
| `values` | repeated | int64 |

## ArrayString

| campo | label | tipo |
|---|---|---|
| `values` | repeated | string |

## AskMeAboutHint

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `label` | optional | string |
| `message` | optional | string |

## AskMeAboutHintEntryPoint

| campo | label | tipo |
|---|---|---|
| `selected_hint` | optional | message `AskMeAboutHint` |
| `times_shown` | optional | int32 |
| `max_times_to_show` | optional | int32 |

## Asset

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `AssetType` |
| `url` | optional | string |

## AssetGroup

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `assets` | repeated | message `Asset` |

## AssetRequest

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `type` | optional | enum `AssetType` |

## AstrologyInfo

| campo | label | tipo |
|---|---|---|
| `big_three` | optional | message `AstrologyInfoBigThree` |
| `in_a_nutshell` | optional | message `AstrologyInfoInNutshell` |
| `user_data` | optional | message `AstrologyInfoUserData` |
| `call_to_action` | optional | message `CallToAction` |
| `show_onboarding_promo` | optional | bool |

## AstrologyInfoBigThree

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `sun` | optional | message `AstrologyInfoBigThreeItem` |
| `moon` | optional | message `AstrologyInfoBigThreeItem` |
| `rising_sign` | optional | message `AstrologyInfoBigThreeItem` |
| `show_on_profile` | optional | message `AstrologyInfoShowOnProfile` |

## AstrologyInfoBigThreeItem

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `title` | optional | string |
| `description` | optional | string |
| `icon` | optional | message `ApplicationFeaturePicture` |

## AstrologyInfoCosmicConnections

| campo | label | tipo |
|---|---|---|
| `venus` | optional | message `AstrologyInfoBigThreeItem` |
| `mars` | optional | message `AstrologyInfoBigThreeItem` |
| `mercury` | optional | message `AstrologyInfoBigThreeItem` |

## AstrologyInfoInNutshell

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `message` | optional | string |
| `show_on_profile` | optional | message `AstrologyInfoShowOnProfile` |

## AstrologyInfoShowOnProfile

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `enabled` | optional | bool |

## AstrologyInfoUserData

| campo | label | tipo |
|---|---|---|
| `dob` | optional | string |
| `pob` | optional | string |
| `tob` | optional | string |
| `pob_city` | optional | message `City` |
| `dob_readonly` | optional | bool |

## Audio

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `url` | optional | string |
| `format` | optional | message `AudioFormat` |
| `duration_ms` | optional | int64 |
| `waveform` | repeated | int32 |
| `expiration_ts` | optional | int64 |

## AudioFormat

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `AudioFormatType` |
| `sample_rate_hz` | optional | int32 |
| `bit_rate_kbps` | optional | int32 |
| `audio_stereo` | optional | bool |
| `vbr_enable` | optional | bool |

## AudioRecordingSettings

| campo | label | tipo |
|---|---|---|
| `start_recording_delay_ms` | optional | int32 |
| `max_recording_length_ms` | optional | int32 |
| `audio_format` | optional | message `AudioFormat` |
| `waveform_length` | optional | int32 |
| `min_recording_length_ms` | optional | int32 |

## AudioUploadStats

| campo | label | tipo |
|---|---|---|
| `http_status_code` | optional | int32 |
| `error_code` | optional | int32 |
| `audio_id` | optional | int32 |
| `audio_format` | optional | message `AudioFormat` |
| `duration_ms` | optional | int64 |
| `uploaded_size_bytes` | optional | int64 |
| `upload_time_ms` | optional | int32 |
| `audio_id_64` | optional | int64 |

## AvailableGame

| campo | label | tipo |
|---|---|---|
| `game_key` | optional | enum `DateNightGameKey` |
| `title` | optional | string |
| `description` | optional | string |
| `primary_action_button_text` | optional | string |

## BadooMessage

| campo | label | tipo |
|---|---|---|
| `message_type` | required | fixed32 |
| `version` | required | int32 |
| `message_id` | optional | int32 |
| `object_type` | optional | enum `ObjectType` |
| `body` | repeated | message `MessageBody` |
| `responses_count` | optional | int32 |
| `is_async` | optional | bool |
| `is_background` | optional | bool |
| `connection_id` | optional | int64 |
| `push_ack_required` | optional | bool |
| `push_ack_id` | optional | string |
| `traceparent` | optional | string |
| `vhost` | optional | string |
| `test_id` | optional | string |

## Balance

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `BalanceType` |
| `value` | optional | int32 |
| `balance_ts` | optional | int64 |
| `value_text` | optional | string |
| `caption` | optional | string |

## BapiConnectionConfiguration

| campo | label | tipo |
|---|---|---|
| `idle_timeout_msec` | optional | int64 |
| `keep_alive_without_calls` | optional | bool |
| `keep_alive_time_msec` | optional | int64 |
| `keep_alive_timeout_msec` | optional | int64 |
| `service_config_json` | optional | string |

## BapiEchoServiceStats

| campo | label | tipo |
|---|---|---|
| `code` | optional | string |
| `error_message` | optional | string |

## BatteryState

| campo | label | tipo |
|---|---|---|
| `charger_is_on` | optional | bool |
| `battery_level` | optional | float |

## BeeKeyStudentVerificationInfo

| campo | label | tipo |
|---|---|---|
| `student_verification_message` | optional | string |
| `college_banner` | optional | message `ApplicationFeaturePicture` |

## BeelineHeader

| campo | label | tipo |
|---|---|---|
| `background_color` | optional | message `Color` |
| `inline_header` | optional | bool |

## BeelineInfo

| campo | label | tipo |
|---|---|---|
| `lines` | repeated | message `BeelineInfoLine` |

## BeelineInfoLine

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `image` | optional | message `ApplicationFeaturePicture` |
| `emoji` | optional | string |

## BeelineSettings

| campo | label | tipo |
|---|---|---|
| `header` | optional | message `BeelineHeader` |
| `scroll_to_paywall_interval` | optional | int32 |

## BffCollectiveActivity

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `status` | optional | enum `BffCollectiveActivityStatus` |
| `type` | optional | enum `BffCollectiveActivityType` |
| `collective_id` | optional | string |
| `post_id` | optional | int64 |
| `comment` | optional | message `BffCollectiveComment` |
| `page_token` | optional | string |

## BffCollectiveAuthor

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `avatar_url` | optional | string |

## BffCollectiveBroadcastDetails

| campo | label | tipo |
|---|---|---|
| `room_id` | optional | string |
| `session_token` | optional | string |
| `api_key` | optional | string |

## BffCollectiveChannelPost

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `subject` | optional | string |
| `text` | optional | string |
| `created_at_ts` | optional | int64 |
| `number_of_comments` | optional | int64 |
| `author` | optional | message `BffCollectiveAuthor` |
| `user` | optional | message `User` |

## BffCollectiveChannelPostComment

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `text` | optional | string |
| `created_at_ts` | optional | int64 |
| `author` | optional | message `BffCollectiveAuthor` |
| `user` | optional | message `User` |

## BffCollectiveComment

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `created_at_ts` | optional | int64 |
| `creator` | optional | message `User` |
| `status` | optional | enum `BffCollectiveContentStatus` |
| `text` | optional | string |
| `multimedia` | repeated | message `Multimedia` |
| `comments` | repeated | message `BffCollectiveComment` |
| `allowed_actions` | repeated | message `CallToAction` |

## BffCollectiveInfoChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `title` | optional | string |
| `description` | optional | string |

## BffCollectiveListItem

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `title` | optional | string |
| `description` | optional | string |
| `image_url` | optional | string |
| `user_status` | optional | enum `BffCollectiveUserSubscriptionStatus` |

## BffCollectivePost

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `created_at_ts` | optional | int64 |
| `creator` | optional | message `User` |
| `topics` | repeated | message `BffCollectiveTopic` |
| `number_of_comments` | optional | int64 |
| `post_type` | optional | enum `BffCollectiveContentType` |
| `subject` | optional | string |
| `text` | optional | string |
| `resources` | repeated | message `Multimedia` |
| `allowed_actions` | repeated | message `CallToAction` |
| `collective` | optional | message `BffCollectiveListItem` |
| `highlighted_comment` | optional | message `BffCollectiveComment` |

## BffCollectivePostType

| campo | label | tipo |
|---|---|---|
| `content_type` | optional | enum `BffCollectiveContentType` |
| `permissions` | repeated | enum `BffCollectivePermission` |

## BffCollectiveSwimlane

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `element_type` | optional | enum `BffCollectiveSwimlaneElementType` |
| `actions` | repeated | message `CallToAction` |
| `posts` | repeated | message `BffCollectivePost` |
| `collectives` | repeated | message `BffCollectiveListItem` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `hp_key` | optional | string |

## BffCollectiveTopic

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `name` | optional | string |
| `user_status` | optional | enum `BffCollectiveTopicUserStatus` |

## BffDiscoveryCategory

| campo | label | tipo |
|---|---|---|
| `category_id` | optional | int32 |
| `category_name` | optional | string |
| `is_selected` | optional | bool |
| `action` | optional | message `CallToAction` |
| `is_closeable` | optional | bool |
| `close_action` | optional | message `CallToAction` |

## BffDiscoverySection

| campo | label | tipo |
|---|---|---|
| `section_id` | optional | int32 |
| `bff_discovery_elements` | repeated | message `BffDiscoverySectionElement` |
| `has_more_elements` | optional | bool |
| `end_promo` | optional | message `PromoBlock` |

## BffDiscoverySectionElement

| campo | label | tipo |
|---|---|---|
| `element_id` | optional | string |
| `bff_discovery_section_element_type` | required | enum `BffDiscoverySectionElementType` |
| `user` | optional | message `BffDiscoverySectionUserItem` |
| `promo` | optional | message `PromoBlock` |

## BffDiscoverySectionInfo

| campo | label | tipo |
|---|---|---|
| `bff_discovery_section_type` | required | enum `BffDiscoverySectionType` |
| `section_name` | optional | string |
| `max_elements_to_display` | optional | int32 |
| `bff_discovery_section` | optional | message `BffDiscoverySection` |

## BffDiscoverySectionItemBottomOverlay

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `BffDiscoverySectionItemBottomOverlayType` |
| `badgeCollection` | repeated | message `BffDiscoverySectionItemBottomOverlayBadgeCollection` |
| `textBox` | optional | message `BffDiscoverySectionItemBottomOverlayTextBox` |

## BffDiscoverySectionItemBottomOverlayBadge

| campo | label | tipo |
|---|---|---|
| `emoji` | optional | string |
| `text` | optional | string |

## BffDiscoverySectionItemBottomOverlayBadgeCollection

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `badges` | repeated | message `BffDiscoverySectionItemBottomOverlayBadge` |

## BffDiscoverySectionItemBottomOverlayTextBox

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |

## BffDiscoverySectionUserItem

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `bottomOverlay` | optional | message `BffDiscoverySectionItemBottomOverlay` |

## BffNotification

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `timestamp` | optional | int64 |
| `redirect_page` | optional | message `RedirectPage` |
| `picture` | optional | message `ApplicationFeaturePicture` |
| `id` | optional | string |
| `status` | optional | enum `BffNotificationStatus` |

## BiddingAd

| campo | label | tipo |
|---|---|---|
| `request` | optional | message `BiddingRequest` |
| `status` | optional | enum `AuctionStatus` |
| `facebook_bid_payload` | optional | message `FacebookPayload` |

## BiddingRequest

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ExternalAdPlatformType` |
| `type_id` | optional | string |

## BillingInfo

| campo | label | tipo |
|---|---|---|
| `description` | optional | string |
| `full_name` | optional | string |
| `tax_id` | optional | string |
| `postcode` | optional | string |
| `street_address` | optional | string |
| `city` | optional | message `City` |
| `region` | optional | message `Region` |
| `document` | optional | message `BillingInfoDocument` |
| `email` | optional | string |
| `phone` | optional | string |
| `address_number` | optional | string |
| `sort_order` | repeated | string |

## BillingInfoDocument

| campo | label | tipo |
|---|---|---|
| `value` | optional | string |
| `type` | optional | enum `BillingInfoDocumentType` |

## BluetoothInfo

| campo | label | tipo |
|---|---|---|
| `mac` | optional | string |
| `name` | optional | string |
| `android_class` | optional | int32 |

## BrowserPushStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `BrowserPushEvent` |
| `context` | optional | enum `ClientSource` |

## BrowsingLocationSettings

| campo | label | tipo |
|---|---|---|
| `location_mode` | optional | enum `LocationMode` |
| `fixed_location` | optional | message `GeoLocation` |

## BuildInfo

| campo | label | tipo |
|---|---|---|
| `product` | optional | enum `AppProductType` |
| `build_configuration` | optional | enum `BuildConfiguration` |
| `version_name` | optional | string |
| `version_code` | optional | int64 |
| `package_identifier` | optional | string |

## BumbleSpeedDatingVote

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `VoteResultType` |
| `vote_user_id` | optional | string |

## BumpedInto

| campo | label | tipo |
|---|---|---|
| `date` | optional | string |
| `location` | optional | message `GeoLocation` |

## BuzzingActivities

| campo | label | tipo |
|---|---|---|
| `ideas` | repeated | message `BuzzingActivityIdea` |
| `times` | repeated | message `BuzzingActivityTime` |

## BuzzingActivity

| campo | label | tipo |
|---|---|---|
| `idea` | optional | message `BuzzingActivityIdea` |
| `time` | optional | message `BuzzingActivityTime` |
| `expiry_progress` | optional | message `GoalProgress` |

## BuzzingActivityIdea

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `name` | optional | string |
| `selected_text` | optional | string |
| `emoji` | optional | string |

## BuzzingActivityTime

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `name` | optional | string |
| `emoji` | optional | string |

## ByteArray

| campo | label | tipo |
|---|---|---|
| `value` | required | bytes |

## CacheProperties

| campo | label | tipo |
|---|---|---|
| `allow_cache` | optional | bool |
| `cache_timeout_ms` | optional | int32 |
| `extra_items_in_cache` | optional | int32 |

## CallToAction

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `action` | optional | enum `ActionType` |
| `redirect_page` | optional | message `RedirectPage` |
| `type` | optional | enum `CallToActionType` |
| `accent_color` | optional | int32 |
| `text_color` | optional | int32 |
| `external_provider_type` | optional | enum `ExternalProviderType` |
| `permission_type` | optional | enum `PermissionType` |
| `invite_flow` | optional | enum `InviteFlow` |
| `goal_progress` | optional | message `GoalProgress` |
| `icon` | optional | message `ApplicationFeaturePicture` |
| `sharing_flow` | optional | enum `SharingFlow` |
| `hint` | optional | string |
| `rewarded_video_config_id` | optional | string |
| `game_mode` | optional | enum `GameMode` |
| `text_to_share` | optional | string |
| `photo_id` | optional | string |
| `action_list` | repeated | message `Action` |
| `enabled` | optional | bool |
| `external_provider` | optional | message `ExternalProvider` |
| `rewarded_video_config` | optional | message `RewardedVideoConfig` |
| `product_type` | optional | enum `PaymentProductType` |
| `cta_id` | optional | string |
| `notification_channels` | repeated | message `NotificationChannel` |
| `phone_number` | optional | string |
| `hp_element` | optional | int32 |
| `promo_campaign_id` | optional | string |
| `payment_amount` | optional | int32 |
| `search_settings` | optional | message `SearchSettingsValues` |
| `product_request` | optional | message `ProductRequest` |
| `resubscription_params` | optional | message `ResubscriptionParams` |
| `a11y_text` | optional | string |
| `purchase_transaction_params` | optional | message `PurchaseTransactionSetup` |
| `unsubscribe_info` | optional | message `UnsubscribeInfo` |
| `a11y_hint` | optional | string |
| `payment_provider` | optional | enum `PaymentProviderType` |
| `second_text` | optional | string |

## Captcha

| campo | label | tipo |
|---|---|---|
| `image_id` | required | string |

## CellID

| campo | label | tipo |
|---|---|---|
| `cell_id` | required | string |
| `location_area_id` | required | string |
| `mnc` | required | string |
| `mcc` | required | string |
| `signal_strength` | optional | string |
| `home_country_code` | optional | string |
| `imsi` | optional | string |

## CentrifugeMessage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `CentrifugeMessageType` |
| `system_message` | optional | message `ConversationSystemMessage` |
| `chat_message` | optional | message `ChatMessage` |
| `live_location_message` | optional | message `LiveLocationMessage` |

## CentrifugeSdkParams

| campo | label | tipo |
|---|---|---|
| `endpoints` | repeated | message `WebSocketEndpoint` |
| `connect_cycle_cooldown_ms` | optional | int32 |
| `sdk_user_id` | optional | string |

## ChatHistorySyncConfig

| campo | label | tipo |
|---|---|---|
| `sync_depth` | optional | int32 |
| `sync_delay` | optional | int32 |
| `history_version` | optional | int32 |
| `max_batch_size` | optional | int32 |

## ChatInstance

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `counter` | optional | int32 |
| `their_icon_id` | required | string |
| `my_icon_id` | required | string |
| `other_account_deleted` | optional | bool |
| `ice_breakers` | repeated | string |
| `is_new` | required | bool |
| `feels_like_chatting` | optional | bool |
| `my_unread_messages` | optional | int32 |
| `their_unread_messages` | optional | int32 |
| `chat_icebreaker_main` | optional | string |
| `chat_icebreaker_extra` | optional | string |
| `promo_message` | optional | string |
| `chat_icebreaker_ask` | optional | string |
| `chat_suggestion_title` | optional | string |
| `chat_suggestion_prompt` | optional | string |
| `temporal_match_info` | optional | message `GoalProgress` |
| `is_match` | optional | bool |
| `is_secret_comments_enabled` | optional | bool |
| `open_stickers` | optional | bool |
| `expire_ts` | optional | int64 |
| `type` | optional | enum `ChatInstanceType` |

## ChatIsWriting

| campo | label | tipo |
|---|---|---|
| `who_is_writing` | required | string |
| `who_is_waiting` | required | string |

## ChatMediaViewingStats

| campo | label | tipo |
|---|---|---|
| `media_id` | optional | string |
| `message_id` | optional | string |
| `from_user_id` | optional | string |

## ChatMention

| campo | label | tipo |
|---|---|---|
| `nickname` | optional | string |
| `display_name` | optional | string |
| `user_id` | optional | string |

## ChatMessage

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `from_person_id` | required | string |
| `to_person_id` | required | string |
| `mssg` | required | string |
| `message_type` | required | enum `ChatMessageType` |
| `read` | required | bool |
| `album_id` | optional | string |
| `total_unread` | optional | int32 |
| `their_location` | optional | message `GeoLocation` |
| `unread_from_user` | optional | int32 |
| `image_url` | optional | string |
| `frame_url` | optional | string |
| `multimedia` | optional | message `Multimedia` |
| `can_delete` | optional | bool |
| `deleted` | optional | bool |
| `section_title` | optional | string |
| `from_person_info` | optional | message `ChatUserInfo` |
| `chat_block_id` | optional | enum `ChatBlockId` |
| `sticker` | optional | message `Sticker` |
| `gift` | optional | message `PurchasedGift` |
| `offensive` | optional | bool |
| `banner` | optional | message `PromoBlock` |
| `from_user` | optional | message `User` |
| `display_message` | optional | string |
| `album_type` | optional | enum `AlbumType` |
| `verification_method` | optional | message `VerificationAccessObject` |
| `date_created` | optional | int64 |
| `access_response_type` | optional | enum `AccessResponseType` |
| `is_liked` | optional | bool |
| `reply_to_uid` | optional | string |
| `first_response` | optional | bool |
| `video_call_msg_info` | optional | message `VideoCallMsgInfo` |
| `to_conversation_id` | optional | string |
| `gif_message_info` | optional | message `GifMessageInfo` |
| `context` | optional | enum `ClientSource` |
| `is_masked` | optional | bool |
| `allow_report` | optional | bool |
| `emojis_count` | optional | int32 |
| `has_emoji_characters_only` | optional | bool |
| `opener_id` | optional | string |
| `user_substitute_id` | optional | string |
| `extra_mssgs` | repeated | string |
| `allow_reply` | optional | bool |
| `allow_edit_until_timestamp` | optional | int64 |
| `is_edited` | optional | bool |
| `replied_chat_message` | optional | message `ChatMessage` |
| `allow_forwarding` | optional | bool |
| `forwarding_info` | optional | message `ForwardingInfo` |
| `multimedia_batch` | repeated | message `Multimedia` |
| `clear_chat_version` | optional | int64 |
| `access_object` | optional | enum `AccessObject` |
| `mentions` | repeated | message `ChatMention` |
| `is_declined` | optional | bool |
| `resent_after_inappropriate_mark` | optional | bool |
| `live_location` | optional | message `LiveLocation` |
| `has_lewd_photo` | optional | bool |
| `music_track` | optional | message `MusicTrack` |
| `stats_data` | optional | string |
| `date_modified_msec` | optional | int64 |
| `question` | optional | message `Question` |
| `is_reported` | optional | bool |
| `reaction` | optional | message `Reaction` |
| `allow_like` | optional | bool |
| `is_legacy` | optional | bool |
| `list_section_context` | optional | message `ListSectionContext` |
| `dating_hub_experience_msg_info` | optional | message `DatingHubExperienceMsgInfo` |
| `is_likely_offensive` | optional | bool |
| `game_id` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |
| `poll` | optional | message `Poll` |
| `known_for_badge` | optional | message `KnownForBadge` |
| `opening_move_reply_id` | optional | string |
| `draft_id` | optional | string |
| `composed_offline` | optional | bool |

## ChatMessagePurchaseParams

| campo | label | tipo |
|---|---|---|
| `to_user_id` | optional | string |
| `to_converation_id` | optional | string |
| `type` | optional | enum `ChatMessageType` |
| `client_message_id` | optional | string |
| `message_text` | optional | string |
| `sticker_id` | optional | string |
| `image_url` | optional | string |
| `gift_product_id` | optional | int32 |
| `gift_is_private` | optional | bool |
| `gif_info` | optional | message `GifMessageInfo` |

## ChatMessageRead

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `read_timestamp` | optional | int64 |
| `conversation_id` | optional | string |
| `last_seen_message_id` | optional | string |
| `conversation_type` | optional | enum `ConversationType` |

## ChatMessageReceived

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `success` | required | bool |
| `error_message` | optional | string |
| `chat_message` | optional | message `ChatMessage` |
| `draft_id` | optional | string |

## ChatOpener

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `text` | optional | string |
| `sponsored_by` | optional | message `Sponsor` |

## ChatOpenerList

| campo | label | tipo |
|---|---|---|
| `game_mode` | optional | enum `GameMode` |
| `gender_match_category` | optional | message `GenderMatchCategory` |
| `openers` | repeated | message `ChatOpener` |
| `type` | optional | enum `ChatOpenerType` |

## ChatSettings

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |
| `multimedia_settings` | optional | message `MultimediaSettings` |
| `match_settings` | optional | message `MatchSettings` |
| `my_text_color` | optional | int32 |
| `my_bubble_color` | optional | int32 |
| `their_text_color` | optional | int32 |
| `their_bubble_color` | optional | int32 |
| `input_settings` | optional | message `InputSettings` |
| `enlarged_emojis_max_count` | optional | int32 |
| `allow_open_profile` | optional | bool |
| `polling_period_sec` | optional | int32 |
| `forwarding_settings` | optional | message `ForwardingSettings` |
| `max_messages_in_report` | optional | int32 |
| `max_multimedia_batch_size` | optional | int32 |
| `max_number_of_mentions` | optional | int32 |
| `min_characters_for_mention` | optional | int32 |
| `allow_disabling_private_detector` | optional | bool |
| `allow_reply` | optional | bool |
| `live_location_settings` | optional | message `LiveLocationSettings` |
| `allow_questions_game` | optional | bool |
| `allow_url_parsing` | optional | bool |
| `is_good_chat` | optional | bool |
| `first_move_explanation` | optional | string |
| `show_crush_animation` | optional | bool |
| `show_offensive_messages_prompt` | optional | bool |
| `show_dating_hub_entrypoint` | optional | bool |
| `date_night_entrypoint` | optional | message `RedirectPage` |
| `chat_tabs` | repeated | message `ChatTab` |
| `speed_dating_initial_polling_sec` | optional | int32 |
| `navigation_bar_background_color` | optional | int32 |
| `navigation_bar_foreground_color` | optional | int32 |
| `chat_background_color` | optional | int32 |
| `chat_system_elements_color` | optional | int32 |
| `show_share_date_entrypoint` | optional | bool |
| `show_share_profile_entrypoint` | optional | bool |
| `reaction_style` | optional | enum `ReactionStyle` |

## ChatSuggestion

| campo | label | tipo |
|---|---|---|
| `emojis` | repeated | string |
| `words` | repeated | string |
| `sticker_ids` | repeated | string |
| `gift_ids` | repeated | string |

## ChatTab

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ChatTabType` |
| `text` | optional | string |

## ChatTrigger

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ChatTriggerType` |
| `num` | optional | int32 |
| `action` | optional | enum `ActionType` |
| `message_type` | optional | enum `ChatMessageType` |

## ChatUserInfo

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `age` | optional | int32 |
| `gender` | optional | enum `SexType` |
| `interests_count` | optional | int32 |
| `wish` | optional | string |
| `number_of_photos` | optional | int32 |
| `profile_rating` | optional | int32 |
| `photo` | optional | message `Photo` |
| `last_seen_online` | optional | string |

## CheckPurchaseStatusDetails

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | int32 |
| `product_uid` | optional | string |
| `provider` | optional | enum `PaymentProviderType` |

## CircleDescription

| campo | label | tipo |
|---|---|---|
| `number` | optional | string |
| `display_text` | optional | string |

## Cities

| campo | label | tipo |
|---|---|---|
| `cities` | repeated | message `City` |

## City

| campo | label | tipo |
|---|---|---|
| `id` | required | int32 |
| `name` | required | string |
| `longitude` | optional | double |
| `latitude` | optional | double |
| `context_info` | optional | string |

## ClientActionOnProfileConfirmation

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `confirmation_options` | repeated | message `UserActionOnProfileConfirmationOption` |
| `alternative_nudge` | optional | message `UserActionOnProfileAlternativeActionNudge` |
| `call_to_action` | optional | message `CallToAction` |
| `secondary_cta` | optional | message `CallToAction` |

## ClientActionOnProfileReasons

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `reasons` | repeated | message `UserActionOnProfileReason` |
| `icon` | optional | message `ApplicationFeaturePicture` |

## ClientAssetsToPreload

| campo | label | tipo |
|---|---|---|
| `asset_groups` | repeated | message `AssetGroup` |

## ClientAstrologyCosmicConnections

| campo | label | tipo |
|---|---|---|
| `vibe_check` | optional | string |
| `joys` | repeated | string |
| `struggles` | repeated | string |
| `show_big_three_nudge` | optional | bool |

## ClientAwardableKnownForBadges

| campo | label | tipo |
|---|---|---|
| `known_for_badges` | repeated | message `KnownForBadge` |

## ClientBalance

| campo | label | tipo |
|---|---|---|
| `transaction_id` | optional | string |
| `balances` | repeated | message `Balance` |

## ClientBapiAccessToken

| campo | label | tipo |
|---|---|---|
| `refresh_token` | optional | string |
| `access_token` | optional | string |
| `valid_for_msec` | optional | int64 |

## ClientBeeKeyQrCode

| campo | label | tipo |
|---|---|---|
| `bee_key_qr_code` | optional | string |
| `bee_key_qr_code_url` | optional | string |
| `bee_key_student_verification_info` | optional | message `BeeKeyStudentVerificationInfo` |

## ClientBffCollectiveActivityHandled

| campo | label | tipo |
|---|---|---|
| `activities_ids` | repeated | int64 |

## ClientBffCollectiveAddedCommentToChannelPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `comment` | optional | message `BffCollectiveChannelPostComment` |

## ClientBffCollectiveBroadcastStarted

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ClientBffCollectiveBroadcastStopped

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ClientBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `user_status` | optional | enum `BffCollectiveChannelUserStatus` |
| `disclaimer_text` | optional | string |
| `membership_cta_text` | optional | string |
| `title` | optional | string |
| `description` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientBffCollectiveChannelPost

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `BffCollectiveChannelPost` |

## ClientBffCollectiveChannelPostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `comments` | repeated | message `BffCollectiveChannelPostComment` |
| `page_token` | optional | string |

## ClientBffCollectiveChannelPostWithComments

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `BffCollectiveChannelPost` |
| `comments` | repeated | message `BffCollectiveChannelPostComment` |

## ClientBffCollectiveChannelPosts

| campo | label | tipo |
|---|---|---|
| `channel_id` | optional | int64 |
| `posts` | repeated | message `BffCollectiveChannelPost` |
| `page_token` | optional | string |

## ClientBffCollectiveCommentAddedToPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `parent_comment_id` | optional | int64 |
| `created_comment` | optional | message `BffCollectiveComment` |

## ClientBffCollectiveCreatedChannelPost

| campo | label | tipo |
|---|---|---|
| `channel_id` | optional | int64 |
| `post` | optional | message `BffCollectiveChannelPost` |

## ClientBffCollectiveCreatedPost

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `BffCollectivePost` |
| `broadcast_details` | optional | message `BffCollectiveBroadcastDetails` |

## ClientBffCollectiveDeletedCommentFromPost

| campo | label | tipo |
|---|---|---|
| `comment` | optional | message `BffCollectiveComment` |
| `comment_id` | optional | int64 |

## ClientBffCollectiveDiscoverySwimlanes

| campo | label | tipo |
|---|---|---|
| `swimlanes` | repeated | message `BffCollectiveSwimlane` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientBffCollectiveInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `title` | optional | string |
| `channels` | repeated | message `BffCollectiveInfoChannel` |
| `description` | optional | string |
| `image_url` | optional | string |
| `all_post_types` | repeated | message `BffCollectivePostType` |
| `all_topics` | repeated | message `BffCollectiveTopic` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `user_status` | optional | enum `BffCollectiveTopicUserStatus` |
| `members_count` | optional | int32 |
| `members_photos_preview` | repeated | message `Photo` |
| `user_subscription_status` | optional | enum `BffCollectiveUserSubscriptionStatus` |

## ClientBffCollectiveList

| campo | label | tipo |
|---|---|---|
| `items` | repeated | message `BffCollectiveListItem` |
| `swimlanes` | repeated | message `BffCollectiveSwimlane` |

## ClientBffCollectiveNewActivityAvailable

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `BffCollectiveActivityCenterStatus` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientBffCollectivePost

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `BffCollectivePost` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientBffCollectivePostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `comments` | repeated | message `BffCollectiveComment` |
| `page_token` | optional | string |
| `number_of_comments_on_post` | optional | int64 |
| `prev_page_token` | optional | string |
| `is_first_page` | optional | bool |

## ClientBffCollectivePostDeleted

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ClientBffCollectivePosts

| campo | label | tipo |
|---|---|---|
| `collective_id` | optional | int64 |
| `posts` | repeated | message `BffCollectivePost` |
| `page_token` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |
| `is_last_page` | optional | bool |

## ClientBffCollectiveRecentActivity

| campo | label | tipo |
|---|---|---|
| `page_token` | optional | string |
| `activities` | repeated | message `BffCollectiveActivity` |

## ClientBffCollectiveSubscriptionStatus

| campo | label | tipo |
|---|---|---|
| `collective_id` | optional | int64 |
| `status` | optional | enum `BffCollectiveUserSubscriptionStatus` |

## ClientBffCollectiveTopicSubscriptionStatus

| campo | label | tipo |
|---|---|---|
| `topic_id` | optional | int64 |
| `status` | optional | enum `BffCollectiveTopicUserStatus` |

## ClientBffMarkedNotifications

| campo | label | tipo |
|---|---|---|
| `notification_ids` | repeated | string |

## ClientBffRecentNotifications

| campo | label | tipo |
|---|---|---|
| `page_token` | optional | string |
| `notifications` | repeated | message `BffNotification` |

## ClientBillingPlan

| campo | label | tipo |
|---|---|---|
| `consumable_products` | repeated | message `ConsumableProduct` |
| `product_subscriptions` | repeated | message `ProductSubscription` |
| `paid_subscription_features` | repeated | message `PaidSubscriptionFeature` |
| `data_timestamp_msec` | optional | int64 |

## ClientBillingPlanChanged

| campo | label | tipo |
|---|---|---|
| `billing_plan` | optional | message `ClientBillingPlan` |

## ClientBrazeAuthData

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `jwt_token` | optional | string |

## ClientBumbleSpeedDatingGame

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `state` | optional | enum `BumbleSpeedDatingGameState` |
| `refresh_needed` | optional | bool |
| `refresh_needed_sec` | optional | int32 |
| `game_caption` | optional | string |

## ClientBumbleSpeedDatingGameUpdated

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |

## ClientCaptchaAttempt

| campo | label | tipo |
|---|---|---|
| `success` | required | bool |
| `captcha` | optional | message `Captcha` |

## ClientCaptchaSettings

| campo | label | tipo |
|---|---|---|
| `validation_needed` | optional | bool |
| `uid` | optional | string |
| `captcha` | optional | message `Captcha` |

## ClientChangeHost

| campo | label | tipo |
|---|---|---|
| `hosts` | repeated | string |
| `secure_hosts` | repeated | string |
| `must_reconnect` | optional | bool |
| `fallback_endpoint` | optional | string |

## ClientChatMessages

| campo | label | tipo |
|---|---|---|
| `chat_instance` | optional | message `ChatInstance` |
| `messages` | repeated | message `ChatMessage` |
| `has_more` | optional | bool |
| `prev_page_token` | optional | string |
| `next_page_token` | optional | string |
| `sync_token` | optional | string |
| `delay_sec` | optional | int32 |

## ClientChatSuggestions

| campo | label | tipo |
|---|---|---|
| `suggestions` | repeated | message `ChatSuggestion` |

## ClientChatUpdated

| campo | label | tipo |
|---|---|---|
| `chat_settings` | optional | message `ChatSettings` |
| `promo_banners` | repeated | message `PromoBlock` |
| `chat_instance` | optional | message `ChatInstance` |

## ClientCheckAgeVerification

| campo | label | tipo |
|---|---|---|
| `check_again_in_sec` | optional | int32 |
| `check_up_action` | optional | enum `AgeVerificationCheckUpAction` |

## ClientCheckBlockDispute

| campo | label | tipo |
|---|---|---|
| `result_action` | optional | enum `BlockDisputeCheckAction` |
| `check_again_in_sec` | optional | int32 |

## ClientCheckDocumentPhotoVerification

| campo | label | tipo |
|---|---|---|
| `result_action` | optional | enum `DocumentPhotoVerificationCheckAction` |
| `check_again_in_sec` | optional | int32 |
| `is_age_checked` | optional | bool |
| `is_selfie_checked` | optional | bool |

## ClientCheckIdVerification

| campo | label | tipo |
|---|---|---|
| `result_action` | optional | enum `IdVerificationCheckAction` |
| `check_again_in_sec` | optional | int32 |
| `id_checked` | optional | bool |

## ClientCheckPasswordRestrictions

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `error` | optional | string |
| `strength` | optional | enum `PasswordStrength` |

## ClientCheckPhoneCall

| campo | label | tipo |
|---|---|---|
| `result_action` | optional | enum `PhoneCallCheckAction` |
| `check_again_in_sec` | optional | int32 |
| `allow_switch_to_sms_flow` | optional | bool |

## ClientCheckPhotoVerification

| campo | label | tipo |
|---|---|---|
| `result_action` | optional | enum `PhotoVerificationCheckAction` |
| `check_again_in_sec` | optional | int32 |

## ClientCheckResult

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ClientCheckType` |
| `hash` | optional | string |

## ClientCities

| campo | label | tipo |
|---|---|---|
| `country` | optional | message `Country` |
| `region` | optional | message `Region` |
| `cities` | repeated | message `City` |

## ClientCityName

| campo | label | tipo |
|---|---|---|
| `location_id` | required | int32 |
| `location_name` | required | string |

## ClientCommonSettings

| campo | label | tipo |
|---|---|---|
| `partner_id` | optional | int32 |
| `change_host` | optional | message `ClientChangeHost` |
| `language_id` | optional | int32 |
| `application_features` | repeated | message `ApplicationFeature` |
| `phone_confirm_missing` | optional | bool |
| `allow_review` | optional | bool |
| `a_b_testing_settings` | optional | message `ABTestingSettings` |
| `external_endpoints` | repeated | message `ExternalEndpoint` |
| `dev_features` | repeated | message `DevFeature` |
| `user_country` | optional | message `Country` |
| `connected_via` | optional | message `ExternalProvider` |
| `web_specific_options` | optional | message `WebSpecificOptions` |
| `available_credits` | optional | int32 |
| `phone_verification_force_pin` | optional | bool |
| `server_get_social_friends_connections_period` | optional | int32 |
| `allow_facebook_like_on_review` | optional | bool |
| `loading_united_friends_request_period` | optional | int32 |
| `common_promo_blocks` | repeated | message `PromoBlock` |
| `referrals_tracking_info` | optional | message `ReferralsTrackingInfo` |
| `external_providers_for_contexts` | repeated | message `ExternalProviders` |
| `default_unit_type` | optional | enum `Unit` |
| `language_iso_code` | optional | string |
| `max_requested_users_count` | optional | int32 |
| `required_checks` | repeated | enum `ClientCheckType` |
| `report_long_profile_view_milliseconds` | repeated | int32 |
| `encounters_queue_settings` | optional | message `EncountersQueueSettings` |
| `ios_specific_settings` | optional | message `IOSSpecificSettings` |
| `show_client_whats_new` | optional | bool (default True) |
| `show_server_whats_new` | optional | bool |
| `freeze_connections_threshold` | optional | message `EventRate` |
| `freeze_connections_enabled` | optional | bool |
| `crush_whats_new_allowed` | optional | bool |
| `allow_fullscreen_photos_in_other_profiles` | optional | bool |
| `signin_providers` | repeated | enum `ExternalProviderType` |
| `signin_hash` | optional | string |
| `photo_upload_settings` | optional | message `PhotoUploadSettings` |
| `web_push_init_params` | optional | message `WebPushInitParams` |
| `assets` | repeated | message `Photo` |
| `sdk_integrations` | repeated | message `SdkIntegration` |
| `video_upload_settings` | optional | message `VideoUploadSettings` |
| `badge_in_profile_tab_bar` | optional | int32 |
| `badge_in_settings` | optional | int32 |
| `own_profile_settings` | optional | message `OwnProfileSettings` |
| `max_connect_cycle_cooldown` | optional | int32 |
| `chat_settings` | optional | message `GlobalChatSettings` |
| `tooltip_configs` | repeated | message `TooltipConfig` |
| `livestream_settings` | optional | message `GlobalLivestreamSettings` |
| `preload_animations` | repeated | message `Animation` |
| `livestream_previews_refresh_period_sec` | optional | int32 |
| `push_offer_id` | optional | string |
| `show_incognito_reminder` | optional | bool |
| `email_domains` | repeated | string |
| `good_openers_number` | optional | int32 |
| `date_format` | optional | message `DateFormat` |
| `pnb_locked_until_ts` | optional | int64 |
| `pnb_locked_until_yes_votes_count` | optional | message `GoalProgress` |
| `livestream_reaction_interval_ms` | optional | int32 |
| `group_chats_settings` | optional | message `ConversationsSettings` |
| `gesture_recognition_config` | optional | message `GestureRecognitionConfig` |
| `offline_votes_batch_size` | optional | int32 |
| `is_bumble_event_moderator` | optional | bool |
| `instant_questions_max_length` | optional | int32 |
| `combined_connections_settings` | optional | message `CombinedConnectionsSettings` |
| `export_bigquery_pushes` | optional | bool |
| `live_video_settings` | optional | message `LiveVideoSettings` |
| `hide_your_turn_badge_after_sec` | optional | int32 |
| `max_number_of_questions_in_profile` | optional | int32 |
| `max_number_of_login_methods` | optional | int32 |
| `login_hash` | optional | string |
| `login_masked` | optional | string |
| `credit_card_scanners` | repeated | message `CreditCardScannerConfig` |
| `max_number_of_selected_interests` | optional | int32 |
| `interests_placeholder` | repeated | message `Interest` |
| `mood_status_name_max_length` | optional | int32 |
| `snap_camera_settings` | repeated | message `SnapCameraFeatureConfig` |
| `max_number_of_your_life_interests` | optional | int32 |
| `your_life_interests_placeholder` | repeated | message `Interest` |
| `show_mood_status_pnb_fab` | optional | bool |
| `profile_completion_display_thresholds` | optional | message `Range` |
| `would_you_rather_game_settings` | optional | message `WouldYouRatherGameSettings` |
| `location_settings` | optional | message `LocationSettings` |
| `match_reaction_settings` | optional | message `MatchReactionSettings` |
| `reveal_reaction_settings` | optional | message `RevealReactionSettings` |
| `voting_quota` | optional | message `VotingQuota` |
| `profile_video_playback_settings` | optional | message `ProfileVideoPlaybackSettings` |
| `default_landing_page` | optional | message `RedirectPage` |
| `voice_prompts_settings` | optional | message `VoicePromptsSettings` |
| `voting_blocker_style` | optional | enum `VotingBlockerStyle` |
| `polls_settings` | optional | message `PollsSettings` |
| `autoplay_video_settings` | optional | message `VideoAutoplaySettings` |
| `header_configs` | repeated | message `HeaderConfig` |
| `discover_tabs_config` | optional | message `DiscoverTabsConfig` |
| `list_collections_config` | optional | message `ListCollectionsConfig` |
| `beeline_settings` | optional | message `BeelineSettings` |
| `match_screen_settings` | optional | message `MatchScreenSettings` |
| `is_badoo_for_you_list_unread` | optional | bool |
| `is_badoo_clipx_list_unread` | optional | bool |
| `inference_configs` | repeated | message `MlInferenceConfig` |
| `seasonal_theming_config` | optional | message `SeasonalThemingConfig` |
| `data_collection_configs` | repeated | message `DataCollectionConfig` |
| `apm_sampling_config` | optional | message `ApplicationMonitoringSamplingConfig` |
| `ai_photo_picker_config` | optional | message `AiPhotoPickerConfig` |
| `observability_config` | optional | message `ObservabilityConfig` |
| `is_moderation_consent_required` | optional | bool |
| `beyond_swipe_vote_buttons_type` | optional | enum `BeyondSwipeVoteButtonsType` |
| `browsing_location_settings` | optional | message `BrowsingLocationSettings` |
| `xpi_evaluations` | optional | message `ClientXpiEvaluate` |
| `experimental_welcome_data` | optional | message `WelcomeData` |
| `experimental_show_external_ads` | optional | bool |

## ClientConversationAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `ConversationAction` |
| `channels` | repeated | string |
| `conversation` | optional | message `Conversation` |

## ClientConversationActionResult

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `conversation` | optional | message `Conversation` |

## ClientConversationUsersToInvite

| campo | label | tipo |
|---|---|---|
| `total_count` | optional | int32 |
| `users_to_invite` | repeated | message `ConversationParticipant` |
| `progress` | optional | message `GoalProgress` |

## ClientConversations

| campo | label | tipo |
|---|---|---|
| `conversations` | repeated | message `Conversation` |
| `page_token` | optional | string |
| `has_more` | optional | bool |
| `promo_banners` | repeated | message `PromoBlock` |
| `sync_token` | optional | string |
| `delay_sec` | optional | int32 |

## ClientCountries

| campo | label | tipo |
|---|---|---|
| `countries` | repeated | message `Country` |

## ClientCreateHive

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |

## ClientCreditsPromo

| campo | label | tipo |
|---|---|---|
| `credits_amount` | optional | int32 |
| `topup_promos` | repeated | message `PromoBlock` |
| `feature_promos` | repeated | message `PromoBlock` |
| `info_promos` | repeated | message `PromoBlock` |
| `display_cost` | optional | string |
| `terms_required` | optional | bool |
| `offer_auto_topup` | optional | bool |

## ClientDailyRewards

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `daily_rewards` | repeated | message `DailyReward` |

## ClientDateNight

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `status` | optional | enum `DateNightStatus` |
| `other_user_status` | optional | enum `DateNightStatus` |

## ClientDateNightGameSelected

| campo | label | tipo |
|---|---|---|
| `own_chosen_game` | optional | enum `DateNightGameKey` |
| `other_chosen_game` | optional | enum `DateNightGameKey` |

## ClientDateNightLaunchGame

| campo | label | tipo |
|---|---|---|
| `chosen_game` | optional | enum `DateNightGameKey` |

## ClientDateNightSelectorAvailableGames

| campo | label | tipo |
|---|---|---|
| `title_text` | optional | string |
| `available_games` | repeated | message `AvailableGame` |

## ClientDateNightStartCall

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |

## ClientDatingHubExperienceDetails

| campo | label | tipo |
|---|---|---|
| `dating_hub_experience_id` | optional | string |
| `hero_image_url` | optional | string |
| `title` | optional | string |
| `google_maps_url` | optional | string |
| `footer_text` | optional | string |
| `key_details` | repeated | message `DatingHubKeyDetail` |
| `pictures` | repeated | message `ApplicationFeaturePicture` |
| `more_details_url` | optional | string |
| `more_details_text` | optional | string |
| `safety_center_text` | optional | string |
| `share_experience_text` | optional | string |
| `safety_center_page_id` | optional | string |
| `rating_subtitle` | optional | string |
| `subtitle` | optional | string |
| `description` | optional | string |
| `dating_hub_category_id` | optional | string |
| `opening_days` | optional | message `DatingHubOpeningDays` |
| `safety_center_page_cta_text` | optional | string |
| `safety_center_page_cta_url` | optional | string |
| `dating_hub_experience_type` | optional | enum `DatingHubExperienceType` |
| `main_cta` | optional | message `CallToAction` |
| `attribution` | optional | string |

## ClientDatingHubHome

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `footer_text` | optional | string |
| `sections` | repeated | message `DatingHubSection` |

## ClientDeepLink

| campo | label | tipo |
|---|---|---|
| `continue_url` | optional | string |
| `shared_user` | optional | message `User` |
| `message` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `header` | optional | string |
| `sender_picture` | optional | message `ApplicationFeaturePicture` |
| `continue_page` | optional | message `RedirectPage` |
| `landing_page_type` | optional | enum `LandingPageType` |
| `sender_name` | optional | string |
| `variant_id` | optional | string |
| `promo_block` | optional | message `PromoBlock` |

## ClientDeleteAccountAlternatives

| campo | label | tipo |
|---|---|---|
| `alternatives` | repeated | message `DeleteAccountAlternative` |
| `promo` | optional | message `PromoBlock` |
| `title` | optional | string |
| `text` | optional | string |

## ClientDeleteAccountInfo

| campo | label | tipo |
|---|---|---|
| `delete_account_reasons` | repeated | message `DeleteAccountReasonType` |
| `survey_items` | repeated | message `DeleteAccountSurveyItem` |
| `title` | optional | string |
| `message` | optional | string |

## ClientDirectAdsSettings

| campo | label | tipo |
|---|---|---|
| `units` | repeated | message `DirectAdUnit` |

## ClientEnableExternalFeed

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `mssg` | optional | string |

## ClientEncounters

| campo | label | tipo |
|---|---|---|
| `results` | repeated | message `SearchResult` |
| `search_context` | optional | enum `SearchType` |
| `offset` | optional | int32 |
| `quota` | optional | message `VotingQuota` |
| `promo_banner` | optional | message `PromoBlock` |
| `user_substitutes` | repeated | message `UserSubstitute` |
| `goal_progress` | optional | message `GoalProgress` |
| `tooltips` | repeated | message `Tooltip` |
| `ask_me_about_hint_entry_point` | optional | message `AskMeAboutHintEntryPoint` |
| `feed_id` | optional | string |

## ClientExperienceAction

| campo | label | tipo |
|---|---|---|
| `experiences` | repeated | message `Experience` |
| `success` | optional | bool |
| `form_error` | optional | message `FormFailure` |
| `form_errors` | repeated | message `FormFailure` |
| `redirect_page` | optional | message `RedirectPage` |

## ClientExperienceForm

| campo | label | tipo |
|---|---|---|
| `experience_forms` | repeated | message `ExperienceForm` |
| `context` | optional | enum `ClientSource` |
| `game_mode` | optional | enum `GameMode` |

## ClientExportChat

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |
| `content_url` | optional | string |

## ClientExternalAdBidding

| campo | label | tipo |
|---|---|---|
| `ads` | repeated | message `BiddingAd` |

## ClientExternalAdsSettings

| campo | label | tipo |
|---|---|---|
| `enabled` | optional | bool |
| `types` | repeated | message `ExternalAdType` |

## ClientExternalEndpoints

| campo | label | tipo |
|---|---|---|
| `endpoints` | repeated | message `ExternalEndpoint` |

## ClientExternalWebappPaymentProviderLink

| campo | label | tipo |
|---|---|---|
| `redirect_url` | optional | string |
| `transaction_identifier` | optional | string |

## ClientFacebookFriend

| campo | label | tipo |
|---|---|---|
| `uid` | required | int64 |
| `name` | required | string |
| `gender` | required | enum `SexType` |
| `pic_square` | optional | string |
| `user_id` | optional | string |

## ClientFeedbackList

| campo | label | tipo |
|---|---|---|
| `feedback_key` | repeated | string |
| `items` | repeated | message `FeedbackListItem` |
| `require_email` | optional | bool |

## ClientFinalQuestionsScreen

| campo | label | tipo |
|---|---|---|
| `questions_info` | optional | message `QuestionsInfo` |

## ClientFinishProfileQualityWalkthrough

| campo | label | tipo |
|---|---|---|
| `promo` | optional | message `PromoBlock` |

## ClientFloatingButtonConfig

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `FloatingButtonType` |
| `promos` | repeated | message `PromoBlock` |
| `comment` | optional | string |

## ClientGetBffDiscoveryHome

| campo | label | tipo |
|---|---|---|
| `bff_discovery_categories` | repeated | message `BffDiscoveryCategory` |
| `bff_discovery_sections_info` | repeated | message `BffDiscoverySectionInfo` |

## ClientGetBffDiscoverySection

| campo | label | tipo |
|---|---|---|
| `bff_discovery_section` | optional | message `BffDiscoverySection` |

## ClientGetCaptcha

| campo | label | tipo |
|---|---|---|
| `captcha` | required | message `Captcha` |

## ClientGetLocationSuggestions

| campo | label | tipo |
|---|---|---|
| `location_suggestions` | repeated | message `LocationSuggestion` |
| `error_message` | optional | string |

## ClientGetRateMessage

| campo | label | tipo |
|---|---|---|
| `review_title` | optional | string |
| `review_message` | optional | string |
| `review_url` | optional | string |
| `review_yes_text` | optional | string |
| `review_no_text` | optional | string |
| `review_later_text` | optional | string |
| `review_type` | optional | enum `RateMessageType` |

## ClientGetSharedUser

| campo | label | tipo |
|---|---|---|
| `shared_user` | optional | message `User` |
| `game_mode` | optional | enum `GameMode` |
| `header` | optional | string |
| `message` | optional | string |
| `sender_name` | optional | string |
| `sender_description` | optional | string |
| `sender_picture` | optional | message `ApplicationFeaturePicture` |
| `buttons` | repeated | message `CallToAction` |
| `sender_id` | optional | string |
| `alternative_promo` | optional | message `PromoBlock` |

## ClientGetVeriffSession

| campo | label | tipo |
|---|---|---|
| `session_url` | optional | string |

## ClientHiveAcceptInvite

| campo | label | tipo |
|---|---|---|
| `landing_conversation_id` | optional | string |

## ClientHiveAppointment

| campo | label | tipo |
|---|---|---|
| `appointment` | optional | message `HiveAppointment` |

## ClientHiveAttendingEventStatusUpdated

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |
| `attending_event_status` | optional | enum `HiveEventAttendeeStatus` |

## ClientHiveCommentAddedToPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | string |
| `parent_comment_id` | optional | string |
| `created_comment` | optional | message `HivePostComment` |

## ClientHiveContent

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `content` | repeated | message `HiveContent` |
| `page_token` | optional | string |
| `is_last_page` | optional | bool |
| `allowed_content_types` | repeated | enum `HiveContentType` |

## ClientHiveCreatedEvent

| campo | label | tipo |
|---|---|---|
| `event` | optional | message `HiveEvent` |

## ClientHiveCreatedPost

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `HivePost` |

## ClientHiveDeletedCommentFromPost

| campo | label | tipo |
|---|---|---|
| `comment_id` | optional | string |

## ClientHiveEvent

| campo | label | tipo |
|---|---|---|
| `event` | optional | message `HiveEvent` |

## ClientHiveEventCancelled

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |

## ClientHiveInfo

| campo | label | tipo |
|---|---|---|
| `info` | optional | message `HiveBasicInfo` |
| `members` | optional | message `HiveMembers` |
| `contents` | optional | message `HiveContents` |
| `appointment` | optional | message `HiveAppointment` |
| `flow_ids` | optional | message `PlansFlowIds` |

## ClientHiveJoinRequestPending

| campo | label | tipo |
|---|---|---|
| `hive_join_request_id` | optional | string |

## ClientHiveList

| campo | label | tipo |
|---|---|---|
| `page_token` | optional | string |
| `hive_list_id` | optional | string |
| `title` | optional | string |
| `subtitle` | optional | string |
| `picture` | optional | message `ApplicationFeaturePicture` |
| `hives` | repeated | message `HiveBasicInfo` |

## ClientHivePost

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `HivePost` |

## ClientHivePostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | string |
| `comments` | repeated | message `HivePostComment` |
| `page_token` | optional | string |
| `number_of_comments_on_post` | optional | int64 |
| `prev_page_token` | optional | string |
| `is_first_page` | optional | bool |

## ClientHivePostDeleted

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | string |

## ClientHiveSearchPlacesResult

| campo | label | tipo |
|---|---|---|
| `search_results` | repeated | message `HiveSearchPlaceResult` |

## ClientHiveSubscriptionStatusUpdate

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `subscription_status` | optional | enum `HiveSubscriptionStatus` |

## ClientHiveVideoRoomCredentials

| campo | label | tipo |
|---|---|---|
| `room_id` | optional | string |
| `session_token` | optional | string |
| `api_key` | optional | string |

## ClientHiveVideoRoomStatus

| campo | label | tipo |
|---|---|---|
| `has_participants` | optional | bool |
| `participants` | repeated | message `User` |

## ClientHives

| campo | label | tipo |
|---|---|---|
| `hives` | repeated | message `Hive` |
| `page_token` | optional | string |
| `hive_sections` | repeated | message `HiveSection` |

## ClientHivesActivity

| campo | label | tipo |
|---|---|---|
| `subscriptions` | repeated | message `HiveActivity` |

## ClientHivesSearchResults

| campo | label | tipo |
|---|---|---|
| `search_results` | repeated | message `HiveBasicInfo` |

## ClientIceBreakersAi

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |
| `is_async` | optional | bool |
| `hint` | optional | string |
| `questions` | repeated | message `IceBreakerQuestion` |
| `buttons` | repeated | message `CallToAction` |

## ClientImageAction

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `error_message` | optional | string |
| `update_image_id` | optional | string |

## ClientImportProfile

| campo | label | tipo |
|---|---|---|
| `completed` | optional | bool |

## ClientInstantMatchQrCode

| campo | label | tipo |
|---|---|---|
| `instant_match_qr_code` | optional | string |

## ClientInstantPaywall

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `cache_action` | optional | enum `CacheActionType` |
| `paywall_data` | optional | message `FeatureProductList` |
| `retry_in_sec` | optional | int32 |
| `request_mode` | optional | enum `ProductRequestMode` |
| `tabs` | repeated | message `PaywallTab` |

## ClientInstantPaywallList

| campo | label | tipo |
|---|---|---|
| `paywalls` | repeated | message `ClientInstantPaywall` |
| `entry_points` | repeated | message `PaywallEntryPoint` |

## ClientInterests

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `interests` | repeated | message `Interest` |
| `total` | optional | int32 |
| `group_id` | optional | int32 |
| `summary` | optional | string |
| `search_filter` | optional | string |
| `order` | optional | enum `InterestSortOrder` |
| `offset` | optional | int32 |
| `is_rejected` | optional | bool |
| `sections` | repeated | message `InterestSection` |
| `has_more` | optional | bool |
| `page_token` | optional | string |

## ClientInviteFlowStatus

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `InviteFlow` |
| `goal_progress` | optional | message `GoalProgress` |
| `display_title` | optional | string |
| `display_message` | optional | string |

## ClientInviteProviders

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `InviteFlow` |
| `providers` | repeated | message `InviteProvider` |
| `goal_progress` | optional | message `GoalProgress` |
| `title` | optional | string |
| `related_feature` | optional | enum `FeatureType` |

## ClientInviteResult

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `display_message` | optional | string |

## ClientJoinBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `membership_cta_text` | optional | string |

## ClientKnownForBadgeAwarded

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `chat_input_settings` | optional | message `InputSettings` |

## ClientLanguages

| campo | label | tipo |
|---|---|---|
| `languages` | repeated | message `Language` |

## ClientLeaveBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `membership_cta_text` | optional | string |

## ClientLexemes

| campo | label | tipo |
|---|---|---|
| `server_version` | optional | string |
| `lexemes` | repeated | message `Lexeme` |

## ClientLinkExternalProviderAndReloadOnboarding

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `onboarding_config` | optional | message `ClientOnboardingConfig` |

## ClientLiveVideos

| campo | label | tipo |
|---|---|---|
| `videos` | repeated | message `LiveVideo` |
| `hash` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientLivestreamAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `LivestreamAction` |
| `sdk_to_use` | optional | enum `SdkType` |
| `heartbeat_interval_sec` | optional | int32 |
| `parameters` | optional | message `LivestreamParameters` |
| `message_id` | optional | string |
| `serialized_message` | optional | string |
| `user` | optional | message `User` |
| `signaling_sdk_to_use` | optional | enum `SdkType` |
| `countdown_sec` | optional | int32 |
| `promo_blocks` | repeated | message `PromoBlock` |
| `earned_credits` | optional | int32 |
| `leave_reason` | optional | enum `LivestreamLeaveReason` |
| `stream_id` | optional | string |
| `final_screen` | optional | message `LivestreamFinalScreen` |
| `livestream_quality_settings` | optional | message `LivestreamQualitySettings` |
| `duration_sec` | optional | int32 |
| `report_sdk_errors` | optional | bool |
| `own_user` | optional | message `User` |
| `viewers_count` | optional | int32 |
| `block_after_sec` | optional | int32 |
| `leaderboard` | optional | message `LivestreamLeaderboard` |
| `message_cooldown_ms` | optional | int32 |
| `goal` | optional | message `LivestreamGoal` |
| `goal_settings` | optional | message `ClientLivestreamGoals` |
| `sharing_info` | optional | message `ClientSocialSharingProviders` |
| `playback_info` | optional | message `LivestreamRecordPlaybackInfo` |
| `reaction_id` | optional | string |
| `reaction_message_cooldown_ms` | optional | int32 |
| `agora_params` | optional | message `LivestreamAgoraSdkParams` |
| `chat_history` | optional | message `LivestreamChatHistory` |
| `centrifuge_params` | optional | message `LivestreamCentrifugeSdkParams` |
| `antmedia_params` | optional | message `LivestreamAntmediaSdkParams` |

## ClientLivestreamActionFailure

| campo | label | tipo |
|---|---|---|
| `explanation` | optional | message `PromoBlock` |
| `title` | optional | string |
| `message` | optional | string |
| `user` | optional | message `User` |

## ClientLivestreamGoals

| campo | label | tipo |
|---|---|---|
| `goals` | repeated | message `LivestreamGoalInfo` |
| `credits_slider` | optional | message `LivestreamGoalSlider` |
| `featured_goal_ids` | repeated | string |
| `show_first_streamer_reminder_in_sec` | optional | int32 |
| `show_other_streamer_reminders_every_sec` | optional | int32 |

## ClientLivestreamPaymentHistory

| campo | label | tipo |
|---|---|---|
| `screen_title` | optional | string |
| `message` | optional | string |
| `history_items` | repeated | message `LivestreamPaymentHistoryItem` |

## ClientLivestreamTips

| campo | label | tipo |
|---|---|---|
| `tips` | optional | message `LivestreamTips` |

## ClientLivestreamTokenPurchaseTransaction

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `result` | optional | enum `LivestreamTokenPurchaseResult` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `redirect_url` | optional | string |

## ClientLocations

| campo | label | tipo |
|---|---|---|
| `locations` | repeated | message `Location` |

## ClientLoginSuccess

| campo | label | tipo |
|---|---|---|
| `session_id` | required | string |
| `is_first_login` | optional | bool |
| `redirect_page` | optional | message `RedirectPage` |
| `user_info` | optional | message `User` |
| `encrypted_user_id` | optional | string |
| `onboarding_config` | optional | message `ClientOnboardingConfig` |
| `external_provider_token_refresh` | optional | enum `ExternalProviderType` |
| `default_landing_page` | optional | message `RedirectPage` |
| `secret_token` | optional | string |

## ClientModeratedPhotos

| campo | label | tipo |
|---|---|---|
| `albums` | repeated | message `Album` |

## ClientMovesMakingMoves

| campo | label | tipo |
|---|---|---|
| `choices` | repeated | message `MovesMakingMovesChoice` |
| `main_explanation_url` | optional | string |
| `selected_choice_id` | optional | int32 |
| `is_auto_selected` | optional | bool |
| `display_text` | optional | string |

## ClientMultiUploadPhoto

| campo | label | tipo |
|---|---|---|
| `album` | optional | message `Album` |

## ClientMultipleVotesResponses

| campo | label | tipo |
|---|---|---|
| `votes_responses` | repeated | message `ClientVoteResponse` |

## ClientMusicServices

| campo | label | tipo |
|---|---|---|
| `music_services` | repeated | message `MusicService` |

## ClientNetworkInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `NetworkConnectionType` |
| `mcc` | optional | string |
| `mmc` | optional | string |
| `ssid` | optional | string |
| `local_ip` | optional | string |
| `dns_ip` | repeated | string |

## ClientNextPromoBlocks

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `promo_block_response_params` | repeated | message `PromoBlockResponseParams` |

## ClientNotification

| campo | label | tipo |
|---|---|---|
| `id` | required | string |
| `title` | optional | string |
| `message` | optional | string |
| `display` | optional | enum `FeatureType` |
| `feature` | optional | enum `FeatureType` |
| `action` | required | enum `ActionType` |
| `urgent` | optional | bool |
| `action_text` | optional | string |
| `transaction_identifier` | optional | string |
| `url` | optional | string |
| `image_urls` | repeated | string |
| `type` | optional | enum `ClientNotificationType` (default 0) |
| `purchase_info` | optional | message `FeaturePrePurchaseInfo` |
| `cancel_action_text` | optional | string |
| `display_comment` | optional | string |
| `goal_progress` | optional | message `GoalProgress` |
| `photo_notification_info` | optional | message `PhotoNotificationInfo` |
| `import_providers` | optional | message `ExternalProviders` |
| `verified_information` | optional | message `ClientUserVerifiedGet` |
| `blocking` | optional | bool |
| `received_acitivity` | repeated | message `ReceivedActivity` |
| `alternative_actions` | repeated | message `CallToAction` |
| `credits_cost` | optional | int32 |
| `terms_conditions` | optional | string |
| `photos_quality` | optional | message `PhotosQuality` |
| `promo_block` | optional | message `PromoBlock` |
| `sharing_info` | optional | message `ClientSocialSharingProviders` |
| `delay` | optional | int32 |
| `tooltip_config` | optional | message `TooltipConfig` |
| `screen_story` | optional | message `UIScreenStory` |
| `promo_campaign_id` | optional | string |
| `flow_id` | optional | string |
| `inapp_info` | optional | message `InAppNotificationInfo` |
| `tag` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |
| `survey` | optional | message `Survey` |
| `product_type` | optional | enum `PaymentProductType` |
| `paywall_tabs` | repeated | message `PaywallTab` |
| `comms_campaign_id` | optional | string |
| `comms_message_id` | optional | string |
| `experimental_product_explanation` | optional | message `ClientProductExplanation` |

## ClientNotificationStats

| campo | label | tipo |
|---|---|---|
| `notification_id` | optional | string |
| `event` | optional | enum `CommonStatsEventType` |

## ClientOnboardingConfig

| campo | label | tipo |
|---|---|---|
| `pages` | repeated | message `OnboardingPage` |
| `registration_pages` | repeated | enum `OnboardingPageType` |

## ClientOpenChat

| campo | label | tipo |
|---|---|---|
| `chat_instance` | required | message `ChatInstance` |
| `photo_id` | optional | string |
| `max_unanswered_messages` | optional | int32 |
| `user` | optional | message `ChatUserInfo` |
| `is_chat_available` | optional | bool |
| `interests` | repeated | message `Interest` |
| `user_originated_message` | optional | bool |
| `unavailable_chat_bypass_text` | optional | string |
| `title` | optional | string |
| `interests_in_common` | optional | int32 |
| `chat_settings` | optional | message `ChatSettings` |
| `chat_messages` | repeated | message `ChatMessage` |
| `chat_user` | optional | message `User` |
| `blocking_feature` | optional | message `ApplicationFeature` |
| `encrypted_im_writing` | optional | string |
| `encrypted_comet_url` | optional | string |
| `promo_banners` | repeated | message `PromoBlock` |
| `initial_chat_screen` | optional | message `InitialChatScreen` |
| `min_messages_for_screenshot` | optional | int32 |
| `read_messages_timestamp` | optional | int64 |
| `conversation_details` | optional | message `Conversation` |
| `show_external_ads` | optional | bool |
| `last_seen_message_id` | optional | string |
| `prev_page_token` | optional | string |
| `next_page_token` | optional | string |
| `has_prev_messages` | optional | bool |
| `has_next_messages` | optional | bool |
| `is_not_interested` | optional | bool |
| `sync_token` | optional | string |
| `tooltips` | repeated | message `Tooltip` |

## ClientOpenMessenger

| campo | label | tipo |
|---|---|---|
| `contacts` | optional | message `ClientUserList` |
| `active_chat` | optional | message `ClientOpenChat` |
| `active_promo` | optional | enum `PromoBlockType` |
| `filters_config` | optional | message `CombinedFolderFiltersConfig` |

## ClientOwnProfile

| campo | label | tipo |
|---|---|---|
| `promo_banners` | repeated | message `PromoBlock` |

## ClientPasskeyAuthorizationChallenge

| campo | label | tipo |
|---|---|---|
| `get_credential_request_json` | optional | string |
| `relying_party_identifier` | optional | string |
| `challenge` | optional | string |

## ClientPasskeyRegistrationChallenge

| campo | label | tipo |
|---|---|---|
| `create_credential_request_json` | optional | string |
| `relying_party_identifier` | optional | string |
| `challenge` | optional | string |
| `user_id` | optional | string |
| `user_name` | optional | string |

## ClientPaymentProviderBanks

| campo | label | tipo |
|---|---|---|
| `payment_provider_banks` | repeated | message `PaymentProviderBank` |

## ClientPersonProfileEditForm

| campo | label | tipo |
|---|---|---|
| `options` | repeated | message `ClientProfileOption` |
| `promo_banners` | repeated | message `PromoBlock` |

## ClientPhonePinForm

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `PhoneCheckFlow` |
| `type` | optional | enum `PhoneNumberVerificationType` |
| `pin_length` | optional | int32 |
| `promo` | optional | message `PromoBlock` |
| `pin_auto_detection_timeout_ms` | optional | int32 |

## ClientPhotosStickers

| campo | label | tipo |
|---|---|---|
| `photos_stickers` | repeated | message `PhotoSticker` |
| `show_promo` | optional | bool |
| `promo_picture` | repeated | message `ApplicationFeaturePicture` |
| `has_more` | optional | bool |
| `page_token` | optional | string |

## ClientPicture

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `data` | optional | bytes |

## ClientPinForm

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `PinFlow` |
| `pin_length` | optional | int32 |
| `promo` | optional | message `PromoBlock` |

## ClientPlaidInstitutions

| campo | label | tipo |
|---|---|---|
| `plaid_institutions` | repeated | message `PlaidInstitution` |

## ClientProductExplanation

| campo | label | tipo |
|---|---|---|
| `screen_header` | optional | string |
| `promo` | optional | message `PromoBlock` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientProductPaymentConfig

| campo | label | tipo |
|---|---|---|
| `product_configs` | repeated | message `ProductPaymentConfig` |

## ClientProfileOption

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | required | string |
| `display_value` | required | string |
| `input_type` | optional | enum `InputTypes` |
| `max_chars` | optional | int32 |
| `input_parts` | repeated | message `ClientProfileOption` |
| `current_option_id` | optional | string |
| `help_text` | optional | string |
| `min_chars` | optional | int32 |
| `if_master_id` | optional | string |
| `if_master_value` | repeated | string |
| `checked` | optional | bool |
| `disabled` | optional | bool |
| `hint` | optional | string |
| `format_type` | optional | enum `InputFormatTypes` |
| `type` | optional | enum `ProfileOptionType` (default 0) |
| `possible_values` | repeated | message `ClientProfileOptionValue` |
| `icon_url` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `hp_element` | optional | int32 |
| `section_type` | optional | enum `UserSectionType` |
| `header` | optional | string |
| `editable` | optional | bool |
| `lifestyle_badge_type` | optional | enum `LifestyleBadgeType` |
| `max_parts` | optional | int32 |
| `supplementary_value` | optional | string |
| `promos` | repeated | message `PromoBlock` |
| `is_preferred` | optional | bool |
| `multimedia` | optional | message `Multimedia` |
| `placeholder_option_id` | optional | string |
| `non_deletable` | optional | bool |
| `flow_id` | optional | string |
| `is_weekly_question` | optional | bool |
| `target_attachment_id` | optional | string |
| `photo_id` | optional | string |

## ClientProfileOptionValue

| campo | label | tipo |
|---|---|---|
| `value` | optional | string |
| `display_value` | optional | string |
| `is_empty_value` | optional | bool |
| `other_display_value` | optional | string |
| `field_name` | optional | string |
| `is_user_defined` | optional | bool |
| `a11y_text` | optional | string |
| `hint` | optional | string |

## ClientProfileSummary

| campo | label | tipo |
|---|---|---|
| `banners` | repeated | message `PromoBlock` |

## ClientPromoBlocks

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientPromos

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `expiration_timestamp` | optional | int64 |

## ClientPromotedVideo

| campo | label | tipo |
|---|---|---|
| `video_provider_type` | optional | enum `PromoVideoProviderType` (default 1) |
| `video_source` | optional | string |
| `action` | optional | enum `ActionType` (default 0) |
| `sharing_providers` | repeated | message `SocialSharingProvider` |
| `youtube_channel` | optional | string |
| `title` | optional | string |
| `text` | optional | string |

## ClientProveAuthData

| campo | label | tipo |
|---|---|---|
| `auth_token` | optional | string |
| `otp_fallback_enabled` | optional | bool |

## ClientPurchaseReceipt

| campo | label | tipo |
|---|---|---|
| `transaction_identifier` | required | string |
| `purchase_success` | required | bool |
| `notification` | optional | message `ClientNotification` |
| `is_synchronous` | optional | bool |
| `productType` | optional | enum `PaymentProductType` |
| `payment_timeout` | optional | int32 |
| `cross_sell` | optional | message `CrossSell` |
| `hp_external_id` | optional | string |
| `check_status_details` | optional | message `CheckPurchaseStatusDetails` |
| `additional_credits_required` | optional | int32 |
| `payment_token` | optional | string |
| `rewarded_video_config` | optional | message `RewardedVideoConfig` |

## ClientPurchaseTransactionStatus

| campo | label | tipo |
|---|---|---|
| `transaction_identifier` | optional | string |
| `timeout` | optional | int32 |
| `status` | optional | enum `PaymentTransactionStatus` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientQuestions

| campo | label | tipo |
|---|---|---|
| `questions` | repeated | message `Question` |
| `categories` | repeated | message `QuestionCategory` |
| `own_photo` | optional | message `ApplicationFeaturePicture` |
| `other_photo` | optional | message `ApplicationFeaturePicture` |
| `total` | optional | int32 |

## ClientQuickHelloWithChat

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `title` | optional | string |
| `info_message` | optional | string |
| `chat_opener_message` | optional | string |
| `chat_openers` | repeated | message `ChatOpener` |
| `quick_hello_screen_settings` | optional | message `QuickHelloScreenSettings` |

## ClientQuizMatchFlow

| campo | label | tipo |
|---|---|---|
| `flow_status` | optional | enum `QuizMatchFlowStatus` |
| `big_reveal_profiles` | repeated | message `User` |
| `share_link` | optional | string |
| `suggested_matches` | repeated | message `QuizMatchSuggestedMatch` |
| `expire_timer_sec` | optional | int64 |

## ClientQuizUpdate

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `game_state` | optional | message `QuizState` |
| `time_sync_required` | optional | bool |

## ClientRecommendedHives

| campo | label | tipo |
|---|---|---|
| `hives_lists` | repeated | message `HivesList` |
| `page_token` | optional | string |
| `top_actions` | repeated | message `CallToAction` |

## ClientReferralCodeResult

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |

## ClientRegions

| campo | label | tipo |
|---|---|---|
| `country` | optional | message `Country` |
| `regions` | repeated | message `Region` |

## ClientReportTypes

| campo | label | tipo |
|---|---|---|
| `report_type` | repeated | message `UserReportType` |
| `title` | optional | string |
| `action_text` | optional | string |
| `comment` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `report_reasons` | repeated | message `UserReportReason` |

## ClientRequestActivityCounters

| campo | label | tipo |
|---|---|---|
| `requested_counters` | repeated | message `ActivityCounter` |

## ClientRequestNetworkInfo

| campo | label | tipo |
|---|---|---|
| `type` | repeated | enum `NetworkInfoType` |
| `upload_url` | optional | string |
| `content_url` | optional | string |
| `content_request_timeout_ms` | optional | int32 |
| `id` | optional | string |
| `content_upload_request_timeout_ms` | optional | int32 |
| `send_upload_response` | optional | enum `ExternalContentSendBack` |
| `upload_response_limit` | optional | int32 |
| `content` | optional | bytes |
| `traceroute_max_ttl` | optional | int32 |
| `traceroute_attempts_count` | optional | int32 |
| `traceroute_packet_size` | optional | int32 |

## ClientRequestVerification

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `status` | optional | message `UserVerificationMethodStatus` |
| `promo` | optional | message `PromoBlock` |

## ClientResources

| campo | label | tipo |
|---|---|---|
| `resources` | repeated | message `Resource` |

## ClientReviewEnhancedPhotos

| campo | label | tipo |
|---|---|---|
| `tasks` | repeated | message `EnhancedPhotoReviewTask` |
| `hint` | optional | string |

## ClientReviewUserInput

| campo | label | tipo |
|---|---|---|
| `input_passed_moderation` | optional | bool |
| `is_blocking` | optional | bool |

## ClientRewardedVideoStatuses

| campo | label | tipo |
|---|---|---|
| `statuses` | repeated | message `RewardedVideoStatus` |

## ClientRewardedVideos

| campo | label | tipo |
|---|---|---|
| `rewarded_videos` | repeated | message `RewardedVideoConfig` |
| `providers` | repeated | message `ProviderName` |

## ClientSampleFaces

| campo | label | tipo |
|---|---|---|
| `photos` | repeated | message `Photo` |
| `has_more` | optional | bool |
| `other_photo_action` | optional | enum `ActionType` |

## ClientSaveAnswer

| campo | label | tipo |
|---|---|---|
| `other_answer_id` | optional | int32 |
| `updated_info` | optional | message `QuestionsInfo` |

## ClientScreenStory

| campo | label | tipo |
|---|---|---|
| `presenting_style` | optional | enum `UIScreenStoryPresentingStyle` |
| `screen_story` | optional | message `UIScreenStory` |

## ClientSearchSettings

| campo | label | tipo |
|---|---|---|
| `context_type` | optional | enum `SearchType` |
| `current_settings` | optional | message `SearchSettingsValues` |
| `settings_form` | optional | message `SearchSettingsForm` |
| `extended_settings` | optional | message `ExtendedSearchSettings` |
| `game_mode` | optional | enum `GameMode` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `search_interest_form` | optional | message `SearchInterestForm` |

## ClientSecretCommentAdded

| campo | label | tipo |
|---|---|---|
| `secret_comment` | optional | message `SecretComment` |
| `is_subscribed` | optional | bool |

## ClientSecretComments

| campo | label | tipo |
|---|---|---|
| `secret_comments` | repeated | message `SecretComment` |
| `show_rules` | optional | bool |
| `rate_user` | optional | bool |
| `is_subscribed` | optional | bool |
| `my_icon_id` | optional | string |

## ClientSecurityCheckResult

| campo | label | tipo |
|---|---|---|
| `complete` | optional | bool |
| `success` | optional | bool |
| `error_text` | optional | string |
| `check_again_in` | optional | int32 |

## ClientSecurityPage

| campo | label | tipo |
|---|---|---|
| `security_page_id` | optional | string |
| `type` | optional | enum `SecurityPageType` |
| `image_url` | optional | string |
| `title` | optional | string |
| `text` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `main_value` | optional | string |
| `extra_value` | optional | string |
| `input_len` | optional | int32 |
| `external_providers` | optional | message `ExternalProviders` |
| `timeout` | optional | int32 |
| `skippable` | optional | bool |
| `check_again_in` | optional | int32 |
| `alternative_pages` | repeated | message `SecurityPageAlternative` |

## ClientSendArkoseEncryptedData

| campo | label | tipo |
|---|---|---|
| `blob` | optional | string |
| `skip_arkose` | optional | bool |

## ClientSendArkoseToken

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `error_message` | optional | string |

## ClientSendMobileAppLink

| campo | label | tipo |
|---|---|---|
| `success_text` | optional | string |
| `form` | optional | message `FormFailure` |

## ClientSendUserReport

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `promo` | optional | message `PromoBlock` |
| `feedback_limits` | repeated | message `FeedbackLimit` |

## ClientSentMultipleChatMessages

| campo | label | tipo |
|---|---|---|
| `chat_messages_received` | repeated | message `ChatMessageReceived` |

## ClientServerIntegrationResult

| campo | label | tipo |
|---|---|---|
| `result` | optional | enum `IntegrationResult` |
| `promo_block` | optional | message `PromoBlock` |

## ClientServerTestError

| campo | label | tipo |
|---|---|---|
| `errors` | repeated | string |

## ClientSessionChanged

| campo | label | tipo |
|---|---|---|
| `new_session_id` | optional | string |
| `is_registration_session` | optional | bool |

## ClientSigninToken

| campo | label | tipo |
|---|---|---|
| `token` | optional | string |

## ClientSocialLikeProviders

| campo | label | tipo |
|---|---|---|
| `providers` | repeated | message `SocialLikeProvider` |

## ClientSocialSharingProviders

| campo | label | tipo |
|---|---|---|
| `providers` | repeated | message `SocialSharingProvider` |
| `sharing_mode` | optional | enum `SocialSharingMode` |
| `shareable_object_id` | optional | string |
| `promo` | optional | message `PromoBlock` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ClientSpotlightMetaData

| campo | label | tipo |
|---|---|---|
| `spotlight_server` | optional | bytes |
| `picture_domain` | optional | string |
| `picture_query_string` | optional | string |
| `is_verification_enabled` | optional | bool |
| `can_view_online_status` | optional | bool |
| `is_rtl` | optional | bool |
| `spotlight_server_typed` | optional | message `SpotlightServerData` |

## ClientSppPromo

| campo | label | tipo |
|---|---|---|
| `super_powers_feature` | optional | message `ApplicationFeature` |
| `super_powers_trial_feature` | optional | message `ApplicationFeature` |
| `promos` | repeated | message `PromoBlock` |

## ClientStartPasswordRecovery

| campo | label | tipo |
|---|---|---|
| `verification_method` | optional | message `UserVerificationMethodStatus` |

## ClientStartProfileQualityWalkthrough

| campo | label | tipo |
|---|---|---|
| `screens` | repeated | enum `ProfileQualityWalkthroughStep` |
| `steps` | repeated | message `ProfileQualityWalkthroughStepInfo` |
| `explicit_navigation` | optional | message `ExplicitNavigation` |

## ClientStartSecurityWalkthrough

| campo | label | tipo |
|---|---|---|
| `pages` | repeated | message `SecurityWalkthroughPage` |
| `default_page` | optional | message `SecurityWalkthroughPage` |

## ClientStartup

| campo | label | tipo |
|---|---|---|
| `location_services` | repeated | enum `GeoLocationType` |
| `upgrade` | optional | message `ClientUpgrade` |
| `welcome_message` | optional | string |
| `launch_screen` | optional | string |
| `forbid_register_via_sms` | optional | bool |
| `is_push_enabled` | optional | bool |
| `startup_settings` | optional | message `StartupSettings` |
| `welcome_data` | optional | message `WelcomeData` |
| `platform_id` | optional | int32 |
| `dwarf_list` | repeated | message `DwarfInfo` |
| `landing_screen` | optional | message `RedirectPage` |
| `restore_timeout` | optional | int32 |
| `time_diff` | optional | int64 |
| `registration_promo` | optional | message `PromoBlock` |
| `game_mode_thresholds` | repeated | message `GameModeThreshold` |
| `anonymous_session_id` | optional | string |
| `game_mode_explanations` | repeated | message `PromoBlock` |
| `registration_settings` | optional | message `RegistrationSettings` |
| `time_settings` | optional | message `TimeSettings` |
| `start_paywall` | optional | message `StartPaywall` |

## ClientStickerPacks

| campo | label | tipo |
|---|---|---|
| `sticker_packs` | repeated | message `StickerPack` |
| `recent_stickers` | repeated | message `Sticker` |
| `first_time` | optional | bool |

## ClientStudentEmailVerificationFlow

| campo | label | tipo |
|---|---|---|
| `screens` | repeated | message `StudentEmailVerificationScreen` |

## ClientSubscribedHives

| campo | label | tipo |
|---|---|---|
| `subscriptions` | repeated | message `HiveBasicInfo` |

## ClientSwitchProfileMode

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |

## ClientTestNextGenService

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |
| `date_ts` | optional | int64 |
| `instance_name` | optional | string |

## ClientTimeSettings

| campo | label | tipo |
|---|---|---|
| `time_settings` | optional | message `TimeSettings` |

## ClientTwins

| campo | label | tipo |
|---|---|---|
| `users` | repeated | message `User` |
| `total_count` | optional | int32 |
| `description` | optional | string |
| `image_url` | optional | string |
| `check_again_in` | optional | int32 |
| `user_action` | optional | enum `ActionType` |
| `promo_banners` | repeated | message `PromoBlock` |
| `sharing_provider_types` | repeated | enum `ExternalProviderType` |

## ClientUnsubscribeAlternative

| campo | label | tipo |
|---|---|---|
| `promo_offer` | optional | message `PromoBlock` |

## ClientUpdateHive

| campo | label | tipo |
|---|---|---|
| `info` | optional | message `HiveBasicInfo` |

## ClientUpdateShareDate

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |

## ClientUpdatedAskMeAboutHint

| campo | label | tipo |
|---|---|---|
| `entry_point` | optional | message `AskMeAboutHintEntryPoint` |

## ClientUpgrade

| campo | label | tipo |
|---|---|---|
| `notice_message` | required | string |
| `compulsory` | required | bool |
| `url` | optional | string |
| `notice_header` | optional | string |
| `action_type` | optional | string |
| `action_text` | optional | string |
| `image_url` | repeated | string |
| `cancel_text` | optional | string |
| `action` | optional | enum `ActionType` |

## ClientUploadPhoto

| campo | label | tipo |
|---|---|---|
| `album` | optional | message `Album` |
| `guid` | optional | string |
| `photo` | optional | message `Photo` |

## ClientUrlPreview

| campo | label | tipo |
|---|---|---|
| `is_async` | optional | bool |
| `url_preview` | optional | message `UrlPreview` |

## ClientUserDataIncomplete

| campo | label | tipo |
|---|---|---|
| `data_type` | repeated | enum `UserDataType` |
| `user_fields` | repeated | enum `UserField` |
| `require_verification` | optional | bool |

## ClientUserError

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `error` | optional | message `ServerErrorMessage` |

## ClientUserList

| campo | label | tipo |
|---|---|---|
| `section` | repeated | message `ListSection` |
| `total_sections` | optional | int32 |
| `total_count` | optional | int32 |
| `version` | optional | string |
| `spotlight_version` | optional | string |
| `load_more_feature` | optional | message `ApplicationFeature` |
| `title` | optional | string |
| `description` | optional | string |
| `promo_block` | optional | message `PromoBlock` |
| `promo_features` | repeated | message `ApplicationFeature` |
| `promo_banners` | repeated | message `PromoBlock` |
| `is_ready` | optional | bool |
| `refresh_in` | optional | int32 |
| `extended_filters_enabled` | optional | bool |
| `filters_config` | optional | message `CombinedFolderFiltersConfig` |
| `update_timestamp` | optional | int64 |
| `promo_block_response_params` | repeated | message `PromoBlockResponseParams` |
| `last_user_id` | optional | string |
| `promotional_search_filter` | optional | message `PromotionalUserSearchSettings` |
| `livestream_management_info` | optional | message `LivestreamManagementInfo` |
| `section_headers` | repeated | message `ListSection` |
| `page_token` | optional | string |
| `sync_token` | optional | string |
| `delay_sec` | optional | int32 |
| `disable_auto_load` | optional | bool |
| `collections` | repeated | message `ListCollection` |
| `sort_config` | optional | message `ListSortingConfig` |
| `show_large_profiles` | optional | bool |
| `feed_id` | optional | string |
| `request_id` | optional | string |

## ClientUserRemoveVerify

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `form` | optional | message `FormFailure` |
| `verified_source` | optional | message `ClientUserVerifiedGet` |
| `show_confirmation_if_verification_lost` | optional | bool |

## ClientUserSubstitute

| campo | label | tipo |
|---|---|---|
| `user_substitute` | optional | message `UserSubstitute` |

## ClientUserVerifiedGet

| campo | label | tipo |
|---|---|---|
| `display_message` | optional | string |
| `methods` | repeated | message `UserVerificationMethodStatus` |
| `is_verified` | optional | bool |
| `verification_status` | optional | enum `VerificationStatus` |

## ClientUserVerify

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `form` | optional | message `FormFailure` |
| `verified_source` | optional | message `ClientUserVerifiedGet` |
| `info_text` | optional | string |
| `change_password_token` | optional | string |

## ClientUsers

| campo | label | tipo |
|---|---|---|
| `users` | repeated | message `User` |
| `user_errors` | repeated | message `ClientUserError` |
| `delay_sec` | optional | int32 |

## ClientValidatePurchase

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `validation_data` | optional | string |

## ClientValidateUserField

| campo | label | tipo |
|---|---|---|
| `valid` | optional | bool |
| `error_message` | optional | string |
| `confirmation_header` | optional | string |
| `confirmation_message` | optional | string |
| `error_type` | optional | enum `FieldValidationErrorType` |
| `confirmation_ok_text` | optional | string |
| `confirmation_cancel_text` | optional | string |
| `suggested_value` | optional | string |
| `phone_number_confirmation_type` | optional | enum `PhoneNumberVerificationType` |
| `prefix_country` | optional | message `Country` |

## ClientVerificationAccessRestrictions

| campo | label | tipo |
|---|---|---|
| `method` | optional | message `VerificationAccessObject` |
| `updated_restrictions` | optional | message `VerificationAccessRestrictions` |

## ClientVideoConferenceBroadcastParameters

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |
| `broadcast` | optional | message `VideoConferenceBroadcast` |

## ClientVideoConferenceBroadcastStop

| campo | label | tipo |
|---|---|---|
| `is_graceful` | optional | bool |

## ClientVideoConferenceJoinParameters

| campo | label | tipo |
|---|---|---|
| `connection` | optional | message `VideoConferenceConnection` |

## ClientVoteResponse

| campo | label | tipo |
|---|---|---|
| `vote_response_type` | required | enum `VoteResponseType` |
| `message` | required | string |
| `person_id` | optional | string |
| `current_user_image_id` | optional | string |
| `other_user_image_id` | optional | string |
| `can_chat` | optional | bool |
| `other_user_gender` | optional | enum `SexType` |
| `match_mode` | optional | enum `GameMode` |
| `accent_color` | optional | int32 |
| `can_smile` | optional | bool |
| `is_crush_match` | optional | bool |
| `match_params` | optional | message `MatchParams` |
| `goal_progress` | optional | message `GoalProgress` |
| `allow_chat_from_match_screen` | optional | bool |
| `chat_settings` | optional | message `ChatSettings` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `show_skipped_chat_blocker` | optional | bool |
| `quota` | optional | message `VotingQuota` |
| `chat_openers_from_match_screen` | repeated | message `ChatOpener` |
| `chat_messages` | repeated | message `ChatMessage` |
| `other_user_profile_photo` | optional | message `Photo` |

## ClientWatchLiveLocation

| campo | label | tipo |
|---|---|---|
| `initial_location` | optional | message `GeoLocation` |
| `screen` | optional | message `UIScreen` |
| `centrifuge_params` | optional | message `CentrifugeSdkParams` |

## ClientWebrtcCallState

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |
| `state` | optional | enum `WebrtcCallActionType` |
| `reason` | optional | enum `WebrtcCallDisconnectReason` |
| `caller_candidates` | optional | string |
| `caller_sdp` | optional | string |
| `answer_candidates` | optional | string |
| `answer_sdp` | optional | string |
| `enabled_streams` | optional | message `WebrtcEnabledStreams` |
| `can_receive_streams` | optional | message `WebrtcEnabledStreams` |

## ClientWebrtcStartCall

| campo | label | tipo |
|---|---|---|
| `server_configs` | repeated | message `WebrtcServerConfig` |
| `other_user` | optional | message `User` |
| `call_id` | optional | string |
| `heartbeat_period` | optional | int32 |
| `max_video_kbitrate` | optional | int32 |
| `max_video_framerate` | optional | int32 |
| `enable_video` | optional | bool |
| `enable_audio` | optional | bool |
| `trusted_call` | optional | bool |
| `enabled_streams` | optional | message `WebrtcEnabledStreams` |
| `feedback_type` | optional | enum `FeedbackType` |
| `screen_orientation` | optional | enum `ScreenOrientationType` |
| `context` | optional | enum `ClientSource` |
| `quiz_game_available` | optional | bool |
| `video_size` | optional | message `VideoSize` |

## ClientWhatsNew

| campo | label | tipo |
|---|---|---|
| `promos` | repeated | message `WhatsNewPage` |

## ClientWhatsNewStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |

## ClientWouldYouRatherGameAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `WouldYouRatherAction` |
| `game` | optional | message `WouldYouRatherGame` |
| `max_waiting_time_sec` | optional | int32 |
| `promo_block` | optional | message `PromoBlock` |

## ClientWouldYouRatherGameEvent

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `WouldYouRatherEvent` |
| `game_id` | optional | string |
| `user` | optional | message `User` |
| `questions` | repeated | message `Question` |
| `question_id` | optional | int32 |
| `answer_id` | optional | int32 |
| `reaction` | optional | string |
| `current_ts` | optional | int64 |
| `next_ts` | optional | int64 |
| `game` | optional | message `WouldYouRatherGame` |

## ClientXpiEvaluate

| campo | label | tipo |
|---|---|---|
| `gates` | repeated | message `XpiEvaluateGateResult` |
| `experiments` | repeated | message `XpiEvaluateExperimentResult` |
| `evaluated_at_ms` | optional | int64 |

## ClipMetadata

| campo | label | tipo |
|---|---|---|
| `question_id` | optional | int32 |
| `question_position` | optional | message `FloatPoint` |
| `question_angle` | optional | float |
| `scaling` | optional | float |
| `duration_seconds` | optional | int32 |
| `is_viewed` | optional | bool |
| `is_accessible` | optional | bool |
| `expired_ts` | optional | int64 |

## CloudPushNotificationStats

| campo | label | tipo |
|---|---|---|
| `push_id` | optional | string |
| `type` | optional | enum `OldPushTypes` |
| `subtype` | optional | string |

## CloudPushSettingsStats

| campo | label | tipo |
|---|---|---|
| `authorization_status` | optional | enum `CloudPushSettingState` |
| `importance` | optional | enum `CloudPushImportance` |
| `notification_center` | optional | enum `CloudPushSettingState` |
| `lock_screen` | optional | enum `CloudPushSettingState` |
| `alert` | optional | enum `CloudPushSettingState` |
| `alert_style` | optional | enum `CloudPushAlertType` |
| `app_icon_badge` | optional | enum `CloudPushSettingState` |
| `sound` | optional | enum `CloudPushSettingState` |
| `channel_statuses` | repeated | message `NotificationChannelStatus` |

## CodecInfo

| campo | label | tipo |
|---|---|---|
| `media_type` | optional | enum `MediaType` |
| `encoder` | optional | string |
| `decoder` | optional | string |

## Color

| campo | label | tipo |
|---|---|---|
| `red` | optional | float |
| `green` | optional | float |
| `blue` | optional | float |
| `alpha` | optional | float |

## CombinedConnectionsSettings

| campo | label | tipo |
|---|---|---|
| `sections` | repeated | message `ListSection` |
| `chat_request_launches_into_preview` | optional | bool |

## CombinedFolderFilter

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `type` | optional | enum `CombinedFolderFilterType` |
| `folder` | optional | enum `FolderTypes` |
| `filter` | optional | enum `UserListFilter` |
| `counter` | optional | int32 |

## CombinedFolderFiltersConfig

| campo | label | tipo |
|---|---|---|
| `filters` | repeated | message `CombinedFolderFilter` |
| `current_filter` | optional | int32 |
| `auto_open` | optional | bool |
| `send_stats` | optional | bool |

## CometConfiguration

| campo | label | tipo |
|---|---|---|
| `path` | optional | string |
| `sequence` | optional | string |
| `comet_user_id` | optional | string |

## CommonPlace

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `image_url` | optional | string |
| `icon_url` | optional | string |
| `disabled` | optional | bool |
| `people_count` | optional | int32 |
| `accent_color` | optional | int32 |
| `last_visited_time` | optional | int64 |
| `category` | optional | string |
| `id` | required | string |
| `address` | optional | string |
| `distance` | optional | string |
| `location` | optional | message `GeoLocation` |
| `badge_new_people` | optional | string |
| `sort_value` | optional | int32 |
| `large_icon_url` | optional | string |
| `address_full` | optional | string |
| `allowed_update_types` | repeated | enum `CommonPlacesUpdateType` |
| `status` | optional | enum `CommonPlaceStatus` |
| `imported_from` | optional | message `ExternalProvider` |
| `date_category` | optional | string |
| `visit_id` | optional | string |
| `is_new` | optional | bool |

## CommonStats

| campo | label | tipo |
|---|---|---|
| `source` | optional | enum `CommonStatsSource` |
| `event` | optional | enum `CommonStatsEventType` |
| `context` | optional | enum `ClientSource` |
| `related_feature` | optional | enum `FeatureType` |
| `chat_instance_id` | optional | string |
| `promo_campaign_id` | optional | string |

## ComplimentsSmartPrompt

| campo | label | tipo |
|---|---|---|
| `user_section_type` | optional | enum `UserSectionType` |
| `texts` | repeated | string |
| `duration` | optional | message `Duration` |

## ComplimentsStats

| campo | label | tipo |
|---|---|---|
| `review_before_send_violations` | repeated | string |
| `overlay_stats` | optional | message `OverlayStats` |

## ConnectionAddress

| campo | label | tipo |
|---|---|---|
| `host` | optional | string |
| `port` | optional | int32 |
| `address_source` | optional | enum `ConnectionAddressSource` |
| `secure` | optional | bool |

## ConnectionInfo

| campo | label | tipo |
|---|---|---|
| `network_connection_type` | optional | enum `NetworkConnectionType` |
| `calculated_speed` | optional | int32 |
| `connected_to` | optional | message `ConnectionAddress` |

## ConnectionStatusIndicatorInfo

| campo | label | tipo |
|---|---|---|
| `indicator` | optional | enum `ConnectionStatusIndicator` |
| `changed_at` | optional | int64 |
| `text` | optional | string |

## ConsumableProduct

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `activation_status` | optional | enum `ProductActivationStatus` |
| `name` | optional | string |
| `status_label` | optional | string |
| `icon` | optional | message `ApplicationFeaturePicture` |
| `balance` | optional | int32 |
| `expiration_timestamp` | optional | int64 |
| `start_timestamp` | optional | int64 |

## ContactImport

| campo | label | tipo |
|---|---|---|
| `import_id` | optional | string |
| `contacts` | repeated | message `PhonebookContact` |
| `import_others` | optional | bool |

## ContactImportProgress

| campo | label | tipo |
|---|---|---|
| `contacts` | repeated | message `PhonebookContact` |
| `display_text` | optional | string |
| `header_text` | optional | string |
| `required_contact_count` | optional | int32 |
| `legal_info` | optional | string |
| `client_should_send_sms` | optional | bool |
| `sms_content_text` | optional | string |
| `view` | optional | enum `ContactListView` |
| `invite_text` | optional | string |
| `app_link_url` | optional | string |
| `total_selectable` | optional | int32 |

## ContactsForCredits

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ContactsForCreditsType` |
| `open_chat` | optional | message `OpenChatAction` |
| `header` | optional | string |
| `mssg` | optional | string |
| `credits_cost` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `balance_text` | optional | string |

## ContactsPickerStats

| campo | label | tipo |
|---|---|---|
| `phone_number` | optional | string |

## Conversation

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `type` | optional | enum `ConversationType` |
| `name` | optional | string |
| `logo` | optional | message `ApplicationFeaturePicture` |
| `large_logo_url` | optional | string |
| `display_message` | optional | string |
| `user` | optional | message `User` |
| `participants` | repeated | message `User` |
| `available_actions` | repeated | enum `ConversationAction` |
| `is_starred` | optional | bool |
| `new_messages_count` | optional | int32 |
| `sort_timestamp` | optional | int64 |
| `update_timestamp` | optional | int64 |
| `display_image` | optional | string |
| `online_participants_count` | optional | int32 |
| `participants_count` | optional | int32 |
| `display_participants` | repeated | message `User` |
| `is_removed` | optional | bool |
| `update_timestamp_msec` | optional | int64 |
| `admin_user_id` | optional | string |
| `hive_id` | optional | string |
| `pending_join_requests_count` | optional | int32 |
| `hive_type` | optional | enum `HiveType` |

## ConversationError

| campo | label | tipo |
|---|---|---|
| `error_type` | optional | enum `ConversationErrorType` |
| `error_code` | optional | string |
| `error_message` | optional | string |
| `channel` | optional | string |

## ConversationEvent

| campo | label | tipo |
|---|---|---|
| `event_type` | optional | enum `ConversationEventType` |
| `error` | optional | message `ConversationError` |

## ConversationFieldFilter

| campo | label | tipo |
|---|---|---|
| `projection` | repeated | enum `ConversationField` |

## ConversationLastReadMessage

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `message_id` | optional | string |
| `read_ts` | optional | int64 |

## ConversationParticipant

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `status` | optional | enum `ConversationParticipantStatus` |

## ConversationSystemMessage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ConversationSystemMessageType` |
| `conversation_id` | optional | string |

## ConversationsSettings

| campo | label | tipo |
|---|---|---|
| `centrifuge_params` | optional | message `CentrifugeSdkParams` |
| `errors_to_report` | repeated | enum `ConversationErrorType` |
| `conversations_polling_period_sec` | optional | int32 |
| `activity_polling_period_sec` | optional | int32 |
| `max_num_of_participants` | optional | int32 |
| `max_group_name_length` | optional | int32 |

## Country

| campo | label | tipo |
|---|---|---|
| `id` | required | int32 |
| `name` | required | string |
| `phone_prefix` | optional | string |
| `iso_code` | optional | string |
| `flag_symbol` | optional | string |
| `phone_prefix_length` | optional | int32 |
| `phone_number_length` | optional | int32 |
| `phone_length` | optional | message `Range` |

## CovidPreference

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |

## CovidPreferenceButton

| campo | label | tipo |
|---|---|---|
| `covid_preference` | optional | message `CovidPreference` |
| `next_category_id` | optional | string |
| `hp_element_id` | optional | int32 |

## CovidPreferenceCategory

| campo | label | tipo |
|---|---|---|
| `category_id` | optional | string |
| `image_url` | optional | string |
| `name` | optional | string |
| `buttons` | repeated | message `CovidPreferenceButton` |
| `hp_element_id` | optional | int32 |

## CovidPreferencesInfo

| campo | label | tipo |
|---|---|---|
| `covid_preferences` | repeated | message `CovidPreference` |
| `updated_at` | optional | int64 |

## CreditCardScannerConfig

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `CreditCardScannerType` |
| `enabled` | optional | bool |

## CreditPromoPopup

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `CreditPromoPopupType` |
| `days_till_expire` | optional | int32 |
| `credits_amount` | optional | int32 |
| `seconds_till_expire` | optional | int32 |

## CreditsFeatureList

| campo | label | tipo |
|---|---|---|
| `features` | repeated | message `ApplicationFeature` |

## CreditsFromFriendsStats

| campo | label | tipo |
|---|---|---|
| `notification_id` | optional | string |
| `invited_count` | optional | int32 |

## CreditsRewards

| campo | label | tipo |
|---|---|---|
| `description` | optional | string |
| `current_index` | optional | int32 |
| `circles` | repeated | message `CircleDescription` |

## CrossSell

| campo | label | tipo |
|---|---|---|
| `transaction` | optional | message `PurchaseTransactionSetup` |
| `promo` | optional | message `PromoBlock` |
| `order_recap` | optional | message `OrderRecap` |
| `order_recap_promo` | optional | message `PromoBlock` |

## CustomEventSampling

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |
| `sampling_rate` | optional | double |

## CustomTracesSamplingRate

| campo | label | tipo |
|---|---|---|
| `transaction_name` | optional | string |
| `sampling_rate` | optional | double |

## DailyReward

| campo | label | tipo |
|---|---|---|
| `image_url` | optional | string |
| `name` | optional | string |
| `promo_block` | optional | message `PromoBlock` |
| `hint` | optional | string |
| `state` | optional | enum `DailyRewardState` |

## DataCollectionConfig

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `DataCollectionType` |
| `enabled` | optional | bool |
| `inter_batch_interval_minutes` | optional | int32 |
| `batch_size` | optional | int32 |
| `data_collection_expiration_milliseconds` | optional | int32 |

## DataPushPayload

| campo | label | tipo |
|---|---|---|
| `v` | optional | int32 |
| `id` | optional | string |
| `tp` | optional | enum `ObjectType` |
| `ch` | optional | int32 |
| `tl` | optional | int32 |
| `bd` | optional | string |

## Date

| campo | label | tipo |
|---|---|---|
| `year` | optional | int32 |
| `month` | optional | int32 |
| `day` | optional | int32 |

## DateElement

| campo | label | tipo |
|---|---|---|
| `position` | optional | int32 |
| `placeholder` | optional | string |
| `title` | optional | string |
| `length` | optional | int32 |
| `a11y_text` | optional | string |

## DateFormat

| campo | label | tipo |
|---|---|---|
| `day` | optional | message `DateElement` |
| `month` | optional | message `DateElement` |
| `year` | optional | message `DateElement` |

## DateNightDate

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `text` | optional | string |
| `is_enabled` | optional | bool |
| `is_selected` | optional | bool |

## DateNightDateGroup

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `is_enabled` | optional | bool |
| `date_list` | repeated | message `DateNightDate` |

## DateNightDates

| campo | label | tipo |
|---|---|---|
| `possible_dates` | repeated | int64 |
| `selected_date` | optional | int64 |
| `group_list` | repeated | message `DateNightDateGroup` |

## DatingHubCarousel

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `icon_emoji` | optional | string |
| `items` | repeated | message `DatingHubCarouselItem` |
| `dating_hub_category_id` | optional | string |

## DatingHubCarouselItem

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `image_url` | optional | string |
| `dating_hub_experience_id` | optional | string |
| `rating_text` | optional | string |

## DatingHubExperienceMsgInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `title` | optional | string |
| `category` | optional | string |
| `address` | optional | string |
| `image_url` | optional | message `ApplicationFeaturePicture` |
| `dating_hub_category_id` | optional | string |
| `subtitle` | optional | string |
| `text_message` | optional | string |
| `experience_type` | optional | enum `DatingHubExperienceType` |

## DatingHubKeyDetail

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `DatingHubKeyDetailType` |
| `text` | optional | string |
| `action` | optional | message `Action` |

## DatingHubOpeningDays

| campo | label | tipo |
|---|---|---|
| `open_state_formatted` | optional | string |
| `next_shift_formatted` | optional | string |
| `days` | repeated | message `DatingHubOpeningHoursDay` |

## DatingHubOpeningHoursDay

| campo | label | tipo |
|---|---|---|
| `day_of_the_week_formatted` | optional | string |
| `schedule_formatted` | repeated | string |
| `is_highlighted` | optional | bool |

## DatingHubPhotos

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `photos` | repeated | message `ApplicationFeaturePicture` |

## DatingHubSection

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `DatingHubSectionType` |
| `carousel` | optional | message `DatingHubCarousel` |
| `promo_block` | optional | message `PromoBlock` |

## DatingIntent

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `style` | optional | enum `DatingIntentStyle` |
| `hp_element` | optional | int32 |

## DebugLog

| campo | label | tipo |
|---|---|---|
| `log_type` | optional | string |
| `message` | optional | string |

## DeleteAccountAlternative

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `DeleteAccountAlternativeType` |
| `text` | optional | string |
| `title` | optional | string |
| `icon_url` | optional | string |
| `promo_block` | optional | message `PromoBlock` |

## DeleteAccountReasonType

| campo | label | tipo |
|---|---|---|
| `reason_code` | required | string |
| `text` | required | string |
| `hint` | optional | string |
| `comment_placeholder` | optional | string |
| `comment_max_length` | optional | int32 |
| `promos` | repeated | message `PromoBlock` |

## DeleteAccountSurveyItem

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `icon_url` | optional | string |
| `reasons` | repeated | message `DeleteAccountReasonType` |
| `hp_element_id` | optional | int32 |
| `show_promo` | optional | bool |
| `promos` | repeated | message `PromoBlock` |

## DeleteChatMessage

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `delete_reason` | optional | enum `DeleteChatMessageReason` |

## DeleteChatMessageResult

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |

## DevFeature

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `enabled` | optional | bool |
| `state` | optional | enum `DevFeatureState` |

## DeviceInfo

| campo | label | tipo |
|---|---|---|
| `manufacturer` | optional | string |
| `model` | optional | string |
| `os_version` | optional | string |
| `form_factor` | optional | enum `DeviceFormFactor` |
| `screen_density` | optional | float |
| `os_sdk_version` | optional | string |
| `is_vm` | optional | bool |
| `webcam_available` | optional | bool |
| `can_run_livestreams` | optional | bool |
| `architecture` | optional | string |
| `identifier` | optional | string |
| `platform_type` | optional | enum `PlatformType` |
| `os_build` | optional | string |
| `os_is_rooted` | optional | bool |
| `opengl_version` | optional | string |
| `screen_height` | optional | int32 |
| `screen_width` | optional | int32 |

## DirectAdUnit

| campo | label | tipo |
|---|---|---|
| `unit_id` | optional | string |
| `sdk_unit_id` | optional | string |
| `is_any_size` | optional | bool |
| `width` | optional | int32 |
| `height` | optional | int32 |
| `refresh_ms` | optional | int64 |
| `is_video` | optional | bool |
| `cache_properties` | optional | message `CacheProperties` |
| `timer_sec` | optional | int32 |
| `platform_type` | optional | enum `DirectAdPlatformType` |
| `format` | optional | enum `DirectAdFormat` |
| `context` | optional | enum `ClientSource` |
| `configuration` | repeated | message `DirectAdUnitConfiguration` |

## DirectAdUnitConfiguration

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `DirectAdType` |
| `timer_ms` | optional | int32 |
| `custom_format_id` | optional | string |

## DiscoverTabConfig

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `has_filters` | optional | bool |
| `name` | optional | string |
| `header` | optional | string |
| `subheader` | optional | string |
| `hp_element` | optional | int32 |
| `is_unread` | optional | bool |

## DiscoverTabsConfig

| campo | label | tipo |
|---|---|---|
| `default_tab_context` | optional | enum `ClientSource` |
| `tab_configs` | repeated | message `DiscoverTabConfig` |

## DsaReport

| campo | label | tipo |
|---|---|---|
| `header_logo` | optional | message `ApplicationFeaturePicture` |
| `header_text` | optional | string |
| `content` | optional | string |
| `buttons` | repeated | message `CallToAction` |

## Duration

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `duration_sec` | optional | int32 |
| `text` | optional | string |
| `reporting_settings` | optional | message `LiveLocationReportingSettings` |

## DwarfInfo

| campo | label | tipo |
|---|---|---|
| `code` | optional | int32 |
| `token` | optional | string |

## DwarfsStats

| campo | label | tipo |
|---|---|---|
| `dwarf_codes` | repeated | int32 |

## EmbeddedVideo

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `is_processing` | optional | bool |
| `format` | optional | message `VideoFormat` |
| `id` | optional | string |
| `is_silent` | optional | bool |
| `video_frame` | optional | message `FloatRectangle` |

## EnabledGameMode

| campo | label | tipo |
|---|---|---|
| `game_mode` | optional | enum `GameMode` |
| `enabled` | optional | bool |
| `available` | optional | bool |
| `can_toggle_availability` | optional | bool |
| `unavailable_since_date` | optional | int64 |
| `name` | optional | string |

## EncountersQueueSettings

| campo | label | tipo |
|---|---|---|
| `max_queue_size` | optional | int32 |
| `min_queue_size` | optional | int32 |
| `max_request_size` | optional | int32 |
| `tooltips` | repeated | message `Tooltip` |
| `initial_queue_size` | optional | int32 |
| `show_swipe_tutorial` | optional | bool |
| `show_voting_buttons_for_number_of_votes` | optional | int32 |
| `num_of_completed_votes_to_report` | optional | int32 |
| `cache_expiration_time_sec` | optional | int32 |
| `scroll_back_buffer_size` | optional | int32 |

## EncountersQueueStateItem

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `state` | optional | enum `EncountersUserState` |

## EncountersRequest

| campo | label | tipo |
|---|---|---|
| `limit` | optional | int32 |
| `users_field_filter` | optional | message `UserFieldFilter` |

## EnhancedPhotoReviewTask

| campo | label | tipo |
|---|---|---|
| `task_id` | optional | string |
| `enhanced_photo` | optional | message `Photo` |
| `original_photo` | optional | message `Photo` |

## ErrorTags

| campo | label | tipo |
|---|---|---|
| `level_1` | optional | string |
| `level_2` | optional | string |
| `level_3` | optional | string |

## EventRate

| campo | label | tipo |
|---|---|---|
| `time_interval` | optional | int32 |
| `events_count` | optional | int32 |

## Experience

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `type` | optional | enum `ExperienceType` |
| `name` | optional | string |
| `organization_name` | optional | string |
| `period_description` | optional | string |
| `selected` | optional | bool |
| `source` | optional | enum `ExperienceSource` |
| `date_from` | optional | message `Date` |
| `date_to` | optional | message `Date` |
| `subdivision_name` | optional | string |
| `moderation_failed` | optional | bool |
| `external_provider` | optional | enum `ExternalProviderType` |
| `name_length_limit` | optional | int32 |
| `organization_name_length_limit` | optional | int32 |

## ExperienceForm

| campo | label | tipo |
|---|---|---|
| `experiences` | repeated | message `Experience` |
| `type` | optional | enum `ExperienceType` |
| `max_experiences` | optional | int32 |
| `explanation` | optional | message `PromoBlock` |
| `possible_values` | repeated | message `ClientProfileOptionValue` |
| `banners` | repeated | message `PromoBlock` |

## ExperienceImport

| campo | label | tipo |
|---|---|---|
| `types` | repeated | enum `ExperienceType` |

## ExperimentalClientConfirmEmail

| campo | label | tipo |
|---|---|---|
| `experimental_success` | optional | bool |
| `form` | optional | message `FormFailure` |

## ExperimentalClientLivePhotos

| campo | label | tipo |
|---|---|---|
| `results` | repeated | message `ExperimentalLivePhoto` |

## ExperimentalExternalInterest

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `picture_url` | optional | string |

## ExperimentalLivePhoto

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `user` | optional | message `User` |

## ExperimentalLivePhotoStats

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `seconds_in_section` | optional | int32 |
| `type` | optional | enum `ExperimentalLivePhotoStatsType` |

## ExperimentalMessageCheckerConfig

| campo | label | tipo |
|---|---|---|
| `message_text` | optional | bytes |

## ExperimentalMessageCheckerStats

| campo | label | tipo |
|---|---|---|
| `status` | optional | bytes |

## ExperimentalRushHourConfig

| campo | label | tipo |
|---|---|---|
| `active` | optional | bool |
| `in_progress` | optional | bool |
| `likes_total` | optional | int32 |
| `time_total` | optional | int32 |
| `likes_left` | optional | int32 |
| `time_left` | optional | int32 |

## ExperimentalServerConfirmEmail

| campo | label | tipo |
|---|---|---|
| `experimental_pin_code` | optional | string |

## ExperimentalServerGetLivePhotos

| campo | label | tipo |
|---|---|---|
| `last_live_photo_id` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ExplicitNavigation

| campo | label | tipo |
|---|---|---|
| `primary_button` | optional | string |
| `secondary_button` | optional | string |

## ExtendedGender

| campo | label | tipo |
|---|---|---|
| `uid` | optional | int32 |
| `sex_type` | optional | enum `SexType` |
| `name` | optional | string |
| `show_me_in_searches_as` | optional | enum `SexType` |
| `show_gender_mapping` | optional | bool |
| `intersex_experience` | optional | enum `IntersexExperience` |
| `show_as_base_gender` | optional | bool |

## ExtendedGendersList

| campo | label | tipo |
|---|---|---|
| `genders` | repeated | message `ExtendedGender` |

## ExtendedSearchFilter

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `display_text` | optional | string |
| `select_type` | optional | enum `SelectType` |
| `options` | repeated | message `ExtendedSearchOption` |
| `additional_options` | repeated | message `ExtendedSearchOption` |
| `type` | optional | enum `ProfileOptionType` |
| `icon_url` | optional | string |
| `title` | optional | string |
| `profile_field_id` | optional | string |
| `is_locked` | optional | bool |
| `alternative_icon_url` | optional | string |
| `hp_element` | optional | int32 |
| `can_relax` | optional | bool |
| `show_dealbreaker` | optional | bool |
| `lifestyle_badge_type` | optional | enum `LifestyleBadgeType` |
| `dealbreaker_text` | optional | string |
| `modal_title` | optional | string |
| `modal_subtitle` | optional | string |
| `is_free` | optional | bool |
| `max_parts` | optional | int32 |
| `toggle_text` | optional | string |
| `is_collapsed` | optional | bool |
| `new_badge` | optional | bool |
| `tab` | optional | enum `SearchSettingsTab` |

## ExtendedSearchOption

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `selected` | optional | bool |
| `display_text` | optional | string |
| `alt_display_text` | optional | string |
| `hp_element` | optional | int32 |
| `disable_dealbreaker` | optional | bool |

## ExtendedSearchSettings

| campo | label | tipo |
|---|---|---|
| `filters` | repeated | message `ExtendedSearchFilter` |
| `selected_filters_order` | repeated | string |
| `max_filters` | optional | int32 |
| `max_filters_explanation` | optional | string |
| `filters_enabled` | optional | bool |
| `filters_enabled_explanation` | optional | string |
| `is_locked` | optional | bool |
| `filters_locked_explanation` | optional | string |
| `max_filters_hint` | optional | string |
| `title` | optional | string |

## ExternalAdType

| campo | label | tipo |
|---|---|---|
| `type_id` | optional | string |
| `ad_unit_id` | optional | string |
| `is_any_size` | optional | bool |
| `width` | optional | int32 |
| `height` | optional | int32 |
| `refresh_ms` | optional | int32 |
| `cache_properties` | optional | message `CacheProperties` |
| `timer` | optional | int32 |
| `platform_type` | optional | enum `ExternalAdPlatformType` |
| `id_list` | repeated | string |
| `content_mapping_urls` | repeated | string |
| `context` | optional | enum `ClientSource` |
| `configuration` | repeated | message `ExternalAdUnitConfiguration` |
| `amazon_slot` | optional | message `AmazonSlot` |
| `nimbus_placement` | optional | message `NimbusPlacement` |
| `targeting_key_values` | repeated | message `TargetingKeyValue` |
| `consent_targeting_key_values` | repeated | message `TargetingKeyValue` |

## ExternalAdUnitConfiguration

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ExternalAdUnitType` |
| `timer_ms` | optional | int32 |

## ExternalEndpoint

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ExternalEndpointType` (default 0) |
| `url` | optional | string |
| `name` | optional | string |
| `expires_at` | optional | int64 |

## ExternalNetworkInfo

| campo | label | tipo |
|---|---|---|
| `system_ip` | optional | string |
| `alt_ip` | repeated | string |
| `time` | optional | message `ExternalNetworkInfoTime` |
| `fail_reason` | optional | enum `NetworkError` |
| `traceroute_hops` | repeated | message `ExternalNetworkInfoTracerouteHop` |
| `fail_details` | optional | string |

## ExternalNetworkInfoTime

| campo | label | tipo |
|---|---|---|
| `lookup_time_ms` | optional | int32 |
| `connect_time_ms` | optional | int32 |
| `pre_transfer_time_ms` | optional | int32 |
| `redirect_time_ms` | optional | int32 |
| `start_transfer_time_ms` | optional | int32 |
| `total_transfer_time_ms` | optional | int32 |

## ExternalNetworkInfoTracerouteHop

| campo | label | tipo |
|---|---|---|
| `hostname` | optional | string |
| `ip` | optional | string |
| `attempts` | repeated | message `ExternalNetworkInfoTracerouteHopAttempt` |

## ExternalNetworkInfoTracerouteHopAttempt

| campo | label | tipo |
|---|---|---|
| `rtt_us` | optional | int32 |

## ExternalProvider

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `display_name` | optional | string |
| `logo_url` | optional | string |
| `type` | optional | enum `ExternalProviderType` (default 0) |
| `auth_data` | optional | message `ExternalProviderAuthData` |
| `read_permissions` | repeated | string |
| `write_permissions` | repeated | string |
| `profile_photo` | optional | message `Photo` |
| `cache_available` | optional | bool |
| `promo_block` | optional | message `PromoBlock` |
| `display_type` | optional | enum `CallToActionType` |
| `description` | optional | string |
| `inactive_logo_url` | optional | string |
| `mandatory_read_permissions` | repeated | string |
| `mandatory_write_permissions` | repeated | string |
| `token_available` | optional | bool |
| `granted_permissions` | repeated | string |

## ExternalProviderAuthData

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ExternalProviderAuthType` (default 0) |
| `oauth_url` | optional | string |
| `app_id` | optional | string |
| `app_key` | optional | string |
| `app_secret` | optional | string |

## ExternalProviderImportProgress

| campo | label | tipo |
|---|---|---|
| `import_id` | optional | string |
| `complete` | optional | bool |
| `success` | optional | bool |
| `form` | optional | message `FormFailure` |
| `contact_import_progress_data` | optional | message `ContactImportProgress` |
| `photo_import_progress_data` | optional | message `PhotoImportProgress` |
| `person_profile_edit_form` | optional | message `ClientPersonProfileEditForm` |
| `cache_ts` | optional | int32 |
| `has_more` | optional | bool |
| `follow_import_progress` | optional | message `FollowImportProgress` |
| `experience_data` | repeated | message `Experience` |
| `promo` | optional | message `PromoBlock` |
| `check_again_in` | optional | int32 |

## ExternalProviderImportResult

| campo | label | tipo |
|---|---|---|
| `success` | optional | bool |
| `photo_import_result_data` | optional | message `PhotoImportResult` |
| `display_message` | optional | string |
| `interest_import_result` | optional | message `InterestImportResult` |

## ExternalProviderIntegration

| campo | label | tipo |
|---|---|---|
| `payment_provider_type` | optional | enum `PaymentProviderType` |
| `app_key` | optional | string |
| `user_id` | optional | string |
| `params` | repeated | message `GenericParam` |
| `external_url` | optional | string |
| `is_sandbox` | optional | bool |
| `locale` | optional | string |

## ExternalProviderSecurityCredentials

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | string |
| `context` | optional | enum `ExternalProviderContext` |
| `username` | optional | string |
| `password` | optional | string |
| `oauth_token` | optional | string |
| `natively_authenticated` | optional | bool |
| `redirect_uri` | optional | string |
| `secret` | optional | string |
| `oauth_code` | optional | string |
| `provider_type` | optional | enum `ExternalProviderType` |
| `acquired_permissions` | repeated | string |
| `refresh_token` | optional | string |
| `token_lifetime` | optional | int32 |
| `extra_token_info` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `stats_data` | optional | string |
| `screen_context` | optional | message `ScreenContext` |

## ExternalProviders

| campo | label | tipo |
|---|---|---|
| `providers` | repeated | message `ExternalProvider` |
| `context` | optional | enum `ExternalProviderContext` |
| `display_string` | optional | string |
| `heading_string` | optional | string |
| `title` | optional | string |
| `display_image` | optional | string |
| `last_signin_provider` | optional | enum `ExternalProviderType` |

## ExternalStatsProvider

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ExternalStatsProviderType` |
| `url` | optional | string |
| `maximumPoolSize` | optional | int32 |
| `maximumTimeout` | optional | int32 |
| `ab_test_variant` | optional | int32 |

## FacebookAuctionParams

| campo | label | tipo |
|---|---|---|
| `buyer_id` | optional | string |
| `ifa` | optional | string |

## FacebookLikeStats

| campo | label | tipo |
|---|---|---|
| `screen` | optional | enum `ClientSource` |
| `event_type` | optional | enum `CommonStatsEventType` |

## FacebookPayload

| campo | label | tipo |
|---|---|---|
| `adm` | optional | string |
| `placement_id` | optional | string |

## FeaturePrePurchaseInfo

| campo | label | tipo |
|---|---|---|
| `cost` | optional | string |
| `album` | optional | message `Album` |
| `header` | optional | string |
| `application_feature` | optional | message `ApplicationFeature` |
| `previous_photo_id` | optional | string |
| `terms_required` | optional | bool |

## FeatureProductList

| campo | label | tipo |
|---|---|---|
| `feature` | required | enum `FeatureType` |
| `products` | repeated | message `Product` |
| `provider_name` | repeated | message `ProviderName` |
| `service_title` | optional | string |
| `service_action` | optional | string |
| `provider_selection_title` | optional | string |
| `product_selection_title` | optional | string |
| `feature_description` | optional | string |
| `auto_top_up_text` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |
| `product_promos` | repeated | message `PromoBlock` |
| `saved_payment_available` | optional | bool |
| `saved_payment_text` | optional | string |
| `fallback_promo` | optional | message `PromoBlock` |
| `default_provider_id` | optional | int32 |
| `default_carousel_promo` | optional | enum `PromoBlockType` |
| `product_promos_title` | optional | string |
| `auto_top_up_explanation` | optional | string |
| `carousel_rotation_config` | optional | message `PromoRotationConfig` |
| `exclusive_provider_id` | optional | int32 |
| `ttl_sec` | optional | int32 |
| `available_products` | repeated | enum `PaymentProductType` |
| `view_mode` | optional | enum `ProductListViewMode` |
| `identifier` | optional | string |
| `unique_flow_id` | optional | string |
| `hide_service_action` | optional | bool |
| `ignore_stored_details` | optional | bool |
| `use_only_exclusive_provider` | optional | bool |
| `promoted_price_text` | optional | string |
| `confirmation_overlay_product_uid` | optional | string |
| `init_default_product_purchase` | optional | bool |
| `promoted_price_shorten_text` | optional | string |
| `default_carousel_promo_unique_id` | optional | string |
| `expiry_timestamp` | optional | int64 |
| `section_feature_list_short` | optional | message `PaywallSectionFeatureList` |
| `section_feature_list_full` | optional | message `PaywallSectionFeatureList` |
| `section_feature_list_upgrade` | optional | message `PaywallSectionFeatureList` |
| `section_feature_list_upgrade_expanded_benefits` | optional | message `PaywallSectionFeatureList` |
| `is_double_credits_available` | optional | bool |

## FeedbackItemReason

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `text` | optional | string |

## FeedbackLimit

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `FeedbackLimitType` |
| `valid_until_ts` | optional | int64 |

## FeedbackListItem

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `FeedbackListItemType` |
| `name` | optional | string |
| `hint` | optional | string |
| `allowed_attachment_types` | repeated | enum `FeedbackFileType` |
| `max_attachments` | optional | int32 |
| `reasons` | repeated | message `FeedbackItemReason` |
| `require_email` | optional | bool |
| `url` | optional | string |
| `existing_email` | optional | string |

## FieldError

| campo | label | tipo |
|---|---|---|
| `field_name` | required | string |
| `error` | required | string |
| `error_type` | optional | enum `FieldValidationErrorType` |

## FieldValue

| campo | label | tipo |
|---|---|---|
| `value` | optional | string |
| `display_value` | optional | string |
| `supplementary_value` | optional | string |
| `is_matched` | optional | bool |

## FilterDisplayValue

| campo | label | tipo |
|---|---|---|
| `filter` | optional | enum `UserListFilter` |
| `int_value` | optional | int32 |

## FinishContactImport

| campo | label | tipo |
|---|---|---|
| `contacts` | repeated | message `PhonebookContact` |
| `sms_already_sent` | optional | bool |
| `facebook_request_id` | optional | string |
| `import_others` | optional | bool |

## FinishPhotoImport

| campo | label | tipo |
|---|---|---|
| `photos` | repeated | message `Photo` |
| `photo_to_replace` | optional | string |
| `game_mode` | optional | enum `GameMode` |

## FirstMessageInfo

| campo | label | tipo |
|---|---|---|
| `nudge` | optional | message `PromoBlock` |
| `chat_openers` | optional | message `PromoBlock` |

## FloatPoint

| campo | label | tipo |
|---|---|---|
| `x` | optional | float |
| `y` | optional | float |

## FloatRectangle

| campo | label | tipo |
|---|---|---|
| `top_left` | optional | message `FloatPoint` |
| `bottom_right` | optional | message `FloatPoint` |

## FolderConfig

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `FolderTypes` |
| `sync_supported` | optional | bool |
| `show_placeholders` | optional | bool |
| `offline_history_enabled` | optional | bool |
| `history_sync_config` | optional | message `FolderHistorySyncConfig` |

## FolderFilterStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `filter_id` | optional | int32 |
| `auto_open` | optional | bool |

## FolderHistorySyncConfig

| campo | label | tipo |
|---|---|---|
| `sync_depth` | optional | int32 |
| `history_version` | optional | int32 |
| `max_batch_size` | optional | int32 |

## FolderRequest

| campo | label | tipo |
|---|---|---|
| `folder_id` | repeated | enum `FolderTypes` |
| `person_notice_type` | repeated | enum `PersonNoticeType` |

## FolderSortOption

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `type` | optional | enum `FolderSortOptionType` |
| `folder` | optional | enum `FolderTypes` |
| `is_default` | optional | bool |

## FolderSyncTrigger

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `FolderSyncTriggerType` |
| `id` | optional | string |

## FollowImportData

| campo | label | tipo |
|---|---|---|
| `follow_user_id` | optional | string |

## FollowImportProgress

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |

## FormFailure

| campo | label | tipo |
|---|---|---|
| `errors` | repeated | message `FieldError` |
| `failure` | optional | message `ServerErrorMessage` |
| `captcha_url` | optional | string |
| `str_form_data` | repeated | message `FormField` |
| `experience_type` | optional | enum `ExperienceType` |

## FormField

| campo | label | tipo |
|---|---|---|
| `key` | optional | string |
| `value` | optional | string |

## ForwardedChatMessage

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `client_id` | optional | string |

## ForwardingInfo

| campo | label | tipo |
|---|---|---|
| `forwarded_from` | optional | message `User` |

## ForwardingSettings

| campo | label | tipo |
|---|---|---|
| `allow_forwarding` | optional | bool |
| `max_number_of_messages` | optional | int32 |
| `max_number_of_targets` | optional | int32 |

## ForwardingTarget

| campo | label | tipo |
|---|---|---|
| `target_id` | optional | string |

## GPSTrackingSettings

| campo | label | tipo |
|---|---|---|
| `duration` | optional | int32 |
| `on_charger_duration_multiplier` | optional | float |
| `pause_interval` | optional | int32 |
| `minimal_battery_level` | optional | float |
| `initial_accuracy` | optional | enum `LocationTrackingAccuracyType` |
| `desired_accuracy` | optional | enum `LocationTrackingAccuracyType` |

## GPSTurnOffFallbackSettings

| campo | label | tipo |
|---|---|---|
| `monitors_region_of_gps_turn_off` | optional | bool |
| `monitors_significant_location_changes` | optional | bool |
| `monitors_visit_events` | optional | bool |

## GameModeThreshold

| campo | label | tipo |
|---|---|---|
| `mode` | optional | enum `GameMode` |
| `max_position` | optional | int32 |

## GelatoCustomAttribute

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GelatoCustomAttributeType` |
| `key` | optional | string |
| `value_int` | optional | int64 |
| `value_bool` | optional | bool |
| `value_float` | optional | float |
| `value_string` | optional | string |

## GelatoErrorInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GelatoErrorType` |
| `thread` | optional | string |
| `message` | optional | string |
| `crash_log` | optional | string |
| `app_log` | optional | string |

## GelatoExperimentsInfo

| campo | label | tipo |
|---|---|---|
| `state` | optional | enum `GelatoExperimentsInfoState` |
| `a_b_tests` | repeated | message `ABTest` |
| `dev_features` | repeated | message `DevFeature` |

## GelatoReport

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `event_ts` | optional | int64 |
| `app_start_ts` | optional | int64 |
| `is_app_in_background` | optional | bool |
| `user_id` | optional | string |
| `build_info` | optional | message `BuildInfo` |
| `device_info` | optional | message `DeviceInfo` |
| `error_info` | optional | message `GelatoErrorInfo` |
| `extra` | repeated | message `GelatoCustomAttribute` |
| `experiments_info` | optional | message `GelatoExperimentsInfo` |

## GenderMatchCategory

| campo | label | tipo |
|---|---|---|
| `user` | optional | enum `SexType` |
| `match` | optional | enum `SexType` |

## GenericParam

| campo | label | tipo |
|---|---|---|
| `key` | optional | string |
| `value` | optional | string |

## GeoLocation

| campo | label | tipo |
|---|---|---|
| `source` | optional | string |
| `longitude` | optional | float |
| `latitude` | optional | float |
| `longitude_precise` | optional | double |
| `latitude_precise` | optional | double |
| `is_agps` | optional | bool |
| `uuid` | optional | string |
| `accuracy` | optional | int32 |
| `description` | optional | string |
| `timestamp` | optional | int64 |
| `display_image` | optional | string |
| `activity` | optional | enum `PhysicalActivity` |
| `altitude` | optional | float |
| `altitude_accuracy` | optional | int32 |
| `floor` | optional | int32 |
| `speed` | optional | float |
| `is_wifi_enabled` | optional | bool |
| `is_mocked` | optional | bool |
| `location_tracking_reason` | optional | enum `LocationTrackingReasonType` |
| `location_tracker_state` | optional | message `LocationTrackerState` |
| `battery_state` | optional | message `BatteryState` |
| `location_source` | optional | enum `LocationSource` |

## GestureRecognitionConfig

| campo | label | tipo |
|---|---|---|
| `version` | optional | string |
| `low_pass_filter_alpha` | optional | float |
| `parameters` | repeated | message `GestureRecognitionParameters` |
| `speed_thresholds` | repeated | message `GestureRecognitionSpeedThreshold` |

## GestureRecognitionParameterStats

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GestureRecognitionType` |
| `output_value` | optional | float |
| `threshold` | optional | float |

## GestureRecognitionParameters

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GestureRecognitionType` |
| `threshold` | optional | float |

## GestureRecognitionSpeedStats

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GestureRecognitionSpeedMetric` |
| `time_ms` | optional | int32 |

## GestureRecognitionSpeedThreshold

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GestureRecognitionSpeedMetric` |
| `time_ms` | optional | int32 |

## GestureRecognitionStats

| campo | label | tipo |
|---|---|---|
| `parameter_version` | optional | string |
| `model_version` | optional | string |
| `output_stats` | repeated | message `GestureRecognitionParameterStats` |
| `calculations_per_sec` | optional | float |
| `speed_stats` | repeated | message `GestureRecognitionSpeedStats` |
| `no_checks_passed` | optional | bool |
| `type` | optional | enum `GestureRecognitionStatsType` |

## GifMessageInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `GifProviderType` |
| `aspect_ratio` | optional | float |
| `id` | optional | string |
| `search_string` | optional | string |
| `title` | optional | string |
| `content_rating` | optional | string |

## GiftProduct

| campo | label | tipo |
|---|---|---|
| `product_id` | optional | int32 |
| `thumb_url` | optional | string |
| `large_url` | optional | string |
| `cost` | optional | int32 |
| `section_ids` | repeated | int32 |
| `animations` | repeated | message `Animation` |
| `buttons` | repeated | message `CallToAction` |
| `display_message_ms` | optional | int32 |
| `a11y_text` | optional | string |

## GiftProductList

| campo | label | tipo |
|---|---|---|
| `gift_products` | repeated | message `GiftProduct` |
| `sections` | repeated | message `GiftSection` |
| `text_suggestions_male` | repeated | string |
| `text_suggestions_female` | repeated | string |
| `product_type` | optional | enum `PaymentProductType` |
| `contains_free_gifts` | optional | bool |

## GiftPurchaseParams

| campo | label | tipo |
|---|---|---|
| `gift_product_id` | optional | int32 |
| `text` | optional | string |
| `is_private` | optional | bool |

## GiftSection

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `credits_cost` | optional | int32 |
| `formatted_cost` | optional | string |
| `terms_required` | optional | bool |
| `gift_products` | repeated | message `GiftProduct` |
| `offer_auto_topup` | optional | bool |
| `type` | optional | enum `GiftSectionType` |
| `promo_campaign_id` | optional | string |
| `actions` | repeated | message `CallToAction` |

## GlobalChatSettings

| campo | label | tipo |
|---|---|---|
| `max_characters_in_message` | optional | int32 |
| `delay_before_warn_bad_blocker_ms` | optional | int32 |
| `min_initial_msg_length` | optional | int32 |
| `delay_before_show_good_opener_ms` | optional | int32 |
| `audio_recording_settings` | optional | message `AudioRecordingSettings` |
| `good_opener_settings` | optional | message `GoodOpenerSettings` |

## GlobalLivestreamSettings

| campo | label | tipo |
|---|---|---|
| `max_allowed_message_age` | optional | int32 |
| `connection_timeout_sec` | optional | int32 |
| `max_message_size` | optional | int32 |
| `suppress_events` | repeated | enum `LivestreamEventType` |
| `jinba_flush_timeout_sec` | optional | int32 |
| `send_agora_stat_timers` | optional | bool |
| `agora_flush_timeout_sec` | optional | int32 |

## GoalProgress

| campo | label | tipo |
|---|---|---|
| `goal` | required | int32 |
| `progress` | required | int32 |
| `goal_description` | optional | string |
| `progress_description` | optional | string |
| `start_ts` | optional | int64 |
| `steps` | repeated | message `ProgressStep` |
| `is_delayed` | optional | bool |

## GoodOpenerListSize

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ChatOpenerType` |
| `size` | optional | int32 |

## GoodOpenerSettings

| campo | label | tipo |
|---|---|---|
| `list_sizes` | repeated | message `GoodOpenerListSize` |

## GoogleBillingCountry

| campo | label | tipo |
|---|---|---|
| `response_code` | optional | int32 |
| `debug_message` | optional | string |
| `country_code` | optional | string |

## GoogleOffer

| campo | label | tipo |
|---|---|---|
| `non_eligible_confirmation_text` | optional | string |
| `non_eligible_confirmation_cta` | optional | string |

## GooglePaySdkStats

| campo | label | tipo |
|---|---|---|
| `code` | optional | enum `GooglePaySdkStatusCode` |
| `message` | optional | string |

## GoogleUcbEeaApiStats

| campo | label | tipo |
|---|---|---|
| `code` | optional | enum `GoogleUcbEeaApiStatusCode` |
| `message` | optional | string |

## Gradient

| campo | label | tipo |
|---|---|---|
| `colors` | repeated | message `Color` |

## Group

| campo | label | tipo |
|---|---|---|
| `group_id` | required | int32 |
| `name` | required | string |
| `icon_url` | optional | string |
| `icon` | optional | enum `InterestIconType` |
| `category` | optional | enum `InterestCategoryType` |
| `parent_group_id` | optional | int32 |
| `subtitle` | optional | string |
| `hp_element_id` | optional | int32 |
| `item_preview_count` | optional | int32 |
| `interests` | repeated | message `Interest` |

## HeaderConfig

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `header_text` | optional | string |
| `subheader_text` | optional | string |

## HelpCenterQuestion

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `description` | optional | string |

## HelpCenterSection

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `questions` | repeated | message `HelpCenterQuestion` |

## HelpCenterSectionList

| campo | label | tipo |
|---|---|---|
| `sections` | repeated | message `HelpCenterSection` |

## Hive

| campo | label | tipo |
|---|---|---|
| `info` | optional | message `HiveBasicInfo` |
| `appointment` | optional | message `HiveAppointment` |

## HiveActivity

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `status` | optional | enum `HiveActivityStatus` |

## HiveAppointment

| campo | label | tipo |
|---|---|---|
| `external_location_id` | optional | string |
| `location` | optional | message `GeoLocation` |
| `time_iso_8601` | optional | string |
| `appointment_has_location` | optional | bool |
| `appointment_has_date` | optional | bool |

## HiveBasicInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `description` | optional | string |
| `picture` | optional | message `ApplicationFeaturePicture` |
| `member_count` | optional | int32 |
| `subscription_status` | optional | enum `HiveSubscriptionStatus` |
| `subscription_date` | optional | int64 |
| `unread_count` | optional | int32 |
| `hive_membership_type` | optional | enum `HiveMembershipType` |
| `visibility` | optional | enum `HiveVisibility` |
| `interests_ids` | repeated | int32 |
| `main_conversation_id` | optional | string |
| `tags` | repeated | message `HiveTag` |
| `hive_join_request_id` | optional | string |
| `location_formatted` | optional | string |
| `activity_status` | optional | enum `HiveActivityStatus` |
| `type` | optional | enum `HiveType` |
| `display_participants` | repeated | message `User` |
| `subcategory` | optional | int32 |
| `group_size_minimum` | optional | int32 |
| `group_size_maximum` | optional | int32 |

## HiveChatBasicInfo

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |

## HiveContent

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `HiveContentType` |
| `element` | optional | message `HiveContentOneOf` |

## HiveContentOneOf

| campo | label | tipo |
|---|---|---|
| `post` | optional | message `HivePost` |
| `event` | optional | message `HiveEvent` |

## HiveContents

| campo | label | tipo |
|---|---|---|
| `default_chat` | optional | message `HiveChatBasicInfo` |
| `location_formatted` | optional | string |
| `content_types` | repeated | enum `HiveContentType` |

## HiveEvent

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `info` | optional | message `HiveEventInfo` |
| `hosts` | repeated | message `User` |
| `attendees_preview` | repeated | message `User` |
| `attendees` | repeated | message `User` |
| `allowed_actions` | repeated | message `CallToAction` |

## HiveEventInfo

| campo | label | tipo |
|---|---|---|
| `created_at_ms` | optional | int64 |
| `creator` | optional | message `User` |
| `title` | optional | string |
| `location` | optional | message `Location` |
| `time` | optional | int64 |
| `details` | optional | string |
| `number_of_hosts` | optional | int32 |
| `number_of_attendees` | optional | int32 |
| `attending_event_status` | optional | enum `HiveEventAttendeeStatus` |
| `role_status` | optional | enum `HiveEventRoleStatus` |

## HiveImage

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `background_color` | optional | int32 |

## HiveMember

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `membership_type` | optional | enum `HiveMembershipType` |

## HiveMembers

| campo | label | tipo |
|---|---|---|
| `members` | repeated | message `HiveMember` |
| `pending_members` | repeated | message `HivePendingMember` |
| `invited_members` | repeated | message `User` |
| `max_remaining_members` | optional | int32 |
| `max_members` | optional | int32 |

## HivePendingMember

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `hive_join_request_id` | optional | string |

## HivePost

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `created_at_ms` | optional | int64 |
| `creator` | optional | message `User` |
| `number_of_comments` | optional | int64 |
| `subject` | optional | string |
| `text` | optional | string |
| `allowed_actions` | repeated | message `CallToAction` |
| `highlighted_comment` | optional | message `HivePostComment` |

## HivePostComment

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `created_at_ms` | optional | int64 |
| `creator` | optional | message `User` |
| `status` | optional | enum `HiveContentStatus` |
| `text` | optional | string |
| `comments` | repeated | message `HivePostComment` |
| `allowed_actions` | repeated | message `CallToAction` |

## HiveSearchPlaceResult

| campo | label | tipo |
|---|---|---|
| `external_id` | optional | string |
| `primary_text` | optional | string |
| `secondary_text` | optional | string |
| `location` | optional | message `GeoLocation` |

## HiveSection

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `HiveSectionType` |
| `hives` | repeated | message `Hive` |

## HiveTag

| campo | label | tipo |
|---|---|---|
| `emoji` | optional | string |
| `text` | optional | string |

## HivesFilter

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `HiveType` |
| `query_type` | optional | enum `HiveQueryType` |
| `hive_ids` | repeated | string |

## HivesList

| campo | label | tipo |
|---|---|---|
| `list_type` | optional | enum `HiveListType` |
| `hives` | repeated | message `HiveBasicInfo` |
| `last_block` | optional | bool |

## HttpUrlStats

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `type` | optional | enum `HttpUrlStatsType` |
| `http_response_code` | optional | int32 |
| `error_data` | optional | string |
| `expected_content_type` | optional | enum `HttpUrlStatsType` |
| `content_type` | optional | enum `HttpUrlStatsContentType` |

## IOSSpecificSettings

| campo | label | tipo |
|---|---|---|
| `foreground_location_updates_settings` | repeated | message `LocationUpdatesSettings` |
| `background_location_updates_settings` | repeated | message `LocationUpdatesSettings` |

## IceBreakerQuestion

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |

## ImageLoadOptimisationConfig

| campo | label | tipo |
|---|---|---|
| `response_speed_thresholds` | optional | message `ImageOptimisationLevelValues` |
| `image_load_time_thresholds_ms` | optional | message `ImageOptimisationLevelValues` |
| `image_load_latency_time_thresholds_ms` | optional | message `ImageOptimisationLevelValues` |
| `num_images_to_turn_on` | optional | int32 |
| `num_images_to_turn_off` | optional | int32 |
| `response_speed_to_turn_optimisation_on_or_off` | optional | int32 |
| `optimisations` | repeated | enum `ImageOptimisationType` |
| `preserve_optimisation_settings_time_interval_ms` | optional | int64 |
| `report_image_load_events` | optional | bool |
| `bucket_ranges_version` | optional | string |

## ImageOptimisationLevelValues

| campo | label | tipo |
|---|---|---|
| `slow` | optional | int64 |
| `medium` | optional | int64 |

## ImageStats

| campo | label | tipo |
|---|---|---|
| `image_url` | optional | string |
| `type` | required | enum `ImageStatsType` |
| `http_response_code` | optional | int32 |
| `error_data` | optional | string |
| `connection_error` | optional | enum `NetworkError` |

## ImportedPhotoParameters

| campo | label | tipo |
|---|---|---|
| `album_uid` | optional | string |

## InAppNotificationInfo

| campo | label | tipo |
|---|---|---|
| `notification_id` | optional | string |
| `text` | optional | string |
| `tag` | optional | string |
| `discard_timeout` | optional | int32 |
| `display_timeout` | optional | int32 |
| `photo_urls` | repeated | string |
| `badge_type` | optional | enum `NotificationBadgeType` |
| `badge_text` | optional | string |
| `redirect_page` | optional | message `RedirectPage` |
| `web_url` | optional | string |
| `frequency` | optional | int32 |
| `display_strategy` | optional | enum `NotificationDisplayStrategy` |
| `screen_access` | optional | enum `NotificationScreenAccess` |
| `disable_masking` | optional | bool |
| `visual_class` | optional | enum `InAppNotificationClass` (default 0) |
| `relevant_folder` | optional | enum `FolderTypes` |
| `hint` | optional | string |

## InAppNotificationStats

| campo | label | tipo |
|---|---|---|
| `notification_id` | optional | string |
| `event_type` | optional | enum `CommonStatsEventType` |
| `screen` | optional | enum `ClientSource` |

## InitialChatScreen

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ChatBlockId` |
| `blocking_feature` | optional | message `ApplicationFeature` |
| `title` | optional | string |
| `subtitle` | optional | string |
| `message` | optional | string |
| `user` | optional | message `User` |
| `hint` | optional | string |
| `other_text` | optional | string |
| `promo` | optional | message `PromoBlock` |
| `gifts` | optional | message `GiftProductList` |
| `variant_id` | optional | string |
| `promos` | repeated | message `PromoBlock` |

## InitialChatScreenStats

| campo | label | tipo |
|---|---|---|
| `screen_type` | optional | enum `ChatBlockId` |
| `screen_context` | optional | enum `InitialChatScreenContext` |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `event_type` | optional | enum `CommonStatsEventType` |
| `chat_instance_id` | optional | string |

## InputSettings

| campo | label | tipo |
|---|---|---|
| `input_features` | repeated | message `ApplicationFeature` |
| `sections` | repeated | message `InputSettingsSection` |
| `input_items` | repeated | message `InputSettingsItem` |

## InputSettingsItem

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `InputSettingsItemType` |
| `name` | optional | string |
| `icon` | optional | string |
| `is_default` | optional | bool |
| `state` | optional | enum `InputSettingsState` |
| `state_explanation` | optional | string |
| `id` | optional | int32 |
| `redirect_page` | optional | message `RedirectPage` |

## InputSettingsSection

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `InputSectionType` |
| `items` | repeated | message `InputSettingsItem` |
| `state` | optional | enum `InputSettingsState` |
| `id` | optional | int32 |
| `content_ids` | repeated | int32 |
| `selected_id` | optional | int32 |
| `position` | optional | enum `InputSectionPosition` |

## InstalledAppStat

| campo | label | tipo |
|---|---|---|
| `package_name` | optional | string |

## InstalledAppsStats

| campo | label | tipo |
|---|---|---|
| `installed_apps` | repeated | message `InstalledAppStat` |

## InstantPaywallStats

| campo | label | tipo |
|---|---|---|
| `cached_paywall_id` | optional | string |
| `fresh_paywall_id` | optional | string |
| `cached_paywall_price_tokens` | repeated | string |
| `fresh_paywall_price_tokens` | repeated | string |
| `refresh_origin` | optional | enum `InstantPaywallRefreshOrigin` |
| `waiting_time_msec` | optional | int32 |

## Integer

| campo | label | tipo |
|---|---|---|
| `value` | required | int32 |

## Interest

| campo | label | tipo |
|---|---|---|
| `interest_id` | optional | int32 |
| `name` | required | string |
| `group_id` | optional | int32 |
| `is_matched` | optional | bool |
| `is_hidden` | optional | bool |
| `is_rejected` | optional | bool |
| `icon` | optional | enum `InterestIconType` |
| `category` | optional | enum `InterestCategoryType` |
| `is_yours` | optional | bool |
| `emoji` | optional | string |
| `hp_element_id` | optional | int32 |
| `is_selected` | optional | bool |
| `is_sponsored` | optional | bool |
| `icon_picture` | optional | message `ApplicationFeaturePicture` |

## InterestImportResult

| campo | label | tipo |
|---|---|---|
| `interests` | repeated | message `Interest` |

## InterestSection

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `interests` | repeated | int32 |

## InterestsGroups

| campo | label | tipo |
|---|---|---|
| `groups` | repeated | message `Group` |
| `sponsored_group` | optional | message `Group` |

## InterestsUpdate

| campo | label | tipo |
|---|---|---|
| `add` | repeated | int32 |
| `remove` | repeated | int32 |
| `source` | optional | enum `InterestAddSource` |
| `game_mode` | optional | enum `GameMode` |
| `screen_context` | optional | message `ScreenContext` |

## InviteData

| campo | label | tipo |
|---|---|---|
| `invite_text` | required | string |
| `action_text` | required | string |
| `invite_type` | optional | enum `InviteType` |
| `image_urls` | repeated | string |

## InviteProvider

| campo | label | tipo |
|---|---|---|
| `external_provider` | optional | message `ExternalProvider` |
| `display_text` | optional | string |
| `invite_text` | optional | string |
| `invite_mode` | optional | enum `InviteMode` |
| `invite_channel` | optional | enum `InviteChannel` |
| `app_link` | optional | string |
| `image_url` | optional | string |

## InviteStats

| campo | label | tipo |
|---|---|---|
| `client_source` | optional | enum `ClientSource` |
| `action_type` | optional | enum `InviteStatsActionType` |
| `provider_type` | optional | enum `ExternalProviderType` |
| `invite_flow` | optional | enum `InviteFlow` |
| `invite_channel` | optional | enum `InviteChannel` |

## KnownForBadge

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `image_url` | optional | string |
| `hp_element` | optional | int32 |
| `modal_title` | optional | string |
| `modal_description` | optional | string |

## Landing

| campo | label | tipo |
|---|---|---|
| `source` | optional | enum `ClientSource` |
| `params` | repeated | enum `LandingParams` |
| `relevant_folders` | repeated | enum `FolderTypes` |
| `promo_block_types` | repeated | enum `PromoBlockType` |
| `user_fields` | repeated | enum `UserField` |
| `profile_option_types` | repeated | enum `ProfileOptionType` |
| `search_settings_types` | repeated | enum `SearchSettingsType` |
| `payment_product_types` | repeated | enum `PaymentProductType` |
| `profile_quality_walkthrough_steps` | repeated | enum `ProfileQualityWalkthroughStep` |
| `user_folders` | repeated | enum `UserListFilter` |
| `user_types` | repeated | enum `UserType` |
| `user_section_types` | repeated | enum `UserSectionType` |
| `profile_tab_types` | repeated | enum `OwnProfileTabType` |

## Language

| campo | label | tipo |
|---|---|---|
| `uid` | required | int32 |
| `name` | required | string |
| `level` | optional | enum `LanguageLevel` (default 0) |
| `code` | optional | string |

## Lexeme

| campo | label | tipo |
|---|---|---|
| `key` | optional | string |
| `mode` | optional | enum `LexemeMode` |
| `value` | optional | message `LexemeValue` |
| `test_id` | optional | string |
| `variations` | repeated | message `LexemeVariation` |
| `lexeme_id` | optional | int32 |

## LexemeValue

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `plural_forms` | repeated | message `PluralForm` |
| `text_male` | optional | string |
| `text_female` | optional | string |

## LexemeVariation

| campo | label | tipo |
|---|---|---|
| `variation_id` | optional | string |
| `value` | optional | message `LexemeValue` |

## ListCollection

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `icon` | optional | message `ApplicationFeaturePicture` |
| `locations` | repeated | enum `ListCollectionLocation` |
| `filters` | repeated | enum `UserListFilter` |
| `hp_screen_option` | optional | int32 |
| `hp_element` | optional | int32 |
| `hp_index` | optional | int32 |
| `hp_activation_place_option` | optional | int32 |
| `show_total` | optional | bool |
| `total_count_text` | optional | string |

## ListCollectionsConfig

| campo | label | tipo |
|---|---|---|
| `variants` | repeated | enum `ListCollectionVariant` |

## ListSection

| campo | label | tipo |
|---|---|---|
| `section_id` | required | string |
| `name` | optional | string |
| `total_count` | optional | int32 |
| `user` | repeated | message `SectionUser` |
| `last_block` | optional | bool |
| `add_feature` | optional | message `ApplicationFeature` |
| `section_feature` | optional | message `ApplicationFeature` |
| `user_feature` | optional | message `ApplicationFeature` |
| `allowed_actions` | repeated | enum `SectionActionType` |
| `section_type` | optional | enum `ListSectionType` |
| `users` | repeated | message `User` |
| `promo_banners` | repeated | message `PromoBlock` |
| `total_unread_messages` | optional | int32 |
| `user_substitutes` | repeated | message `UserSubstitute` |
| `sync_token` | optional | string |
| `page_token` | optional | string |
| `sort_options` | repeated | message `FolderSortOption` |
| `connection_types` | repeated | enum `FolderTypes` |
| `total_count_text` | optional | string |
| `hide_filters` | optional | bool |

## ListSectionContext

| campo | label | tipo |
|---|---|---|
| `section_type` | optional | enum `ListSectionType` |
| `sort_option_type` | optional | enum `FolderSortOptionType` |
| `origin_folder` | optional | enum `FolderTypes` |

## ListSectionRequest

| campo | label | tipo |
|---|---|---|
| `section_id` | optional | string |
| `section_type` | optional | enum `ListSectionType` |
| `preferred_count` | optional | int32 |
| `offset` | optional | int32 |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `sync_token` | optional | string |
| `page_token` | optional | string |
| `direction` | optional | enum `TraversalDirection` |

## ListSortingConfig

| campo | label | tipo |
|---|---|---|
| `sort_options` | repeated | message `FolderSortOption` |
| `current_option_id` | optional | int32 |

## LiveLocation

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `expires_at` | optional | int64 |
| `duration_id` | optional | string |
| `duration_sec` | optional | int32 |
| `geo_location_updated_at` | optional | int64 |
| `geo_location` | optional | message `GeoLocation` |
| `action_type` | optional | enum `LiveLocationActionType` |

## LiveLocationMessage

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `LiveLocationActionType` |
| `last_known_location` | optional | message `GeoLocation` |

## LiveLocationReportingSettings

| campo | label | tipo |
|---|---|---|
| `min_interval_sec` | optional | int32 |
| `min_distance_meters` | optional | int32 |

## LiveLocationSettings

| campo | label | tipo |
|---|---|---|
| `allow_sharing` | optional | bool |
| `durations` | repeated | message `Duration` |

## LiveRampConfiguration

| campo | label | tipo |
|---|---|---|
| `email_sha256` | optional | string |
| `phone_sha1` | optional | string |

## LiveVideo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `title` | optional | string |
| `description` | optional | string |
| `categories` | repeated | string |
| `video_url` | optional | string |
| `image_url` | optional | string |
| `release_date_ts` | optional | int64 |
| `live_date_ts` | optional | int64 |
| `live_expire_ts` | optional | int64 |
| `expire_ts` | optional | int64 |
| `languages` | repeated | message `Language` |
| `duration_sec` | optional | int32 |
| `video_url_expiration_ts` | optional | int64 |

## LiveVideoCacheSettings

| campo | label | tipo |
|---|---|---|
| `buffer_size_kb` | optional | int32 |
| `segments_to_precache_num` | optional | int32 |

## LiveVideoErrorStats

| campo | label | tipo |
|---|---|---|
| `error_data_json` | optional | string |
| `errors_json` | repeated | string |

## LiveVideoPlaybackSettings

| campo | label | tipo |
|---|---|---|
| `is_default_mute` | optional | bool |
| `forward_time_sec` | optional | int32 |
| `backward_time_sec` | optional | int32 |
| `can_change_resolution` | optional | bool |
| `autoplay` | optional | bool |

## LiveVideoPlaybackStats

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `LiveVideoPlaybackStatsType` |
| `value` | optional | string |
| `event_time_ts` | optional | int64 |
| `player_session_id` | optional | string |

## LiveVideoSettings

| campo | label | tipo |
|---|---|---|
| `cache` | optional | message `LiveVideoCacheSettings` |
| `playback` | optional | message `LiveVideoPlaybackSettings` |
| `stats_interval_sec` | optional | int32 |
| `max_stats_delay_ms` | optional | int32 |

## LiveVideoStats

| campo | label | tipo |
|---|---|---|
| `video_id` | optional | string |
| `video_url` | optional | string |
| `video_size` | optional | message `VideoSize` |
| `video_fps` | optional | int32 |
| `stream_errors_count` | optional | int32 |
| `network_errors_count` | optional | int32 |
| `network_stats` | optional | message `StreamNetworkStats` |
| `playback_events` | repeated | message `LiveVideoPlaybackStats` |
| `interval_length_ms` | optional | int32 |
| `dropped_video_frames_count` | optional | int32 |
| `stalls_count` | optional | int32 |

## Livestream

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `type` | optional | enum `LivestreamFormatType` |

## LivestreamAgoraSdkParams

| campo | label | tipo |
|---|---|---|
| `channel_name` | optional | string |
| `channel_key` | optional | string |
| `signaling_key` | optional | string |
| `sdk_user_id` | optional | string |
| `chat_public_key` | optional | string |
| `stream_owner_id` | optional | string |

## LivestreamAntmediaSdkParams

| campo | label | tipo |
|---|---|---|
| `stream_id` | optional | string |
| `streamer_endpoint` | optional | message `WebSocketEndpoint` |
| `viewer_endpoints` | repeated | message `WebSocketEndpoint` |
| `connect_cycle_cooldown_ms` | optional | int32 |
| `restart_jitter_ms` | optional | int32 |
| `stun_server_endpoint` | optional | message `WebrtcServerConfig` |
| `use_improved_decoder` | optional | bool |
| `use_improved_encoder` | optional | bool |

## LivestreamCentrifugeSdkParams

| campo | label | tipo |
|---|---|---|
| `endpoints` | repeated | message `WebSocketEndpoint` |
| `connect_cycle_cooldown_ms` | optional | int32 |
| `sdk_user_id` | optional | string |

## LivestreamChatHistory

| campo | label | tipo |
|---|---|---|
| `messages` | repeated | message `LivestreamMessage` |

## LivestreamChatMessage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `LivestreamChatMessageType` |
| `text` | optional | string |
| `message_id` | optional | string |
| `client_reference` | optional | string |
| `sender` | optional | message `User` |
| `gift` | optional | message `GiftProduct` |
| `leaderboard_position` | optional | message `LivestreamLeaderboardEntry` |
| `found_obscene_words` | repeated | string |
| `reaction` | optional | message `LivestreamReaction` |

## LivestreamDeliveryTimeStats

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `stream_id` | optional | string |
| `uid` | optional | string |
| `delivery_time_ms` | optional | int32 |

## LivestreamError

| campo | label | tipo |
|---|---|---|
| `error_type` | optional | enum `LivestreamErrorType` |
| `sdk_error_code` | optional | string |
| `error_message` | optional | string |
| `endpoint` | optional | message `WebSocketEndpoint` |

## LivestreamEvent

| campo | label | tipo |
|---|---|---|
| `event_type` | optional | enum `LivestreamEventType` |
| `sdk_in_use` | optional | enum `SdkType` |
| `user_id` | optional | string |
| `enabled_streams` | optional | message `WebrtcEnabledStreams` |
| `stream_stats` | optional | message `LivestreamStats` |
| `error` | optional | message `LivestreamError` |
| `counter` | optional | int32 |
| `message_id` | optional | string |
| `stream_params` | optional | message `LivestreamParameters` |
| `stream_id` | optional | string |
| `connection_time_ms` | optional | int32 |

## LivestreamFinalScreen

| campo | label | tipo |
|---|---|---|
| `earned_credits` | optional | int32 |
| `earned_money` | optional | string |
| `received_activities` | repeated | message `ReceivedActivity` |
| `header` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `message` | optional | string |
| `goal_progress` | optional | message `GoalProgress` |
| `earned_tokens` | optional | int32 |
| `popularity_level` | optional | enum `PopularityLevel` |
| `tips` | optional | message `LivestreamTips` |

## LivestreamFinalScreenParams

| campo | label | tipo |
|---|---|---|
| `show_rate` | optional | bool |
| `show_feed` | optional | bool |
| `max_delay_ms` | optional | int32 |
| `watch_sec_to_rate` | optional | int32 |
| `is_stream_recorded` | optional | bool |
| `max_switch_delay_ms` | optional | int32 |

## LivestreamGoal

| campo | label | tipo |
|---|---|---|
| `goal_info_id` | optional | string |
| `required_credits` | optional | int32 |
| `show_achieved_goal_for_sec` | optional | int32 |
| `show_reminder_in_sec` | optional | int32 |
| `show_reminder_every_sec` | optional | int32 |

## LivestreamGoalInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `name_you` | optional | string |
| `name_him` | optional | string |
| `name_her` | optional | string |

## LivestreamGoalSlider

| campo | label | tipo |
|---|---|---|
| `min_addition` | optional | int32 |
| `max_addition` | optional | int32 |
| `default_value` | optional | int32 |
| `default_addition` | optional | int32 |

## LivestreamInfo

| campo | label | tipo |
|---|---|---|
| `viewers_count` | optional | int32 |

## LivestreamLeaderboard

| campo | label | tipo |
|---|---|---|
| `entries` | repeated | message `LivestreamLeaderboardEntry` |

## LivestreamLeaderboardEntry

| campo | label | tipo |
|---|---|---|
| `position` | optional | int32 |
| `credits_spent` | optional | int32 |
| `user` | optional | message `User` |

## LivestreamManagementInfo

| campo | label | tipo |
|---|---|---|
| `cash_out_min_limit` | optional | int32 |
| `overall_money` | optional | message `Balance` |
| `available_money` | optional | message `Balance` |
| `pending_money` | optional | message `Balance` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `activity_stats` | repeated | message `ReceivedActivity` |
| `product_lists` | repeated | message `LivestreamTokenProductList` |

## LivestreamMessage

| campo | label | tipo |
|---|---|---|
| `chat_message` | optional | message `LivestreamChatMessage` |
| `system_message` | optional | message `LivestreamSystemMessage` |
| `timestamp` | optional | int64 |
| `stream_id` | optional | string |
| `ignored_by` | repeated | enum `LivestreamRole` |
| `stats_tag` | optional | string |

## LivestreamParameters

| campo | label | tipo |
|---|---|---|
| `is_paused` | optional | bool |
| `is_blurred` | optional | bool |

## LivestreamPaymentHistoryItem

| campo | label | tipo |
|---|---|---|
| `date` | optional | message `Date` |
| `status` | optional | enum `LivestreamPaymentHistoryItemStatus` |
| `status_text` | optional | string |
| `transaction_amount` | optional | int32 |
| `transaction_amount_text` | optional | string |

## LivestreamQualitySettings

| campo | label | tipo |
|---|---|---|
| `video_size` | optional | message `VideoSize` |
| `video_framerate` | optional | int32 |
| `video_bitrate` | optional | int32 |

## LivestreamReaction

| campo | label | tipo |
|---|---|---|
| `reaction_id` | optional | string |
| `reactions_count` | optional | int32 |

## LivestreamReactionIcon

| campo | label | tipo |
|---|---|---|
| `reaction_id` | optional | string |
| `reaction_image_url` | optional | string |
| `entry_point_icon_url` | optional | string |

## LivestreamRecord

| campo | label | tipo |
|---|---|---|
| `stream_id` | optional | string |
| `preview` | optional | message `Photo` |
| `viewers_count` | optional | int32 |
| `livestream_finished_at` | optional | int64 |

## LivestreamRecordList

| campo | label | tipo |
|---|---|---|
| `records` | repeated | message `LivestreamRecord` |
| `page_token` | optional | string |
| `total_count` | optional | int32 |

## LivestreamRecordPlaybackInfo

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `LivestreamRecordStatus` |
| `video_url` | optional | string |
| `check_again_in_sec` | optional | int32 |
| `timeline` | optional | message `LivestreamRecordTimeline` |
| `video_duration_sec` | optional | int32 |

## LivestreamRecordStats

| campo | label | tipo |
|---|---|---|
| `stream_id` | optional | string |
| `streamer_user_id` | optional | string |
| `event_type` | optional | enum `LivestreamRecordStatsEventType` |

## LivestreamRecordTimeline

| campo | label | tipo |
|---|---|---|
| `offset_sec` | optional | int32 |
| `duration_sec` | optional | int32 |
| `events` | repeated | message `LivestreamRecordTimelineEvent` |

## LivestreamRecordTimelineEvent

| campo | label | tipo |
|---|---|---|
| `position_ms` | optional | int64 |
| `type` | optional | enum `LivestreamRecordTimelineEventType` |
| `livestream_message` | optional | message `LivestreamMessage` |
| `leaderboard_entries` | repeated | message `LivestreamLeaderboardEntry` |
| `goal_progress` | optional | message `GoalProgress` |
| `viewers_count` | optional | int32 |

## LivestreamStats

| campo | label | tipo |
|---|---|---|
| `stream_duration_sec` | optional | int32 |
| `video_stats` | optional | message `StreamNetworkStats` |
| `audio_stats` | optional | message `StreamNetworkStats` |
| `total_stats` | optional | message `StreamNetworkStats` |
| `tx_video_size` | optional | message `VideoSize` |
| `rx_video_size` | optional | message `VideoSize` |
| `tx_video_fps` | optional | int32 |
| `rx_video_fps` | optional | int32 |
| `endpoint` | optional | message `WebSocketEndpoint` |
| `codecs` | repeated | message `CodecInfo` |

## LivestreamSystemMessage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `LivestreamSystemMessageType` |
| `target_message_id` | optional | string |
| `parameters` | optional | message `LivestreamParameters` |
| `user` | optional | message `User` |
| `show_message` | optional | bool |
| `earned_credits` | optional | int32 |
| `message_id` | optional | string |
| `goal` | optional | message `LivestreamGoal` |
| `final_screen_params` | optional | message `LivestreamFinalScreenParams` |

## LivestreamTips

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `promos` | repeated | message `PromoBlock` |

## LivestreamTokenProduct

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |
| `product_title` | optional | string |
| `product_items_amount` | optional | int32 |
| `display_price` | optional | string |
| `price` | optional | int32 |

## LivestreamTokenProductList

| campo | label | tipo |
|---|---|---|
| `product_list_type` | optional | enum `LivestreamTokenProductListType` |
| `title` | optional | string |
| `products` | repeated | message `LivestreamTokenProduct` |
| `buttons` | repeated | message `CallToAction` |
| `tokens_available_caption` | optional | string |
| `tokens_available_explanation` | optional | message `PromoBlock` |
| `tokens_on_hold_caption` | optional | string |
| `tokens_on_hold_explanation` | optional | message `PromoBlock` |

## Location

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `LocationType` |
| `country` | optional | message `Country` |
| `region` | optional | message `Region` |
| `city` | optional | message `City` |
| `context_info` | optional | string |
| `geo_position` | optional | message `GeoLocation` |

## LocationSendingSettings

| campo | label | tipo |
|---|---|---|
| `initial_locations_sending` | optional | float |
| `locations_sending_frequency` | optional | float |
| `on_wifi_frequency_multiplier` | optional | float |
| `skips_sending_locations_to_server_older_than` | optional | int32 |
| `max_locations_number_to_send` | optional | int32 |
| `force_sends_locations_when_turn_off_gps` | optional | bool |

## LocationSettings

| campo | label | tipo |
|---|---|---|
| `significant_distance_meters` | optional | int32 |
| `min_update_time_interval_sec` | optional | int32 |
| `min_update_distance_meters` | optional | int32 |

## LocationSuggestion

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `location` | optional | message `GeoLocation` |

## LocationTrackerState

| campo | label | tipo |
|---|---|---|
| `in_background` | optional | bool |
| `gps_tracking_is_on` | optional | bool |
| `region_monitoring_is_on` | optional | bool |
| `visits_event_monitoring_is_on` | optional | bool |
| `significant_changes_monitoring_is_on` | optional | bool |

## LocationTrackingSettings

| campo | label | tipo |
|---|---|---|
| `gps_tracking_settings` | optional | message `GPSTrackingSettings` |
| `gps_turn_off_fallback_settings` | optional | message `GPSTurnOffFallbackSettings` |
| `locations_filter_settings` | optional | message `LocationsFilterSettings` |
| `locations_deferring_settings` | optional | message `LocationsDeferringSettings` |

## LocationUpdatesSettings

| campo | label | tipo |
|---|---|---|
| `first_location_update_timeout` | optional | int32 |
| `location_tracking_settings` | optional | message `LocationTrackingSettings` |
| `locations_sending_settings` | optional | message `LocationSendingSettings` |

## LocationsDeferringSettings

| campo | label | tipo |
|---|---|---|
| `deferring_distance_change` | optional | int32 |
| `deferring_time_interval` | optional | int32 |

## LocationsFilterSettings

| campo | label | tipo |
|---|---|---|
| `distance_change` | optional | int32 |
| `time_change` | optional | int32 |
| `accuracy_change` | optional | int32 |

## LookalikesInfo

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |
| `photo_id` | optional | string |

## LottieAnimationParams

| campo | label | tipo |
|---|---|---|
| `base_url` | optional | string |
| `json_url` | optional | string |
| `image_urls` | repeated | string |

## ManualLocationDisclaimer

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `hyperlink_text` | optional | string |

## ManualLocationExplanatoryModal

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `sub_header` | optional | string |
| `primary_button` | optional | string |
| `secondary_button` | optional | string |

## ManualLocationProfileSection

| campo | label | tipo |
|---|---|---|
| `label` | optional | string |
| `description_device_location` | optional | string |
| `description_manual_location` | optional | string |

## MapSourceStats

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `used_image_url` | optional | string |
| `is_location_available` | optional | bool |

## MatchParams

| campo | label | tipo |
|---|---|---|
| `allow_send_stickers` | optional | bool |
| `match_photo` | optional | message `Photo` |
| `match_reaction_symbol` | optional | string |
| `reaction` | optional | message `Reaction` |

## MatchReactionSettings

| campo | label | tipo |
|---|---|---|
| `max_characters` | optional | int32 |
| `show_compliments_entry_point_animation` | optional | bool |
| `allow_voting_no_for_non_subscribers` | optional | bool |

## MatchScreenInfo

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `theme` | optional | enum `MatchScreenTheme` |
| `contents` | optional | message `UIElement` |

## MatchScreenSettings

| campo | label | tipo |
|---|---|---|
| `bff_match_expiration_time_sec` | optional | int32 |

## MatchScreenStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `theme` | optional | enum `MatchScreenTheme` |

## MatchSettings

| campo | label | tipo |
|---|---|---|
| `feature` | optional | message `ApplicationFeature` |
| `explanation_title` | optional | string |
| `explanation_message` | optional | string |

## Message

| campo | label | tipo |
|---|---|---|
| `name` | required | enum `MessageType` |
| `body` | optional | message `Object` |

## MessageBody

| campo | label | tipo |
|---|---|---|
| `p_integer` | optional | message `Integer` |
| `p_string` | optional | message `String` |
| `byte_array` | optional | message `ByteArray` |
| `message` | optional | message `Message` |
| `server_app_startup` | optional | message `ServerAppStartup` |
| `client_startup` | optional | message `ClientStartup` |
| `server_update_location` | optional | message `ServerUpdateLocation` |
| `server_login_by_password` | optional | message `ServerLoginByPassword` |
| `form_failure` | optional | message `FormFailure` |
| `app_settings` | optional | message `AppSettings` |
| `language` | optional | message `Language` |
| `modified_object` | optional | message `ModifiedObject` |
| `person` | optional | message `Person` |
| `person_profile` | optional | message `PersonProfile` |
| `person_status` | optional | message `PersonStatus` |
| `client_picture` | optional | message `ClientPicture` |
| `server_folder_action` | optional | message `ServerFolderAction` |
| `server_send_user_report` | optional | message `ServerSendUserReport` |
| `server_feedback_form` | optional | message `ServerFeedbackForm` |
| `search_settings` | optional | message `SearchSettings` |
| `server_encounters_vote` | optional | message `ServerEncountersVote` |
| `server_get_encounters` | optional | message `ServerGetEncounters` |
| `no_more_search_results` | optional | message `NoMoreSearchResults` |
| `client_encounters` | optional | message `ClientEncounters` |
| `album` | optional | message `Album` |
| `server_request_album_access` | optional | message `ServerRequestAlbumAccess` |
| `server_upload_photo` | optional | message `ServerUploadPhoto` |
| `chat_instance` | optional | message `ChatInstance` |
| `chat_message` | optional | message `ChatMessage` |
| `chat_is_writing` | optional | message `ChatIsWriting` |
| `server_request_picture` | optional | message `ServerRequestPicture` |
| `client_login_success` | optional | message `ClientLoginSuccess` |
| `phonebook_contact` | optional | message `PhonebookContact` |
| `user_report_type` | optional | message `UserReportType` |
| `client_open_chat` | optional | message `ClientOpenChat` |
| `server_get_city_name` | optional | message `ServerGetCityName` |
| `client_city_name` | optional | message `ClientCityName` |
| `server_open_chat` | optional | message `ServerOpenChat` |
| `server_error_message` | optional | message `ServerErrorMessage` |
| `server_get_album` | optional | message `ServerGetAlbum` |
| `save_profile` | optional | message `SaveProfile` |
| `client_vote_response` | optional | message `ClientVoteResponse` |
| `search_settings_failure` | optional | message `SearchSettingsFailure` |
| `search_settings_context` | optional | message `SearchSettingsContext` |
| `application_feature` | optional | message `ApplicationFeature` |
| `server_get_person_profile` | optional | message `ServerGetPersonProfile` |
| `profile_visiting_source` | optional | message `ProfileVisitingSource` |
| `chat_message_received` | optional | message `ChatMessageReceived` |
| `feature_product_list` | optional | message `FeatureProductList` |
| `purchase_receipt` | optional | message `PurchaseReceipt` |
| `client_upload_photo` | optional | message `ClientUploadPhoto` |
| `folder_request` | optional | message `FolderRequest` |
| `client_notification` | optional | message `ClientNotification` |
| `product_request` | optional | message `ProductRequest` |
| `purchase_transaction_setup` | optional | message `PurchaseTransactionSetup` |
| `purchase_transaction` | optional | message `PurchaseTransaction` |
| `purchase_transaction_failed` | optional | message `PurchaseTransactionFailed` |
| `client_purchase_receipt` | optional | message `ClientPurchaseReceipt` |
| `promo_block` | optional | message `PromoBlock` |
| `client_user_data_incomplete` | optional | message `ClientUserDataIncomplete` |
| `provider_product_id` | optional | message `ProviderProductId` |
| `product_terms` | optional | message `ProductTerms` |
| `payment_settings` | optional | message `PaymentSettings` |
| `feature_pre_purchase_info` | optional | message `FeaturePrePurchaseInfo` |
| `cities` | optional | message `Cities` |
| `tracking_code_select` | optional | message `TrackingCodeSelect` |
| `phonebook_contactlist` | optional | message `PhonebookContactlist` |
| `phonebook_contact_detail` | optional | message `PhonebookContactDetail` |
| `invite_data` | optional | message `InviteData` |
| `group` | optional | message `Group` |
| `interest` | optional | message `Interest` |
| `interests_groups` | optional | message `InterestsGroups` |
| `client_interests` | optional | message `ClientInterests` |
| `server_interests_get` | optional | message `ServerInterestsGet` |
| `interests_update` | optional | message `InterestsUpdate` |
| `analytics_event` | optional | message `AnalyticsEvent` |
| `server_get_user_list` | optional | message `ServerGetUserList` |
| `client_user_list` | optional | message `ClientUserList` |
| `client_change_host` | optional | message `ClientChangeHost` |
| `tiw_ideas` | optional | message `TiwIdeas` |
| `server_get_tiw_ideas` | optional | message `ServerGetTiwIdeas` |
| `server_request_album_access_level` | optional | message `ServerRequestAlbumAccessLevel` |
| `album_access` | optional | message `AlbumAccess` |
| `spp_purchase_statistic` | optional | message `SppPurchaseStatistic` |
| `server_section_user_action` | optional | message `ServerSectionUserAction` |
| `server_user_verified_get` | optional | message `ServerUserVerifiedGet` |
| `client_user_verified_get` | optional | message `ClientUserVerifiedGet` |
| `server_user_verify` | optional | message `ServerUserVerify` |
| `client_user_verify` | optional | message `ClientUserVerify` |
| `server_user_remove_verify` | optional | message `ServerUserRemoveVerify` |
| `client_user_remove_verify` | optional | message `ClientUserRemoveVerify` |
| `server_app_stats` | optional | message `ServerAppStats` |
| `server_get_chat_messages` | optional | message `ServerGetChatMessages` |
| `client_chat_messages` | optional | message `ClientChatMessages` |
| `client_server_test_error` | optional | message `ClientServerTestError` |
| `client_spotlight_meta_data` | optional | message `ClientSpotlightMetaData` |
| `server_get_city` | optional | message `ServerGetCity` |
| `city` | optional | message `City` |
| `server_init_spotlight` | optional | message `ServerInitSpotlight` |
| `spotlight_command` | optional | message `SpotlightCommand` |
| `server_image_action` | optional | message `ServerImageAction` |
| `client_image_action` | optional | message `ClientImageAction` |
| `client_get_rate_message` | optional | message `ClientGetRateMessage` |
| `server_delete_account` | optional | message `ServerDeleteAccount` |
| `client_delete_account_info` | optional | message `ClientDeleteAccountInfo` |
| `server_get_captcha` | optional | message `ServerGetCaptcha` |
| `client_get_captcha` | optional | message `ClientGetCaptcha` |
| `server_captcha_attempt` | optional | message `ServerCaptchaAttempt` |
| `client_captcha_attempt` | optional | message `ClientCaptchaAttempt` |
| `client_moderated_photos` | optional | message `ClientModeratedPhotos` |
| `client_social_sharing_providers` | optional | message `ClientSocialSharingProviders` |
| `server_get_social_sharing_providers` | optional | message `ServerGetSocialSharingProviders` |
| `chat_settings` | optional | message `ChatSettings` |
| `system_notification` | optional | message `SystemNotification` |
| `person_notice` | optional | message `PersonNotice` |
| `server_get_external_providers` | optional | message `ServerGetExternalProviders` |
| `external_providers` | optional | message `ExternalProviders` |
| `server_start_external_provider_import` | optional | message `ServerStartExternalProviderImport` |
| `external_provider_import_progress` | optional | message `ExternalProviderImportProgress` |
| `server_check_external_provider_import_progress` | optional | message `ServerCheckExternalProviderImportProgress` |
| `server_finish_external_provider_import` | optional | message `ServerFinishExternalProviderImport` |
| `external_provider_import_result` | optional | message `ExternalProviderImportResult` |
| `external_provider_security_credentials` | optional | message `ExternalProviderSecurityCredentials` |
| `server_get_profile_score` | optional | message `ServerGetProfileScore` |
| `profile_score` | optional | message `ProfileScore` |
| `delete_chat_message` | optional | message `DeleteChatMessage` |
| `delete_chat_message_result` | optional | message `DeleteChatMessageResult` |
| `server_update_session` | optional | message `ServerUpdateSession` |
| `server_registration` | optional | message `ServerRegistration` |
| `server_person_profile_edit_form` | optional | message `ServerPersonProfileEditForm` |
| `user_basic_info` | optional | message `UserBasicInfo` |
| `client_report_types` | optional | message `ClientReportTypes` |
| `client_feedback_list` | optional | message `ClientFeedbackList` |
| `server_change_password` | optional | message `ServerChangePassword` |
| `client_person_profile_edit_form` | optional | message `ClientPersonProfileEditForm` |
| `client_common_settings` | optional | message `ClientCommonSettings` |
| `s_e_o_info` | optional | message `SEOInfo` |
| `comet_configuration` | optional | message `CometConfiguration` |
| `credits_feature_list` | optional | message `CreditsFeatureList` |
| `ping` | optional | message `Ping` |
| `geo_location` | optional | message `GeoLocation` |
| `dev_feature` | optional | message `DevFeature` |
| `server_get_dev_feature` | optional | message `ServerGetDevFeature` |
| `client_languages` | optional | message `ClientLanguages` |
| `server_change_email` | optional | message `ServerChangeEmail` |
| `server_get_languages` | optional | message `ServerGetLanguages` |
| `server_get_secret_comments` | optional | message `ServerGetSecretComments` |
| `server_add_secret_comment` | optional | message `ServerAddSecretComment` |
| `client_secret_comments` | optional | message `ClientSecretComments` |
| `client_whats_new` | optional | message `ClientWhatsNew` |
| `client_delete_account_alternatives` | optional | message `ClientDeleteAccountAlternatives` |
| `user` | optional | message `User` |
| `server_get_user` | optional | message `ServerGetUser` |
| `server_get_captcha_by_context` | optional | message `ServerGetCaptchaByContext` |
| `client_captcha_settings` | optional | message `ClientCaptchaSettings` |
| `server_submit_referral_code` | optional | message `ServerSubmitReferralCode` |
| `client_referral_code_result` | optional | message `ClientReferralCodeResult` |
| `client_countries` | optional | message `ClientCountries` |
| `client_regions` | optional | message `ClientRegions` |
| `server_get_cities` | optional | message `ServerGetCities` |
| `client_cities` | optional | message `ClientCities` |
| `server_get_regions` | optional | message `ServerGetRegions` |
| `popularity_page` | optional | message `PopularityPage` |
| `search_distances` | optional | message `SearchDistances` |
| `push_info_list` | optional | message `PushInfoList` |
| `server_search_locations` | optional | message `ServerSearchLocations` |
| `client_locations` | optional | message `ClientLocations` |
| `server_move_photo` | optional | message `ServerMovePhoto` |
| `help_center_section_list` | optional | message `HelpCenterSectionList` |
| `server_help_center_get_question` | optional | message `ServerHelpCenterGetQuestion` |
| `help_center_question` | optional | message `HelpCenterQuestion` |
| `server_get_social_like_providers` | optional | message `ServerGetSocialLikeProviders` |
| `client_social_like_providers` | optional | message `ClientSocialLikeProviders` |
| `server_delete_secret_comment` | optional | message `ServerDeleteSecretComment` |
| `server_report_secret_comment` | optional | message `ServerReportSecretComment` |
| `server_rate_secret_comments` | optional | message `ServerRateSecretComments` |
| `server_subscribe_to_secret_comments` | optional | message `ServerSubscribeToSecretComments` |
| `client_secret_comment_added` | optional | message `ClientSecretCommentAdded` |
| `experimental_message_checker_config` | optional | message `ExperimentalMessageCheckerConfig` |
| `in_app_notification_info` | optional | message `InAppNotificationInfo` |
| `client_sticker_packs` | optional | message `ClientStickerPacks` |
| `gift_product_list` | optional | message `GiftProductList` |
| `purchased_gift_action` | optional | message `PurchasedGiftAction` |
| `server_help_center_get_section_list` | optional | message `ServerHelpCenterGetSectionList` |
| `survey_result` | optional | message `SurveyResult` |
| `server_get_next_promo_blocks` | optional | message `ServerGetNextPromoBlocks` |
| `client_next_promo_blocks` | optional | message `ClientNextPromoBlocks` |
| `server_open_messenger` | optional | message `ServerOpenMessenger` |
| `client_open_messenger` | optional | message `ClientOpenMessenger` |
| `server_get_promoted_video` | optional | message `ServerGetPromotedVideo` |
| `client_promoted_video` | optional | message `ClientPromotedVideo` |
| `client_spp_promo` | optional | message `ClientSppPromo` |
| `server_payment_unsubscribe` | optional | message `ServerPaymentUnsubscribe` |
| `server_save_user` | optional | message `ServerSaveUser` |
| `a_b_test` | optional | message `ABTest` |
| `client_credits_promo` | optional | message `ClientCreditsPromo` |
| `server_get_gift_product_list` | optional | message `ServerGetGiftProductList` |
| `server_united_friends_action` | optional | message `ServerUnitedFriendsAction` |
| `server_get_external_provider_imported_data` | optional | message `ServerGetExternalProviderImportedData` |
| `client_unsubscribe_alternative` | optional | message `ClientUnsubscribeAlternative` |
| `server_get_users` | optional | message `ServerGetUsers` |
| `client_users` | optional | message `ClientUsers` |
| `client_floating_button_config` | optional | message `ClientFloatingButtonConfig` |
| `server_validate_user_field` | optional | message `ServerValidateUserField` |
| `client_validate_user_field` | optional | message `ClientValidateUserField` |
| `server_get_terms_by_payment_product` | optional | message `ServerGetTermsByPaymentProduct` |
| `server_multi_app_stats` | optional | message `ServerMultiAppStats` |
| `server_get_report_types` | optional | message `ServerGetReportTypes` |
| `server_get_product_explanation` | optional | message `ServerGetProductExplanation` |
| `client_product_explanation` | optional | message `ClientProductExplanation` |
| `server_multi_upload_photo` | optional | message `ServerMultiUploadPhoto` |
| `client_multi_upload_photo` | optional | message `ClientMultiUploadPhoto` |
| `server_send_mobile_app_link` | optional | message `ServerSendMobileAppLink` |
| `client_send_mobile_app_link` | optional | message `ClientSendMobileAppLink` |
| `server_get_search_settings` | optional | message `ServerGetSearchSettings` |
| `server_save_search_settings` | optional | message `ServerSaveSearchSettings` |
| `client_search_settings` | optional | message `ClientSearchSettings` |
| `referrals_tracking_info` | optional | message `ReferralsTrackingInfo` |
| `server_set_verification_access_restrictions` | optional | message `ServerSetVerificationAccessRestrictions` |
| `client_verification_access_restrictions` | optional | message `ClientVerificationAccessRestrictions` |
| `server_access_request` | optional | message `ServerAccessRequest` |
| `server_access_response` | optional | message `ServerAccessResponse` |
| `server_switch_registration_login` | optional | message `ServerSwitchRegistrationLogin` |
| `server_get_invite_providers` | optional | message `ServerGetInviteProviders` |
| `client_invite_providers` | optional | message `ClientInviteProviders` |
| `client_start_profile_quality_walkthrough` | optional | message `ClientStartProfileQualityWalkthrough` |
| `client_finish_profile_quality_walkthrough` | optional | message `ClientFinishProfileQualityWalkthrough` |
| `server_chat_message_like` | optional | message `ServerChatMessageLike` |
| `server_get_lexemes` | optional | message `ServerGetLexemes` |
| `client_lexemes` | optional | message `ClientLexemes` |
| `client_security_page` | optional | message `ClientSecurityPage` |
| `server_security_action` | optional | message `ServerSecurityAction` |
| `server_security_check` | optional | message `ServerSecurityCheck` |
| `server_get_security_check_result` | optional | message `ServerGetSecurityCheckResult` |
| `client_security_check_result` | optional | message `ClientSecurityCheckResult` |
| `server_check_password_restrictions` | optional | message `ServerCheckPasswordRestrictions` |
| `client_check_password_restrictions` | optional | message `ClientCheckPasswordRestrictions` |
| `server_unlink_external_provider` | optional | message `ServerUnlinkExternalProvider` |
| `server_get_music_services` | optional | message `ServerGetMusicServices` |
| `client_music_services` | optional | message `ClientMusicServices` |
| `server_get_questions` | optional | message `ServerGetQuestions` |
| `client_questions` | optional | message `ClientQuestions` |
| `server_save_answer` | optional | message `ServerSaveAnswer` |
| `client_save_answer` | optional | message `ClientSaveAnswer` |
| `server_user_action` | optional | message `ServerUserAction` |
| `server_start_profile_quality_walkthrough` | optional | message `ServerStartProfileQualityWalkthrough` |
| `server_webrtc_start_call` | optional | message `ServerWebrtcStartCall` |
| `client_webrtc_start_call` | optional | message `ClientWebrtcStartCall` |
| `webrtc_call_configure` | optional | message `WebrtcCallConfigure` |
| `webrtc_call_action` | optional | message `WebrtcCallAction` |
| `server_webrtc_call_heartbeat` | optional | message `ServerWebrtcCallHeartbeat` |
| `client_webrtc_call_state` | optional | message `ClientWebrtcCallState` |
| `server_invite_contacts` | optional | message `ServerInviteContacts` |
| `client_invite_result` | optional | message `ClientInviteResult` |
| `server_webrtc_get_call_state` | optional | message `ServerWebrtcGetCallState` |
| `chat_message_read` | optional | message `ChatMessageRead` |
| `server_music_action` | optional | message `ServerMusicAction` |
| `server_get_final_questions_screen` | optional | message `ServerGetFinalQuestionsScreen` |
| `client_final_questions_screen` | optional | message `ClientFinalQuestionsScreen` |
| `server_send_multiple_chat_messages` | optional | message `ServerSendMultipleChatMessages` |
| `client_sent_multiple_chat_messages` | optional | message `ClientSentMultipleChatMessages` |
| `server_social_share` | optional | message `ServerSocialShare` |
| `server_get_conversations` | optional | message `ServerGetConversations` |
| `client_conversations` | optional | message `ClientConversations` |
| `server_get_conversation_details` | optional | message `ServerGetConversationDetails` |
| `conversation` | optional | message `Conversation` |
| `server_conversation_action` | optional | message `ServerConversationAction` |
| `client_conversation_action_result` | optional | message `ClientConversationActionResult` |
| `server_conversation_get_users_to_invite` | optional | message `ServerConversationGetUsersToInvite` |
| `client_conversation_users_to_invite` | optional | message `ClientConversationUsersToInvite` |
| `server_enable_external_feed` | optional | message `ServerEnableExternalFeed` |
| `client_enable_external_feed` | optional | message `ClientEnableExternalFeed` |
| `server_check_balance` | optional | message `ServerCheckBalance` |
| `client_balance` | optional | message `ClientBalance` |
| `server_get_sample_faces` | optional | message `ServerGetSampleFaces` |
| `client_sample_faces` | optional | message `ClientSampleFaces` |
| `server_get_twins` | optional | message `ServerGetTwins` |
| `client_twins` | optional | message `ClientTwins` |
| `server_get_terms` | optional | message `ServerGetTerms` |
| `server_user_substitute_action` | optional | message `ServerUserSubstituteAction` |
| `server_get_promo_blocks` | optional | message `ServerGetPromoBlocks` |
| `client_promo_blocks` | optional | message `ClientPromoBlocks` |
| `server_get_sticker_packs` | optional | message `ServerGetStickerPacks` |
| `server_get_shared_user` | optional | message `ServerGetSharedUser` |
| `client_get_shared_user` | optional | message `ClientGetSharedUser` |
| `server_request_verification` | optional | message `ServerRequestVerification` |
| `client_request_verification` | optional | message `ClientRequestVerification` |
| `server_switch_profile_mode` | optional | message `ServerSwitchProfileMode` |
| `client_switch_profile_mode` | optional | message `ClientSwitchProfileMode` |
| `server_album_action` | optional | message `ServerAlbumAction` |
| `server_get_deep_link` | optional | message `ServerGetDeepLink` |
| `client_deep_link` | optional | message `ClientDeepLink` |
| `client_external_ads_settings` | optional | message `ClientExternalAdsSettings` |
| `client_send_user_report` | optional | message `ClientSendUserReport` |
| `server_chat_message_action` | optional | message `ServerChatMessageAction` |
| `server_webrtc_get_start_call` | optional | message `ServerWebrtcGetStartCall` |
| `server_get_experience_form` | optional | message `ServerGetExperienceForm` |
| `client_experience_form` | optional | message `ClientExperienceForm` |
| `server_get_product_payment_config` | optional | message `ServerGetProductPaymentConfig` |
| `client_product_payment_config` | optional | message `ClientProductPaymentConfig` |
| `server_apply_for_job` | optional | message `ServerApplyForJob` |
| `server_report_client_integration` | optional | message `ServerReportClientIntegration` |
| `server_experience_action` | optional | message `ServerExperienceAction` |
| `client_experience_action` | optional | message `ClientExperienceAction` |
| `server_socket_push_acknowledgement` | optional | message `ServerSocketPushAcknowledgement` |
| `server_get_rewarded_videos` | optional | message `ServerGetRewardedVideos` |
| `client_rewarded_videos` | optional | message `ClientRewardedVideos` |
| `server_start_security_walkthrough` | optional | message `ServerStartSecurityWalkthrough` |
| `client_start_security_walkthrough` | optional | message `ClientStartSecurityWalkthrough` |
| `product_list_failure` | optional | message `ProductListFailure` |
| `client_start_password_recovery` | optional | message `ClientStartPasswordRecovery` |
| `server_reset_password` | optional | message `ServerResetPassword` |
| `server_get_promotional_user_list` | optional | message `ServerGetPromotionalUserList` |
| `client_link_external_provider_and_reload_onboarding` | optional | message `ClientLinkExternalProviderAndReloadOnboarding` |
| `server_get_daily_rewards` | optional | message `ServerGetDailyRewards` |
| `client_daily_rewards` | optional | message `ClientDailyRewards` |
| `server_get_security_page` | optional | message `ServerGetSecurityPage` |
| `client_upgrade` | optional | message `ClientUpgrade` |
| `server_validate_phone_number` | optional | message `ServerValidatePhoneNumber` |
| `server_send_forgot_password` | optional | message `ServerSendForgotPassword` |
| `server_get_assets_to_preload` | optional | message `ServerGetAssetsToPreload` |
| `client_assets_to_preload` | optional | message `ClientAssetsToPreload` |
| `server_livestream_action` | optional | message `ServerLivestreamAction` |
| `client_livestream_action` | optional | message `ClientLivestreamAction` |
| `livestream_event` | optional | message `LivestreamEvent` |
| `client_invite_flow_status` | optional | message `ClientInviteFlowStatus` |
| `server_get_rewarded_video_statuses` | optional | message `ServerGetRewardedVideoStatuses` |
| `client_rewarded_video_statuses` | optional | message `ClientRewardedVideoStatuses` |
| `client_livestream_action_failure` | optional | message `ClientLivestreamActionFailure` |
| `server_get_livestream_management_info` | optional | message `ServerGetLivestreamManagementInfo` |
| `livestream_management_info` | optional | message `LivestreamManagementInfo` |
| `server_livestream_token_purchase_transaction` | optional | message `ServerLivestreamTokenPurchaseTransaction` |
| `client_livestream_token_purchase_transaction` | optional | message `ClientLivestreamTokenPurchaseTransaction` |
| `client_livestream_goals` | optional | message `ClientLivestreamGoals` |
| `server_get_livestream_payment_history` | optional | message `ServerGetLivestreamPaymentHistory` |
| `client_livestream_payment_history` | optional | message `ClientLivestreamPaymentHistory` |
| `client_own_profile` | optional | message `ClientOwnProfile` |
| `server_rate_livestream` | optional | message `ServerRateLivestream` |
| `client_server_integration_result` | optional | message `ClientServerIntegrationResult` |
| `client_instant_paywall` | optional | message `ClientInstantPaywall` |
| `server_get_resources` | optional | message `ServerGetResources` |
| `client_resources` | optional | message `ClientResources` |
| `server_report_missing_option` | optional | message `ServerReportMissingOption` |
| `server_get_livestream_record_timeline` | optional | message `ServerGetLivestreamRecordTimeline` |
| `livestream_record_timeline` | optional | message `LivestreamRecordTimeline` |
| `server_get_livestream_record_list` | optional | message `ServerGetLivestreamRecordList` |
| `livestream_record_list` | optional | message `LivestreamRecordList` |
| `server_product_list_event` | optional | message `ServerProductListEvent` |
| `server_submit_phone_number` | optional | message `ServerSubmitPhoneNumber` |
| `client_phone_pin_form` | optional | message `ClientPhonePinForm` |
| `server_check_phone_pin` | optional | message `ServerCheckPhonePin` |
| `server_delete_photo` | optional | message `ServerDeletePhoto` |
| `server_get_livestream_tips` | optional | message `ServerGetLivestreamTips` |
| `client_livestream_tips` | optional | message `ClientLivestreamTips` |
| `client_screen_story` | optional | message `ClientScreenStory` |
| `server_confirm_screen_story` | optional | message `ServerConfirmScreenStory` |
| `server_external_ad_bidding` | optional | message `ServerExternalAdBidding` |
| `client_external_ad_bidding` | optional | message `ClientExternalAdBidding` |
| `server_finish_registration` | optional | message `ServerFinishRegistration` |
| `client_session_changed` | optional | message `ClientSessionChanged` |
| `server_submit_email` | optional | message `ServerSubmitEmail` |
| `server_get_user_substitute` | optional | message `ServerGetUserSubstitute` |
| `client_user_substitute` | optional | message `ClientUserSubstitute` |
| `server_get_registration_encounters` | optional | message `ServerGetRegistrationEncounters` |
| `server_get_delete_account_alternatives` | optional | message `ServerGetDeleteAccountAlternatives` |
| `server_get_url_preview` | optional | message `ServerGetUrlPreview` |
| `client_url_preview` | optional | message `ClientUrlPreview` |
| `client_request_network_info` | optional | message `ClientRequestNetworkInfo` |
| `server_report_network_info` | optional | message `ServerReportNetworkInfo` |
| `server_conversation_event` | optional | message `ServerConversationEvent` |
| `client_conversation_action` | optional | message `ClientConversationAction` |
| `server_forward_messages` | optional | message `ServerForwardMessages` |
| `server_get_moves_making_moves` | optional | message `ServerGetMovesMakingMoves` |
| `client_moves_making_moves` | optional | message `ClientMovesMakingMoves` |
| `server_save_moves_making_moves_choice` | optional | message `ServerSaveMovesMakingMovesChoice` |
| `server_check_phone_call` | optional | message `ServerCheckPhoneCall` |
| `client_check_phone_call` | optional | message `ClientCheckPhoneCall` |
| `server_switch_phone_verification_flow` | optional | message `ServerSwitchPhoneVerificationFlow` |
| `server_get_profile_summary` | optional | message `ServerGetProfileSummary` |
| `client_profile_summary` | optional | message `ClientProfileSummary` |
| `server_clear_chat_history` | optional | message `ServerClearChatHistory` |
| `server_start_photo_verification` | optional | message `ServerStartPhotoVerification` |
| `server_check_photo_verification` | optional | message `ServerCheckPhotoVerification` |
| `client_check_photo_verification` | optional | message `ClientCheckPhotoVerification` |
| `server_screen_story_flow_action` | optional | message `ServerScreenStoryFlowAction` |
| `server_stop_live_location_sharing` | optional | message `ServerStopLiveLocationSharing` |
| `server_watch_live_location` | optional | message `ServerWatchLiveLocation` |
| `client_watch_live_location` | optional | message `ClientWatchLiveLocation` |
| `server_update_chat_private_detector` | optional | message `ServerUpdateChatPrivateDetector` |
| `server_validate_purchase` | optional | message `ServerValidatePurchase` |
| `client_validate_purchase` | optional | message `ClientValidatePurchase` |
| `client_pin_form` | optional | message `ClientPinForm` |
| `server_check_pin` | optional | message `ServerCheckPin` |
| `server_mopub_impression` | optional | message `ServerMopubImpression` |
| `server_send_anti_ghosting` | optional | message `ServerSendAntiGhosting` |
| `server_webrtc_get_cancel_call` | optional | message `ServerWebrtcGetCancelCall` |
| `server_multiple_encounters_votes` | optional | message `ServerMultipleEncountersVotes` |
| `client_multiple_votes_responses` | optional | message `ClientMultipleVotesResponses` |
| `server_get_external_endpoints` | optional | message `ServerGetExternalEndpoints` |
| `client_external_endpoints` | optional | message `ClientExternalEndpoints` |
| `server_sync_instant_paywalls` | optional | message `ServerSyncInstantPaywalls` |
| `client_instant_paywall_list` | optional | message `ClientInstantPaywallList` |
| `server_search_interests` | optional | message `ServerSearchInterests` |
| `server_get_signin_token` | optional | message `ServerGetSigninToken` |
| `client_signin_token` | optional | message `ClientSigninToken` |
| `server_report_activity_counters` | optional | message `ServerReportActivtyCounters` |
| `client_request_activity_counters` | optional | message `ClientRequestActivityCounters` |
| `server_finish_profile_quality_walkthrough` | optional | message `ServerFinishProfileQualityWalkthrough` |
| `server_get_live_videos` | optional | message `ServerGetLiveVideos` |
| `client_live_videos` | optional | message `ClientLiveVideos` |
| `server_offer_action` | optional | message `ServerOfferAction` |
| `server_send_reaction` | optional | message `ServerSendReaction` |
| `server_quiz_start_game` | optional | message `ServerQuizStartGame` |
| `server_quiz_stop_game` | optional | message `ServerQuizStopGame` |
| `server_quiz_get_update` | optional | message `ServerQuizGetUpdate` |
| `server_quiz_send_update` | optional | message `ServerQuizSendUpdate` |
| `client_quiz_update` | optional | message `ClientQuizUpdate` |
| `server_date_night_get` | optional | message `ServerDateNightGet` |
| `server_date_night_start` | optional | message `ServerDateNightStart` |
| `server_date_night_cancel` | optional | message `ServerDateNightCancel` |
| `client_date_night` | optional | message `ClientDateNight` |
| `client_date_night_start_call` | optional | message `ClientDateNightStartCall` |
| `server_date_night_invite` | optional | message `ServerDateNightInvite` |
| `client_chat_updated` | optional | message `ClientChatUpdated` |
| `server_quiz_set_round_ready` | optional | message `ServerQuizSetRoundReady` |
| `server_video_conference_join_attempt` | optional | message `ServerVideoConferenceJoinAttempt` |
| `client_video_conference_join_parameters` | optional | message `ClientVideoConferenceJoinParameters` |
| `server_export_chat` | optional | message `ServerExportChat` |
| `client_export_chat` | optional | message `ClientExportChat` |
| `server_get_time_settings` | optional | message `ServerGetTimeSettings` |
| `client_time_settings` | optional | message `ClientTimeSettings` |
| `server_check_age_verification` | optional | message `ServerCheckAgeVerification` |
| `client_check_age_verification` | optional | message `ClientCheckAgeVerification` |
| `server_get_dating_hub_home` | optional | message `ServerGetDatingHubHome` |
| `client_dating_hub_home` | optional | message `ClientDatingHubHome` |
| `server_get_dating_hub_experience_details` | optional | message `ServerGetDatingHubExperienceDetails` |
| `client_dating_hub_experience_details` | optional | message `ClientDatingHubExperienceDetails` |
| `server_dating_hub_share_experience` | optional | message `ServerDatingHubShareExperience` |
| `server_restore_purchases` | optional | message `ServerRestorePurchases` |
| `server_video_conference_broadcast_start` | optional | message `ServerVideoConferenceBroadcastStart` |
| `client_video_conference_broadcast_parameters` | optional | message `ClientVideoConferenceBroadcastParameters` |
| `server_video_conference_broadcast_stop` | optional | message `ServerVideoConferenceBroadcastStop` |
| `client_video_conference_broadcast_stop` | optional | message `ClientVideoConferenceBroadcastStop` |
| `server_start_document_photo_verification` | optional | message `ServerStartDocumentPhotoVerification` |
| `server_check_document_photo_verification` | optional | message `ServerCheckDocumentPhotoVerification` |
| `client_check_document_photo_verification` | optional | message `ClientCheckDocumentPhotoVerification` |
| `server_date_night_selector_get_available_games` | optional | message `ServerDateNightSelectorGetAvailableGames` |
| `client_date_night_selector_available_games` | optional | message `ClientDateNightSelectorAvailableGames` |
| `server_date_night_select_game` | optional | message `ServerDateNightSelectGame` |
| `client_date_night_game_selected` | optional | message `ClientDateNightGameSelected` |
| `client_date_night_launch_game` | optional | message `ClientDateNightLaunchGame` |
| `client_onboarding_config` | optional | message `ClientOnboardingConfig` |
| `server_submit_survey_answer` | optional | message `ServerSubmitSurveyAnswer` |
| `server_get_bff_collective_list` | optional | message `ServerGetBffCollectiveList` |
| `client_bff_collective_list` | optional | message `ClientBffCollectiveList` |
| `server_get_bff_collective_info` | optional | message `ServerGetBffCollectiveInfo` |
| `client_bff_collective_info` | optional | message `ClientBffCollectiveInfo` |
| `server_get_recommended_hives` | optional | message `ServerGetRecommendedHives` |
| `client_recommended_hives` | optional | message `ClientRecommendedHives` |
| `server_get_subscribed_hives` | optional | message `ServerGetSubscribedHives` |
| `client_subscribed_hives` | optional | message `ClientSubscribedHives` |
| `server_get_hive_info` | optional | message `ServerGetHiveInfo` |
| `client_hive_info` | optional | message `ClientHiveInfo` |
| `server_hive_join_request` | optional | message `ServerHiveJoinRequest` |
| `server_hive_leave` | optional | message `ServerHiveLeave` |
| `server_get_bff_collective_channel` | optional | message `ServerGetBffCollectiveChannel` |
| `client_bff_collective_channel` | optional | message `ClientBffCollectiveChannel` |
| `server_join_bff_collective_channel` | optional | message `ServerJoinBffCollectiveChannel` |
| `client_join_bff_collective_channel` | optional | message `ClientJoinBffCollectiveChannel` |
| `server_leave_bff_collective_channel` | optional | message `ServerLeaveBffCollectiveChannel` |
| `client_leave_bff_collective_channel` | optional | message `ClientLeaveBffCollectiveChannel` |
| `server_get_bff_collective_channel_posts` | optional | message `ServerGetBffCollectiveChannelPosts` |
| `client_bff_collective_channel_posts` | optional | message `ClientBffCollectiveChannelPosts` |
| `server_create_bff_collective_channel_post` | optional | message `ServerCreateBffCollectiveChannelPost` |
| `client_bff_collective_created_channel_post` | optional | message `ClientBffCollectiveCreatedChannelPost` |
| `server_get_bff_collective_channel_post_comments` | optional | message `ServerGetBffCollectiveChannelPostComments` |
| `client_bff_collective_channel_post_comments` | optional | message `ClientBffCollectiveChannelPostComments` |
| `server_add_comment_to_bff_collective_channel_post` | optional | message `ServerAddCommentToBffCollectiveChannelPost` |
| `client_bff_collective_added_comment_to_channel_post` | optional | message `ClientBffCollectiveAddedCommentToChannelPost` |
| `server_review_enhanced_photos` | optional | message `ServerReviewEnhancedPhotos` |
| `client_review_enhanced_photos` | optional | message `ClientReviewEnhancedPhotos` |
| `server_submit_enhanced_photo_decision` | optional | message `ServerSubmitEnhancedPhotoDecision` |
| `server_get_bff_collective_channel_post_with_comments` | optional | message `ServerGetBffCollectiveChannelPostWithComments` |
| `client_bff_collective_channel_post_with_comments` | optional | message `ClientBffCollectiveChannelPostWithComments` |
| `server_hive_join_request_cancel` | optional | message `ServerHiveJoinRequestCancel` |
| `server_hive_join_request_approve` | optional | message `ServerHiveJoinRequestApprove` |
| `server_hive_join_request_decline` | optional | message `ServerHiveJoinRequestDecline` |
| `server_create_hive` | optional | message `ServerCreateHive` |
| `client_create_hive` | optional | message `ClientCreateHive` |
| `server_update_hive` | optional | message `ServerUpdateHive` |
| `client_update_hive` | optional | message `ClientUpdateHive` |
| `server_publish_hive` | optional | message `ServerPublishHive` |
| `server_invite_contacts_to_hive` | optional | message `ServerInviteContactsToHive` |
| `server_get_bff_collective_channel_post` | optional | message `ServerGetBffCollectiveChannelPost` |
| `client_bff_collective_channel_post` | optional | message `ClientBffCollectiveChannelPost` |
| `client_hive_subscription_status_update` | optional | message `ClientHiveSubscriptionStatusUpdate` |
| `server_get_bff_collective_posts` | optional | message `ServerGetBffCollectivePosts` |
| `client_bff_collective_posts` | optional | message `ClientBffCollectivePosts` |
| `server_create_bff_collective_post` | optional | message `ServerCreateBffCollectivePost` |
| `client_bff_collective_created_post` | optional | message `ClientBffCollectiveCreatedPost` |
| `server_get_bff_collective_post` | optional | message `ServerGetBffCollectivePost` |
| `client_bff_collective_post` | optional | message `ClientBffCollectivePost` |
| `server_get_bff_collective_post_comments` | optional | message `ServerGetBffCollectivePostComments` |
| `client_bff_collective_post_comments` | optional | message `ClientBffCollectivePostComments` |
| `server_bff_collective_add_comment_to_post` | optional | message `ServerBffCollectiveAddCommentToPost` |
| `client_bff_collective_comment_added_to_post` | optional | message `ClientBffCollectiveCommentAddedToPost` |
| `server_bff_collective_update_topic_subscription_status` | optional | message `ServerBffCollectiveUpdateTopicSubscriptionStatus` |
| `client_bff_collective_topic_subscription_status` | optional | message `ClientBffCollectiveTopicSubscriptionStatus` |
| `server_bff_collective_delete_post` | optional | message `ServerBffCollectiveDeletePost` |
| `client_bff_collective_post_deleted` | optional | message `ClientBffCollectivePostDeleted` |
| `server_bff_collective_delete_comment_from_post` | optional | message `ServerBffCollectiveDeleteCommentFromPost` |
| `client_bff_collective_deleted_comment_from_post` | optional | message `ClientBffCollectiveDeletedCommentFromPost` |
| `client_hive_join_request_pending` | optional | message `ClientHiveJoinRequestPending` |
| `server_get_bee_key_qr_code` | optional | message `ServerGetBeeKeyQrCode` |
| `client_bee_key_qr_code` | optional | message `ClientBeeKeyQrCode` |
| `server_start_bff_collective_broadcast` | optional | message `ServerStartBffCollectiveBroadcast` |
| `client_bff_collective_broadcast_started` | optional | message `ClientBffCollectiveBroadcastStarted` |
| `server_stop_bff_collective_broadcast` | optional | message `ServerStopBffCollectiveBroadcast` |
| `client_bff_collective_broadcast_stopped` | optional | message `ClientBffCollectiveBroadcastStopped` |
| `server_would_you_rather_game_action` | optional | message `ServerWouldYouRatherGameAction` |
| `client_would_you_rather_game_action` | optional | message `ClientWouldYouRatherGameAction` |
| `client_would_you_rather_game_event` | optional | message `ClientWouldYouRatherGameEvent` |
| `server_remove_hive_members` | optional | message `ServerRemoveHiveMembers` |
| `server_delete_hive` | optional | message `ServerDeleteHive` |
| `server_change_hive_admin` | optional | message `ServerChangeHiveAdmin` |
| `server_get_bff_collective_discovery_swimlanes` | optional | message `ServerGetBffCollectiveDiscoverySwimlanes` |
| `client_bff_collective_discovery_swimlanes` | optional | message `ClientBffCollectiveDiscoverySwimlanes` |
| `server_bff_collective_update_subscription_status` | optional | message `ServerBffCollectiveUpdateSubscriptionStatus` |
| `client_bff_collective_subscription_status` | optional | message `ClientBffCollectiveSubscriptionStatus` |
| `server_get_bff_collective_posts_list` | optional | message `ServerGetBffCollectivePostsList` |
| `client_plaid_institutions` | optional | message `ClientPlaidInstitutions` |
| `server_reveal_profile` | optional | message `ServerRevealProfile` |
| `server_update_ask_me_about_hint` | optional | message `ServerUpdateAskMeAboutHint` |
| `client_updated_ask_me_about_hint` | optional | message `ClientUpdatedAskMeAboutHint` |
| `server_get_hive_video_room_status` | optional | message `ServerGetHiveVideoRoomStatus` |
| `client_hive_video_room_status` | optional | message `ClientHiveVideoRoomStatus` |
| `server_get_hive_video_room_credentials` | optional | message `ServerGetHiveVideoRoomCredentials` |
| `client_hive_video_room_credentials` | optional | message `ClientHiveVideoRoomCredentials` |
| `server_leave_hive_video_room` | optional | message `ServerLeaveHiveVideoRoom` |
| `server_feedback_list` | optional | message `ServerFeedbackList` |
| `server_bff_collective_check_new_activity_available` | optional | message `ServerBffCollectiveCheckNewActivityAvailable` |
| `client_bff_collective_new_activity_available` | optional | message `ClientBffCollectiveNewActivityAvailable` |
| `server_bff_collective_get_recent_activity` | optional | message `ServerBffCollectiveGetRecentActivity` |
| `client_bff_collective_recent_activity` | optional | message `ClientBffCollectiveRecentActivity` |
| `server_bff_collective_mark_activity_handled` | optional | message `ServerBffCollectiveMarkActivityHandled` |
| `client_bff_collective_activity_handled` | optional | message `ClientBffCollectiveActivityHandled` |
| `server_test_next_gen_service` | optional | message `ServerTestNextGenService` |
| `client_test_next_gen_service` | optional | message `ClientTestNextGenService` |
| `server_google_impression` | optional | message `ServerGoogleImpression` |
| `server_bff_collective_mark_guidelines_accepted` | optional | message `ServerBffCollectiveMarkGuidelinesAccepted` |
| `server_get_student_email_verification_flow` | optional | message `ServerGetStudentEmailVerificationFlow` |
| `client_student_email_verification_flow` | optional | message `ClientStudentEmailVerificationFlow` |
| `server_submit_student_email` | optional | message `ServerSubmitStudentEmail` |
| `server_hive_accept_invite` | optional | message `ServerHiveAcceptInvite` |
| `client_hive_accept_invite` | optional | message `ClientHiveAcceptInvite` |
| `server_bumble_speed_dating_opt_in` | optional | message `ServerBumbleSpeedDatingOptIn` |
| `server_bumble_speed_dating_opt_out` | optional | message `ServerBumbleSpeedDatingOptOut` |
| `server_get_bumble_speed_dating_game` | optional | message `ServerGetBumbleSpeedDatingGame` |
| `server_bumble_speed_dating_vote` | optional | message `ServerBumbleSpeedDatingVote` |
| `client_bumble_speed_dating_game` | optional | message `ClientBumbleSpeedDatingGame` |
| `server_award_known_for_badge` | optional | message `ServerAwardKnownForBadge` |
| `server_delete_account_flow` | optional | message `ServerDeleteAccountFlow` |
| `server_get_awardable_known_for_badges` | optional | message `ServerGetAwardableKnownForBadges` |
| `client_awardable_known_for_badges` | optional | message `ClientAwardableKnownForBadges` |
| `server_create_poll` | optional | message `ServerCreatePoll` |
| `server_search_hives` | optional | message `ServerSearchHives` |
| `client_hives_search_results` | optional | message `ClientHivesSearchResults` |
| `client_known_for_badge_awarded` | optional | message `ClientKnownForBadgeAwarded` |
| `server_get_direct_ad_settings` | optional | message `ServerGetDirectAdSettings` |
| `client_direct_ads_settings` | optional | message `ClientDirectAdsSettings` |
| `server_get_hives_activity` | optional | message `ServerGetHivesActivity` |
| `client_hives_activity` | optional | message `ClientHivesActivity` |
| `server_get_hive_content` | optional | message `ServerGetHiveContent` |
| `client_hive_content` | optional | message `ClientHiveContent` |
| `server_bumble_speed_dating_end_chat` | optional | message `ServerBumbleSpeedDatingEndChat` |
| `server_payment_provider_banks` | optional | message `ServerPaymentProviderBanks` |
| `client_payment_provider_banks` | optional | message `ClientPaymentProviderBanks` |
| `client_bumble_speed_dating_game_updated` | optional | message `ClientBumbleSpeedDatingGameUpdated` |
| `server_create_hive_post` | optional | message `ServerCreateHivePost` |
| `client_hive_created_post` | optional | message `ClientHiveCreatedPost` |
| `server_get_hive_post` | optional | message `ServerGetHivePost` |
| `client_hive_post` | optional | message `ClientHivePost` |
| `server_get_hive_post_comments` | optional | message `ServerGetHivePostComments` |
| `client_hive_post_comments` | optional | message `ClientHivePostComments` |
| `server_hive_add_comment_to_post` | optional | message `ServerHiveAddCommentToPost` |
| `client_hive_comment_added_to_post` | optional | message `ClientHiveCommentAddedToPost` |
| `server_hive_delete_post` | optional | message `ServerHiveDeletePost` |
| `client_hive_post_deleted` | optional | message `ClientHivePostDeleted` |
| `server_hive_delete_comment_from_post` | optional | message `ServerHiveDeleteCommentFromPost` |
| `client_hive_deleted_comment_from_post` | optional | message `ClientHiveDeletedCommentFromPost` |
| `server_get_hive_list` | optional | message `ServerGetHiveList` |
| `client_hive_list` | optional | message `ClientHiveList` |
| `server_create_hive_event` | optional | message `ServerCreateHiveEvent` |
| `client_hive_created_event` | optional | message `ClientHiveCreatedEvent` |
| `server_get_hive_event` | optional | message `ServerGetHiveEvent` |
| `client_hive_event` | optional | message `ClientHiveEvent` |
| `server_hive_cancel_event` | optional | message `ServerHiveCancelEvent` |
| `client_hive_event_cancelled` | optional | message `ClientHiveEventCancelled` |
| `server_hive_update_attending_event_status` | optional | message `ServerHiveUpdateAttendingEventStatus` |
| `client_hive_attending_event_status_updated` | optional | message `ClientHiveAttendingEventStatusUpdated` |
| `server_bff_get_recent_notifications` | optional | message `ServerBffGetRecentNotifications` |
| `client_bff_recent_notifications` | optional | message `ClientBffRecentNotifications` |
| `server_bff_mark_notifications` | optional | message `ServerBffMarkNotifications` |
| `client_bff_marked_notifications` | optional | message `ClientBffMarkedNotifications` |
| `server_import_profile` | optional | message `ServerImportProfile` |
| `client_import_profile` | optional | message `ClientImportProfile` |
| `server_check_import_profile` | optional | message `ServerCheckImportProfile` |
| `server_save_sourcepoint_consent` | optional | message `ServerSaveSourcepointConsent` |
| `server_get_billing_plan` | optional | message `ServerGetBillingPlan` |
| `client_billing_plan` | optional | message `ClientBillingPlan` |
| `client_billing_plan_changed` | optional | message `ClientBillingPlanChanged` |
| `server_check_verification_pin` | optional | message `ServerCheckVerificationPin` |
| `server_get_photos_stickers` | optional | message `ServerGetPhotosStickers` |
| `client_photos_stickers` | optional | message `ClientPhotosStickers` |
| `server_submit_quiz_match_answers` | optional | message `ServerSubmitQuizMatchAnswers` |
| `server_sourcepoint_reshow_consent` | optional | message `ServerSourcepointReshowConsent` |
| `server_get_quiz_match_flow` | optional | message `ServerGetQuizMatchFlow` |
| `client_quiz_match_flow` | optional | message `ClientQuizMatchFlow` |
| `server_otp_push_notification` | optional | message `ServerOtpPushNotification` |
| `push_token_confirmation` | optional | message `PushTokenConfirmation` |
| `server_interests_ad_campaign_start` | optional | message `ServerInterestsAdCampaignStart` |
| `server_warning_acknowledged` | optional | message `ServerWarningAcknowledged` |
| `server_get_quick_hello_with_chat` | optional | message `ServerGetQuickHelloWithChat` |
| `client_quick_hello_with_chat` | optional | message `ClientQuickHelloWithChat` |
| `server_passkey_registration_start` | optional | message `ServerPasskeyRegistrationStart` |
| `client_passkey_registration_challenge` | optional | message `ClientPasskeyRegistrationChallenge` |
| `server_passkey_registration_credential` | optional | message `ServerPasskeyRegistrationCredential` |
| `server_passkey_registration_cancel` | optional | message `ServerPasskeyRegistrationCancel` |
| `server_passkey_authorization_start` | optional | message `ServerPasskeyAuthorizationStart` |
| `client_passkey_authorization_challenge` | optional | message `ClientPasskeyAuthorizationChallenge` |
| `server_passkey_authorization_credential` | optional | message `ServerPasskeyAuthorizationCredential` |
| `server_passkey_authorization_cancel` | optional | message `ServerPasskeyAuthorizationCancel` |
| `server_check_block_dispute` | optional | message `ServerCheckBlockDispute` |
| `client_check_block_dispute` | optional | message `ClientCheckBlockDispute` |
| `server_hive_search_places` | optional | message `ServerHiveSearchPlaces` |
| `client_hive_search_places_result` | optional | message `ClientHiveSearchPlacesResult` |
| `server_get_ice_breakers_ai` | optional | message `ServerGetIceBreakersAi` |
| `client_ice_breakers_ai` | optional | message `ClientIceBreakersAi` |
| `server_hive_update_basic_info` | optional | message `ServerHiveUpdateBasicInfo` |
| `server_hive_update_appointment` | optional | message `ServerHiveUpdateAppointment` |
| `server_check_id_verification` | optional | message `ServerCheckIdVerification` |
| `client_check_id_verification` | optional | message `ClientCheckIdVerification` |
| `server_get_hives` | optional | message `ServerGetHives` |
| `client_hives` | optional | message `ClientHives` |
| `server_get_astrology_cosmic_connections` | optional | message `ServerGetAstrologyCosmicConnections` |
| `client_astrology_cosmic_connections` | optional | message `ClientAstrologyCosmicConnections` |
| `server_get_bff_discovery_home` | optional | message `ServerGetBffDiscoveryHome` |
| `client_get_bff_discovery_home` | optional | message `ClientGetBffDiscoveryHome` |
| `server_get_bff_discovery_section` | optional | message `ServerGetBffDiscoverySection` |
| `client_get_bff_discovery_section` | optional | message `ClientGetBffDiscoverySection` |
| `server_acknowledge_content_removed` | optional | message `ServerAcknowledgeContentRemoved` |
| `server_sourcepoint_initialize` | optional | message `ServerSourcepointInitialize` |
| `server_photo_blur_choice` | optional | message `ServerPhotoBlurChoice` |
| `server_appeal_content_removed` | optional | message `ServerAppealContentRemoved` |
| `server_acknowledge_content_removed_by_id` | optional | message `ServerAcknowledgeContentRemovedById` |
| `server_start_id_verification` | optional | message `ServerStartIdVerification` |
| `server_send_arkose_token` | optional | message `ServerSendArkoseToken` |
| `client_send_arkose_token` | optional | message `ClientSendArkoseToken` |
| `server_review_user_input` | optional | message `ServerReviewUserInput` |
| `client_review_user_input` | optional | message `ClientReviewUserInput` |
| `server_get_bapi_access_token` | optional | message `ServerGetBapiAccessToken` |
| `client_bapi_access_token` | optional | message `ClientBapiAccessToken` |
| `server_get_veriff_session` | optional | message `ServerGetVeriffSession` |
| `client_get_veriff_session` | optional | message `ClientGetVeriffSession` |
| `server_get_instant_match_qr_code` | optional | message `ServerGetInstantMatchQrCode` |
| `client_instant_match_qr_code` | optional | message `ClientInstantMatchQrCode` |
| `server_update_share_date` | optional | message `ServerUpdateShareDate` |
| `client_update_share_date` | optional | message `ClientUpdateShareDate` |
| `server_get_location_suggestions` | optional | message `ServerGetLocationSuggestions` |
| `client_get_location_suggestions` | optional | message `ClientGetLocationSuggestions` |
| `server_res_icr_submit_appeal` | optional | message `ServerResIcrSubmitAppeal` |
| `server_send_arkose_encrypted_data` | optional | message `ServerSendArkoseEncryptedData` |
| `client_send_arkose_encrypted_data` | optional | message `ClientSendArkoseEncryptedData` |
| `server_check_purchase_transaction` | optional | message `ServerCheckPurchaseTransaction` |
| `client_purchase_transaction_status` | optional | message `ClientPurchaseTransactionStatus` |
| `server_start_external_purchase` | optional | message `ServerStartExternalPurchase` |
| `server_send_unmatch_reason` | optional | message `ServerSendUnmatchReason` |
| `server_send_block_reason` | optional | message `ServerSendBlockReason` |
| `client_promos` | optional | message `ClientPromos` |
| `server_save_billing_email` | optional | message `ServerSaveBillingEmail` |
| `server_get_profile_quality_tip` | optional | message `ServerGetProfileQualityTip` |
| `server_get_external_webapp_payment_provider_link` | optional | message `ServerGetExternalWebappPaymentProviderLink` |
| `client_external_webapp_payment_provider_link` | optional | message `ClientExternalWebappPaymentProviderLink` |
| `client_prove_auth_data` | optional | message `ClientProveAuthData` |
| `server_complete_prove_auth_flow` | optional | message `ServerCompleteProveAuthFlow` |
| `server_send_age_signal` | optional | message `ServerSendAgeSignal` |
| `server_get_otp_form` | optional | message `ServerGetOtpForm` |
| `server_get_braze_auth_data` | optional | message `ServerGetBrazeAuthData` |
| `client_braze_auth_data` | optional | message `ClientBrazeAuthData` |
| `server_xpi_evaluate` | optional | message `ServerXpiEvaluate` |
| `client_xpi_evaluate` | optional | message `ClientXpiEvaluate` |
| `server_log_xpi_exposures` | optional | message `ServerLogXpiExposures` |
| `message_id` | optional | int32 |
| `message_type` | optional | enum `MessageType` |
| `object_type` | optional | enum `ObjectType` |
| `experimental_server_get_live_photos` | optional | message `ExperimentalServerGetLivePhotos` |
| `experimental_client_live_photos` | optional | message `ExperimentalClientLivePhotos` |
| `experimental_server_confirm_email` | optional | message `ExperimentalServerConfirmEmail` |
| `experimental_client_confirm_email` | optional | message `ExperimentalClientConfirmEmail` |

## MessageModerationConsentStats

| campo | label | tipo |
|---|---|---|
| `client_source` | optional | enum `ClientSource` |
| `is_granted` | optional | bool |

## MetaTag

| campo | label | tipo |
|---|---|---|
| `property` | optional | string |
| `content` | optional | string |

## MetricKitConfig

| campo | label | tipo |
|---|---|---|
| `should_report_metric_data_availability` | optional | bool |
| `min_delay_between_metric_data_availability_reports_sec` | optional | int32 |

## MetricKitMetricDataAvailabilityStats

| campo | label | tipo |
|---|---|---|
| `is_metric_data_available` | optional | bool |

## MlInferenceConfig

| campo | label | tipo |
|---|---|---|
| `model_id` | optional | int32 |
| `model_type` | optional | enum `MlModelType` |
| `context` | optional | enum `ClientSource` |
| `probability_thresholds` | repeated | message `ProbabilityThreshold` |
| `stages` | repeated | message `MlModelInferenceStage` |

## MlModel

| campo | label | tipo |
|---|---|---|
| `model_id` | optional | int32 |
| `assets` | repeated | message `MlModelAsset` |

## MlModelAsset

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `MlModelAssetType` |
| `is_compressed` | optional | bool |
| `url` | optional | string |

## MlModelInferenceStage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `MlModelInferenceStageType` |
| `timeout_ms` | optional | int32 |

## MlModelInferenceStageStats

| campo | label | tipo |
|---|---|---|
| `stage_type` | optional | enum `MlModelInferenceStageType` |
| `time_ms` | optional | int32 |
| `result_type` | optional | enum `MlModelInferenceStageResultType` |
| `error_message` | optional | string |

## MlModelInferenceStats

| campo | label | tipo |
|---|---|---|
| `model_id` | optional | int32 |
| `inputs` | repeated | message `MlModelInput` |
| `outputs` | repeated | message `MlModelOutput` |
| `stage_stats` | repeated | message `MlModelInferenceStageStats` |
| `context` | optional | enum `ClientSource` |

## MlModelInput

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |

## MlModelOutput

| campo | label | tipo |
|---|---|---|
| `shape` | repeated | int32 |
| `fp32_contents` | repeated | float |

## MlModelRef

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `MlModelType` |
| `api_version` | optional | int32 |

## ModifiedObject

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | required | int64 |

## MoodStatus

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `emoji` | optional | string |
| `name` | optional | string |
| `type` | optional | enum `MoodStatusType` |

## MovesMakingMovesChoice

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `text` | optional | string |
| `explanation_url` | optional | string |
| `hp_element` | optional | int32 |
| `explanation_text` | optional | string |
| `icon_url` | optional | string |

## Multimedia

| campo | label | tipo |
|---|---|---|
| `format` | required | enum `MultimediaFormat` |
| `visibility` | required | message `MultimediaVisibility` |
| `data` | optional | bytes |
| `photo` | optional | message `Photo` |
| `view_date` | optional | int64 |
| `audio` | optional | message `Audio` |
| `livestream` | optional | message `Livestream` |

## MultimediaConfig

| campo | label | tipo |
|---|---|---|
| `visibility` | repeated | message `MultimediaVisibility` |
| `format` | optional | enum `MultimediaFormat` |
| `min_length` | optional | int32 |
| `max_length` | optional | int32 |

## MultimediaSettings

| campo | label | tipo |
|---|---|---|
| `feature` | optional | message `ApplicationFeature` |
| `multimedia_config` | optional | message `MultimediaConfig` |
| `multimedia_configs` | repeated | message `MultimediaConfig` |

## MultimediaVisibility

| campo | label | tipo |
|---|---|---|
| `visibility_type` | required | enum `MultimediaVisibilityType` |
| `seconds` | optional | int32 |
| `display_value` | optional | string |

## MusicAlbum

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `artist_id` | optional | string |
| `name` | optional | string |
| `preview_image_url` | optional | string |
| `large_image_url` | optional | string |
| `tracks` | repeated | message `MusicTrack` |

## MusicArtist

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `albums` | repeated | message `MusicAlbum` |
| `preview_image_url` | optional | string |
| `large_image_url` | optional | string |
| `streaming_url` | optional | string |
| `hidden` | optional | bool |

## MusicService

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `MusicServiceStatus` |
| `error` | optional | message `ServerErrorMessage` |
| `external_provider` | optional | message `ExternalProvider` |
| `top_artists` | repeated | message `MusicArtist` |
| `status_comment` | optional | string |

## MusicTrack

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `album_id` | optional | string |
| `artist_id` | optional | string |
| `name` | optional | string |
| `streaming_url` | optional | string |
| `preview_url` | optional | string |
| `download_url` | optional | string |
| `duration` | optional | int32 |
| `external_provider` | optional | message `ExternalProvider` |
| `storefront` | optional | string |

## NimbusPlacement

| campo | label | tipo |
|---|---|---|
| `placement_id` | optional | string |

## NoMoreSearchResults

| campo | label | tipo |
|---|---|---|
| `can_filter_expand` | optional | bool |
| `promo` | optional | message `PromoBlock` |

## NotificationChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `group_id` | optional | string |
| `name` | optional | string |
| `description` | optional | string |
| `default_settings` | optional | message `NotificationChannelSettings` |

## NotificationChannelGroup

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |

## NotificationChannelSettings

| campo | label | tipo |
|---|---|---|
| `importance` | optional | enum `CloudPushImportance` |
| `sound_enabled` | optional | bool |
| `vibration_enabled` | optional | bool |
| `badge_enabled` | optional | bool |

## NotificationChannelStatus

| campo | label | tipo |
|---|---|---|
| `channel_id` | optional | string |
| `current_settings` | optional | message `NotificationChannelSettings` |

## NotificationSetting

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `NotificationSettingsType` |
| `send_email` | optional | bool |
| `send_cloud_push` | optional | bool |
| `send_inapp` | optional | bool |
| `send_web_cloud_push` | optional | bool |
| `email_approved` | optional | bool |
| `description` | optional | string |
| `commshub_category` | optional | string |
| `category` | optional | string |
| `send_sms` | optional | bool |
| `send_email_address` | optional | string |
| `stats_id` | optional | int32 |

## Object

| campo | label | tipo |
|---|---|---|
| `object_type` | required | enum `ObjectType` |
| `value` | optional | bytes |

## ObservabilityConfig

| campo | label | tipo |
|---|---|---|
| `session_is_instrumented` | optional | bool |
| `custom_mapi_sampling_rates` | repeated | message `CustomTracesSamplingRate` |
| `custom_bapi_sampling_rates` | repeated | message `CustomTracesSamplingRate` |

## OfferwallStats

| campo | label | tipo |
|---|---|---|
| `source_screen` | optional | enum `ClientSource` |

## OnboardingPage

| campo | label | tipo |
|---|---|---|
| `promo` | optional | message `PromoBlock` |
| `can_skip` | optional | bool |
| `external_providers` | repeated | message `ExternalProvider` |
| `permission_type` | optional | enum `PermissionType` |
| `verification_method` | optional | message `UserVerificationMethodStatus` |
| `verification_methods` | repeated | message `UserVerificationMethodStatus` |
| `type` | optional | enum `OnboardingPageType` |
| `page_id` | optional | string |
| `hide_after` | optional | int32 |
| `permission_types` | repeated | enum `PermissionType` |
| `promos` | repeated | message `PromoBlock` |
| `user_fields` | repeated | enum `UserField` |
| `spp_promo` | optional | message `ClientSppPromo` |

## OnboardingPageStats

| campo | label | tipo |
|---|---|---|
| `page_id` | optional | string |
| `event` | optional | enum `CommonStatsEventType` |

## OpenChatAction

| campo | label | tipo |
|---|---|---|
| `chat_id` | optional | string |
| `button_text` | optional | string |
| `message` | optional | string |

## OrderRecap

| campo | label | tipo |
|---|---|---|
| `price` | optional | string |
| `display_price` | optional | string |
| `is_billing_email_required` | optional | bool |
| `tnc` | optional | string |
| `title` | optional | string |
| `service_action` | optional | string |
| `is_auto_topup_available` | optional | bool |
| `auto_top_up_default_state` | optional | bool |
| `auto_top_up_text` | optional | string |
| `stored_detail` | optional | string |
| `is_gift_signature_required` | optional | bool |
| `is_gift_receiver_email_required` | optional | bool |
| `methods` | repeated | message `CallToAction` |
| `subtitle` | optional | string |
| `show_collapsed` | optional | bool |
| `is_billing_email_non_mandatory` | optional | bool |

## OverlayStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `section_id` | optional | string |
| `total_count` | optional | int32 |

## OwnProfileLayoutElement

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `OwnProfileElementType` |
| `reference` | optional | int32 |
| `tooltip` | optional | message `Tooltip` |
| `promo_blocks` | repeated | message `PromoBlock` |
| `product_type` | optional | enum `PaymentProductType` |
| `is_selected` | optional | bool |

## OwnProfileSettings

| campo | label | tipo |
|---|---|---|
| `layout_elements` | repeated | message `OwnProfileLayoutElement` |
| `profile_tabs` | repeated | message `OwnProfileTab` |
| `default_profile_tab_type` | optional | enum `OwnProfileTabType` |

## OwnProfileTab

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `OwnProfileTabType` |
| `name` | optional | string |
| `is_new` | optional | bool |
| `banners` | repeated | message `PromoBlock` |

## OwnProfileTabStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `tab_type` | optional | enum `OwnProfileTabType` |

## PNBPromoBannerStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `banner_id` | optional | string |

## PaidSubscriptionFeature

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `explanation` | optional | string |
| `available_for` | repeated | enum `PaymentProductType` |
| `badge_type` | optional | enum `NotificationBadgeType` |
| `image` | optional | message `ApplicationFeaturePicture` |

## PayPalParams

| campo | label | tipo |
|---|---|---|
| `client_id` | optional | string |
| `currency` | optional | string |
| `locale` | optional | string |
| `vault` | optional | bool |

## PaymentProviderBank

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |

## PaymentProviderProduct

| campo | label | tipo |
|---|---|---|
| `provider` | required | enum `PaymentProviderType` |
| `display_price` | required | string |
| `external_id` | optional | string |
| `display_name` | optional | string |
| `is_top_up_possible` | optional | bool |
| `top_up_default_state` | optional | bool |
| `provider_id` | optional | int32 |
| `description` | optional | string |
| `product_image_url` | optional | string |
| `screen_mode` | optional | enum `ProductScreenMode` |
| `price_per_unit` | optional | string |
| `unit_name` | optional | string |
| `color` | optional | int32 |
| `discount` | optional | string |
| `previous_display_name` | optional | string |
| `unsubscribe_instructions` | optional | string |
| `saved_payment_text` | optional | string |
| `badge` | optional | enum `ProductBadge` |
| `priority` | optional | int32 |
| `is_hidden` | optional | bool |
| `service_action` | optional | message `CallToAction` |
| `auto_buy` | optional | bool |
| `previous_display_price` | optional | string |
| `formatted_price_text` | optional | string |
| `price_token` | optional | string |
| `rewarded_video_config_id` | optional | string |
| `show_disclaimer` | optional | bool |
| `short_tnc` | optional | string |
| `multiplier_badge` | optional | string |
| `promo_campaign_id` | optional | string |
| `full_period_price` | optional | string |
| `is_one_off_purchase` | optional | bool |
| `rewarded_video_config` | optional | message `RewardedVideoConfig` |
| `recurring_overlay_title` | optional | string |
| `recurring_overlay_icon` | optional | string |
| `stretch_single_product` | optional | bool |
| `upgrade_display_price` | optional | string |
| `service_actions` | repeated | message `CallToAction` |
| `order_recap` | optional | message `OrderRecap` |
| `confirmation_overlay` | optional | message `PromoBlock` |
| `promo_product_request` | optional | message `ProductRequest` |
| `auto_top_up_text` | optional | string |
| `auto_top_up_badge` | optional | string |
| `external_product_id` | optional | string |
| `a11y_price_per_unit` | optional | string |
| `a11y_display_price` | optional | string |
| `ucb_recap` | optional | message `OrderRecap` |
| `ucb_hint` | optional | string |
| `a11y_display_name` | optional | string |
| `ui` | repeated | message `UIElement` |

## PaymentSettings

| campo | label | tipo |
|---|---|---|
| `credit_balance` | required | string |
| `auto_topup` | required | bool |
| `has_stored` | required | bool |
| `stored_name` | optional | string |
| `stored_description` | optional | string |
| `has_spp` | required | bool |
| `settings_description` | optional | string |
| `stored_id` | optional | string |
| `promo_credits` | optional | string |
| `promo_has_auto_topup` | optional | string |
| `promo_no_stored_card` | optional | string |
| `credits_terms` | optional | string |
| `promo_has_no_auto_topup` | optional | string |
| `subscription_info` | optional | string |
| `promo_switch_has_auto_topup` | optional | string |
| `promo_switch_has_no_auto_topup` | optional | string |
| `is_spp_cancelable` | optional | bool |
| `spp_unsubscribe` | optional | message `UnsubscribeInfo` |
| `has_paid_vip_subscription` | optional | bool |
| `is_paid_vip_cancelable` | optional | bool |
| `paid_vip_subscription_info` | optional | string |
| `subscriptions` | repeated | message `SubscriptionInfo` |
| `msisdn` | optional | string |
| `stored_provider_image` | optional | string |
| `stored_tax_id_title` | optional | string |
| `stored_tax_id` | optional | string |
| `menu_title` | optional | string |
| `provider_type` | optional | enum `PaymentProviderType` |

## PaymentWizardRedirectItem

| campo | label | tipo |
|---|---|---|
| `operator_id` | optional | int32 |
| `name` | optional | string |
| `image_url` | optional | string |
| `redirect_url` | optional | string |

## PaywallEntryPoint

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `client_source` | optional | enum `ClientSource` |
| `identifier` | optional | string |
| `tabs` | repeated | message `PaywallTab` |

## PaywallInteractionStats

| campo | label | tipo |
|---|---|---|
| `result` | optional | enum `CommonStatsEventType` |
| `start_ts` | optional | int64 |
| `finish_ts` | optional | int64 |
| `product_type` | optional | enum `PaymentProductType` |
| `view_mode` | optional | enum `ProductListViewMode` |
| `identifier` | optional | string |
| `client_source` | optional | enum `ClientSource` |
| `comms_campaign_id` | optional | string |
| `comms_message_id` | optional | string |

## PaywallSectionCard

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `caption` | optional | string |
| `badge` | optional | string |
| `a11y_text` | optional | string |
| `a11y_hint` | optional | string |

## PaywallSectionFeatureElement

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `icon_id` | optional | string |
| `a11y_text` | optional | string |

## PaywallSectionFeatureGroup

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `elements` | repeated | message `PaywallSectionFeatureElement` |
| `a11y_text` | optional | string |

## PaywallSectionFeatureList

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `groups` | repeated | message `PaywallSectionFeatureGroup` |
| `a11y_text` | optional | string |
| `actions` | repeated | message `CallToAction` |

## PaywallTab

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |
| `is_selected` | optional | bool |
| `promo_blocks` | repeated | message `PromoBlock` |

## PermissionAcceptanceStats

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `PermissionType` |
| `allowed` | required | bool |
| `can_be_changed` | optional | bool |
| `reset` | optional | bool |

## Person

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `name` | required | string |
| `gender` | required | enum `SexType` |
| `age` | required | int32 |
| `dob` | required | string |
| `wish` | required | string |
| `location` | required | int32 |
| `preview_image_id` | required | string |
| `number_of_photos` | required | int32 |
| `personal_album_id` | required | string |
| `deleted` | required | bool |
| `pending` | required | bool |
| `visible` | required | bool |
| `friend` | required | bool |
| `favourite` | required | bool |
| `blocked` | required | bool |
| `profile_visited` | required | bool |
| `verified_user` | optional | bool |
| `match` | optional | bool |
| `has_mobile_app` | optional | bool |
| `popularity_level` | optional | enum `PopularityLevel` |
| `has_spp` | optional | bool |
| `has_paid_vip` | optional | bool |
| `has_riseup` | optional | bool |
| `last_riseup_time_message` | optional | string |
| `popularity_pnb_place` | optional | int32 |
| `popularity_visitors_today` | optional | int32 |
| `popularity_visitors_month` | optional | int32 |

## PersonNotice

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `PersonNoticeType` |
| `folder` | optional | enum `FolderTypes` |
| `display_value` | optional | string |
| `int_value` | optional | int32 |
| `total_display_value` | optional | string |
| `filter_display_values` | repeated | message `FilterDisplayValue` |
| `attention_level` | optional | enum `PersonNoticeAttentionLevel` |
| `sync_trigger_id` | optional | string |

## PersonProfile

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `profile_image_id` | optional | string |
| `album_ids` | repeated | string |
| `percentage_complete` | required | int32 |
| `their_vote_on_you` | required | enum `VoteResultType` |
| `vote_result` | required | enum `VoteResultType` |
| `allow_edit_gender` | optional | bool |
| `large_image_id` | optional | string |
| `voting_enabled` | optional | bool |
| `email` | optional | string |
| `account_confirmed` | optional | bool |
| `phone` | optional | string |
| `show_common_interests` | optional | bool |
| `interests` | repeated | message `Interest` |
| `interests_message` | optional | string |
| `add_to_favourites_allowed` | optional | bool |
| `chat_allowed` | optional | bool |
| `common_interest_message` | optional | string |
| `verified_information` | optional | message `ClientUserVerifiedGet` |
| `allow_edit_dob` | optional | bool |
| `things_in_common_title` | optional | string |
| `things_in_common` | optional | int32 |
| `interests_in_common` | optional | int32 |
| `friends_in_common` | optional | int32 |
| `is_match` | optional | int32 |
| `city` | optional | string |
| `country` | optional | string |
| `facebook_friends` | repeated | message `ClientFacebookFriend` |
| `credits_rewards` | optional | message `CreditsRewards` |
| `match_message` | optional | string |
| `age_message` | optional | string |
| `social_networks` | repeated | message `SocialNetworkInfo` |
| `profile_score` | optional | message `ProfileScore` |
| `allow_edit_name` | optional | bool |
| `personal_information_source` | optional | message `ExternalProvider` |
| `spoken_language` | repeated | message `Language` |
| `profile_field` | repeated | message `ProfileField` |
| `bumped_into` | optional | message `BumpedInto` |
| `hottest_friends` | repeated | message `Person` |
| `secret_comment_count` | optional | int32 |
| `allow_share` | optional | bool |
| `vote_hint` | optional | string |
| `show_referral_code_request` | optional | bool |
| `bumped_into_places` | repeated | message `BumpedInto` |
| `allow_smile` | optional | bool |
| `secret_comment_preview` | repeated | message `SecretComment` |
| `is_secret_comments_enabled` | optional | bool |
| `video_count` | optional | int32 |
| `received_gifts` | optional | message `ReceivedGifts` |
| `places_in_common_total` | optional | int32 |
| `is_inapp_promo_partner` | optional | bool |
| `allow_send_gift` | optional | bool |
| `promo_banner` | optional | message `PromoBlock` |
| `location` | optional | message `GeoLocation` |
| `experimental_external_interests` | repeated | message `ExperimentalExternalInterest` |
| `experimental_university_name` | optional | string |

## PersonStatus

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `date_modified` | optional | int64 |
| `online` | required | enum `OnlineStatus` |
| `last_active` | required | int32 |
| `distance` | optional | int32 |
| `on_site` | optional | bool |
| `distance_long` | optional | string |
| `distance_short` | optional | string |
| `active_long` | optional | string |
| `riseup` | optional | bool |
| `is_hot` | optional | bool |
| `is_newbie` | optional | bool |
| `longitude` | optional | double |
| `latitude` | optional | double |
| `location_known` | optional | bool |

## PhoneVerificationParameters

| campo | label | tipo |
|---|---|---|
| `allow_intercept_sms` | optional | bool |
| `explicit_cancel` | optional | bool |
| `default_country_id` | optional | int32 |

## PhonebookContact

| campo | label | tipo |
|---|---|---|
| `name` | required | string |
| `contacts` | repeated | message `PhonebookContactDetail` |
| `phonebook_id` | optional | string |
| `photo_url` | optional | string |
| `checked` | optional | bool |
| `disabled` | optional | bool |
| `user_id` | optional | string |
| `description` | optional | string |
| `gender` | optional | enum `SexType` |

## PhonebookContactDetail

| campo | label | tipo |
|---|---|---|
| `contact` | required | string |
| `type` | required | enum `PhonebookContactType` |
| `can_receive_sms` | optional | bool |

## PhonebookContactlist

| campo | label | tipo |
|---|---|---|
| `contact` | repeated | message `PhonebookContact` |
| `own_phone_number` | optional | string |
| `number_check_required` | optional | bool |
| `own_number_needed` | optional | bool |
| `header_text` | optional | string |
| `required_contact_count` | optional | int32 |
| `legal_info` | optional | string |
| `client_should_send_sms` | optional | bool |
| `sms_already_sent` | optional | bool |
| `sms_content_text` | optional | string |
| `view` | optional | enum `ContactListView` |

## PhonecallVerificationStats

| campo | label | tipo |
|---|---|---|
| `calling_number` | optional | string |

## Photo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `preview_url` | optional | string |
| `large_url` | optional | string |
| `large_photo_size` | optional | message `PhotoSize` |
| `face_top_left` | optional | message `Point` |
| `face_bottom_right` | optional | message `Point` |
| `can_set_as_profile_photo` | optional | bool |
| `is_photo_of_me` | optional | bool |
| `is_profile_photo` | optional | bool |
| `square_face_url` | optional | string |
| `video` | optional | message `EmbeddedVideo` |
| `external_provider_source` | optional | enum `ExternalProviderType` |
| `restriction_feature` | optional | enum `FeatureType` |
| `is_pending_moderation` | optional | bool |
| `is_removed_by_moderation` | optional | bool |
| `is_new` | optional | bool |
| `is_checked` | optional | bool |
| `is_already_imported` | optional | bool |
| `badge_type` | optional | enum `NotificationBadgeType` |
| `badge_text` | optional | string |
| `preview_url_expiration_ts` | optional | int64 |
| `large_url_expiration_ts` | optional | int64 |
| `photo_coaching` | optional | message `PhotoCoaching` |
| `created_ts` | optional | int64 |
| `format` | optional | enum `ImageFormat` |
| `caption` | optional | string |
| `sample_face_type` | optional | enum `SampleFaceType` |
| `video_expiration_ts` | optional | int64 |
| `can_be_unprivate` | optional | bool |
| `clip_metadata` | optional | message `ClipMetadata` |
| `show_tip_badge` | optional | bool |

## PhotoCoaching

| campo | label | tipo |
|---|---|---|
| `stars` | optional | int32 |
| `status` | optional | enum `PhotoCoachingStatus` |
| `explanation` | optional | message `PromoBlock` |

## PhotoImportProgress

| campo | label | tipo |
|---|---|---|
| `albums` | repeated | message `Album` |
| `success_message` | optional | string |

## PhotoImportResult

| campo | label | tipo |
|---|---|---|
| `album` | optional | message `Album` |

## PhotoInsights

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `photo_scores` | repeated | message `PhotoScore` |
| `photo_scores_accessibility_description` | optional | string |

## PhotoNotificationInfo

| campo | label | tipo |
|---|---|---|
| `import_progress` | optional | message `ExternalProviderImportProgress` |
| `last_device_photos_check_ts` | optional | int64 |

## PhotoRequest

| campo | label | tipo |
|---|---|---|
| `return_preview_url` | optional | bool |
| `return_large_url` | optional | bool |

## PhotoScore

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `score` | optional | message `GoalProgress` |
| `status` | optional | enum `PhotoScoreStatus` |

## PhotoSize

| campo | label | tipo |
|---|---|---|
| `width` | optional | int32 |
| `height` | optional | int32 |

## PhotoSizeConfig

| campo | label | tipo |
|---|---|---|
| `inapp_notification_photo_size` | optional | message `PhotoSize` |
| `gift_thumb_photo_size` | optional | message `PhotoSize` |
| `gift_large_photo_size` | optional | message `PhotoSize` |
| `chat_preview_photo_size` | optional | message `PhotoSize` |
| `chat_large_photo_size` | optional | message `PhotoSize` |

## PhotoSizeSpec

| campo | label | tipo |
|---|---|---|
| `preview_photo_size` | optional | message `PhotoSize` |
| `large_photo_size` | optional | message `PhotoSize` |
| `square_face_photo_size` | optional | message `PhotoSize` |

## PhotoSticker

| campo | label | tipo |
|---|---|---|
| `sticker_id` | optional | string |
| `picture` | optional | message `ApplicationFeaturePicture` |
| `categories` | repeated | string |
| `keywords` | repeated | string |
| `scale` | optional | float |
| `rotation` | optional | float |
| `position` | optional | message `FloatPoint` |
| `aspect_ratio` | optional | float |

## PhotoStickersPlacement

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `stickers` | repeated | message `PhotoSticker` |

## PhotoTip

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `emoji` | optional | string |
| `text` | optional | string |
| `icon_url` | optional | string |
| `hp_element_id` | optional | int32 |

## PhotoUploadSettings

| campo | label | tipo |
|---|---|---|
| `min_photo_size` | optional | message `PhotoSize` |
| `max_size_fast` | optional | message `PhotoSize` |
| `max_size_slow` | optional | message `PhotoSize` |
| `quality_level_fast` | optional | int32 |
| `quality_level_slow` | optional | int32 |

## PhotoUploadStats

| campo | label | tipo |
|---|---|---|
| `result` | optional | enum `PhotoUploadResult` |
| `connection_type` | optional | enum `NetworkConnectionType` |
| `endpoint_type` | optional | enum `ExternalEndpointType` |
| `photo_id` | optional | string |
| `media_type` | optional | enum `MultimediaFormat` |
| `image_format` | optional | enum `ImageFormat` |
| `original_resolution` | optional | message `PhotoSize` |
| `uploaded_resulution` | optional | message `PhotoSize` |
| `original_size` | optional | int64 |
| `uploaded_size` | optional | int64 |
| `upload_time_ms` | optional | int32 |
| `http_code` | optional | int32 |
| `error_code` | optional | int32 |
| `duration_ms` | optional | int64 |
| `context` | optional | enum `ClientSource` |

## PhotoVerificationReject

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `PhotoVerificationRejectType` |
| `description` | optional | string |

## PhotoVerificationStatus

| campo | label | tipo |
|---|---|---|
| `challenge` | optional | message `PromoBlock` |
| `error` | optional | message `PromoBlock` |
| `error_reasons` | repeated | string |
| `induction` | repeated | message `PromoBlock` |
| `reject_reasons` | repeated | message `PhotoVerificationReject` |
| `position` | optional | int32 |

## PhotosQuality

| campo | label | tipo |
|---|---|---|
| `good_photos` | repeated | message `Photo` |
| `bad_photos` | repeated | message `Photo` |

## PinCode

| campo | label | tipo |
|---|---|---|
| `email` | optional | string |
| `pin` | optional | string |

## Ping

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `session_id` | optional | string |

## PlaidInstitution

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `url` | optional | string |
| `logo` | optional | string |

## PlaidParams

| campo | label | tipo |
|---|---|---|
| `link_token` | optional | string |
| `payee_name` | optional | string |
| `bacs_account` | optional | string |
| `bacs_sort_code` | optional | string |
| `reference` | optional | string |
| `account_provider_name` | optional | string |
| `amount` | optional | string |

## PlansFlowIds

| campo | label | tipo |
|---|---|---|
| `update_name` | optional | string |
| `update_description` | optional | string |
| `update_appointment_location` | optional | string |
| `update_appointment_time` | optional | string |
| `update_group_size` | optional | string |

## PluralForm

| campo | label | tipo |
|---|---|---|
| `category` | optional | enum `PluralCategory` |
| `text` | optional | string |

## Point

| campo | label | tipo |
|---|---|---|
| `x` | optional | int32 |
| `y` | optional | int32 |

## Poll

| campo | label | tipo |
|---|---|---|
| `poll_id` | optional | string |
| `conversation_id` | optional | string |
| `hive_id` | optional | string |
| `question` | optional | string |
| `answers` | repeated | message `PollAnswer` |
| `my_answer_ids` | repeated | int64 |

## PollAnswer

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `answer` | optional | string |
| `votes_number` | optional | int32 |

## PollsSettings

| campo | label | tipo |
|---|---|---|
| `required_answers_count` | optional | int32 |
| `max_answers_count` | optional | int32 |
| `max_question_length` | optional | int32 |
| `max_answer_length` | optional | int32 |

## PopularityDay

| campo | label | tipo |
|---|---|---|
| `date` | optional | int64 |
| `value` | optional | int32 |
| `level` | optional | enum `PopularityLevel` |
| `popularity_lines` | repeated | string |
| `received_activity` | repeated | message `ReceivedActivity` |

## PopularityPage

| campo | label | tipo |
|---|---|---|
| `promos` | repeated | message `ApplicationFeature` |
| `days` | repeated | message `PopularityDay` |
| `footer` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |
| `sections` | repeated | message `PopularityPageSection` |
| `combined_payment_config` | optional | message `ProductPaymentConfig` |

## PopularityPageSection

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `layout` | optional | enum `PopularityPageLayout` |
| `promo_blocks` | repeated | message `PromoBlock` |

## ProbabilityThreshold

| campo | label | tipo |
|---|---|---|
| `output_index` | optional | int32 |
| `class_type` | optional | enum `MlModelOutputClassType` |
| `threshold` | optional | float |

## Product

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `name` | optional | string |
| `description` | optional | string |
| `providers` | repeated | message `PaymentProviderProduct` |
| `price_per_unit` | optional | string |
| `unit_name` | optional | string |
| `cost` | optional | string |
| `image` | optional | string |
| `badge_text` | optional | string |
| `options` | repeated | enum `ProductOption` |
| `value` | optional | int32 |
| `section_card` | optional | message `PaywallSectionCard` |
| `interstitial_card` | optional | message `PaywallSectionCard` |
| `apple_order_recap` | optional | message `OrderRecap` |
| `payment_provider_selector` | optional | message `OrderRecap` |

## ProductListFailure

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `failure_type` | optional | enum `ProductListFailureType` |
| `retry_in_sec` | optional | int32 |

## ProductPaymentConfig

| campo | label | tipo |
|---|---|---|
| `product` | optional | enum `PaymentProductType` |
| `action` | optional | enum `ActionType` |
| `cost` | optional | int32 |
| `cost_text` | optional | string |
| `cost_required` | optional | bool |
| `terms_required` | optional | bool |
| `offer_auto_topup` | optional | bool |
| `promo_campaign_id` | optional | string |
| `offer_id` | optional | string |
| `amount` | optional | int32 |

## ProductRequest

| campo | label | tipo |
|---|---|---|
| `feature` | optional | enum `FeatureType` (default 0) |
| `providers` | repeated | enum `PaymentProviderType` |
| `address_book_count` | optional | int32 |
| `google_advertising_id` | optional | string |
| `google_advertising_limited_ad_tracking` | optional | bool |
| `context` | optional | enum `ClientSource` |
| `connectivity_type` | optional | enum `ConnectivityType` |
| `user_id` | optional | string |
| `chat_initial_screen_type` | optional | enum `ChatBlockId` |
| `product_type` | optional | enum `PaymentProductType` |
| `credits_for_product` | optional | enum `PaymentProductType` |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `encrypted_user_id` | optional | string |
| `request_mode` | optional | enum `ProductRequestMode` (default 0) |
| `promo_campaign_id` | optional | string |
| `external_id` | optional | string |
| `external_id_source` | optional | enum `PaymentProviderType` |
| `token` | optional | string |
| `cached_instant_paywall_identifier` | optional | string |
| `unique_flow_id` | optional | string |
| `ignore_stored_details` | optional | bool |
| `view_mode` | optional | enum `ProductListViewMode` |
| `available_tabs` | repeated | enum `PaymentProductType` |
| `referrer_type` | optional | enum `ReferrerType` |
| `price_token` | optional | string |
| `experimental_is_for_instant_wizard` | optional | bool |

## ProductSubscription

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `activation_status` | optional | enum `ProductActivationStatus` |
| `name` | optional | string |
| `status_label` | optional | string |
| `promo_text` | optional | string |
| `expiration_timestamp` | optional | int64 |

## ProductTerms

| campo | label | tipo |
|---|---|---|
| `uid` | required | message `ProviderProductId` |
| `terms` | required | string |
| `unique_flow_id` | optional | string |

## ProfileField

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `type` | optional | enum `ProfileOptionType` (default 0) |
| `name` | optional | string |
| `display_value` | required | string |
| `required_action` | optional | enum `ActionType` |
| `value` | optional | string |
| `other_display_value` | optional | string |
| `icon_url` | optional | string |
| `hp_element` | optional | int32 |
| `value_list` | repeated | message `FieldValue` |
| `is_featured` | optional | bool |
| `section_type` | optional | enum `UserSectionType` |
| `background_color` | optional | int32 |
| `is_best_bet` | optional | bool |
| `lifestyle_badge_type` | optional | enum `LifestyleBadgeType` |
| `multimedia` | repeated | message `Multimedia` |
| `is_matched` | optional | bool |
| `is_weekly_question` | optional | bool |
| `explanation` | optional | string |
| `photo_id` | optional | string |

## ProfileFieldImportData

| campo | label | tipo |
|---|---|---|
| `profile_fields` | repeated | message `ProfileField` |

## ProfileInsights

| campo | label | tipo |
|---|---|---|
| `promo_blocks` | repeated | message `PromoBlock` |
| `photo_insights` | optional | message `PhotoInsights` |
| `dynamic_tips` | repeated | message `PromoBlock` |
| `static_tips` | repeated | message `PromoBlock` |

## ProfileLongViewStats

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `milliseconds_spent` | optional | int32 |
| `visiting_source` | optional | enum `ClientSource` |
| `stat_user_source` | optional | enum `StatUserSource` |
| `stat_user_view` | optional | enum `StatUserView` |

## ProfileQualityWalkthroughImage

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `step` | optional | enum `ProfileQualityWalkthroughStep` |

## ProfileQualityWalkthroughStepInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ProfileQualityWalkthroughStep` |
| `profile_percent` | optional | int32 |
| `mandatory` | optional | bool |

## ProfileScore

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `promo_block` | optional | message `PromoBlock` |
| `award_images` | repeated | string |
| `sharing_providers` | repeated | message `SocialSharingProvider` |
| `title` | optional | string |
| `description` | optional | string |
| `score` | optional | int32 |
| `additional_promos` | repeated | message `PromoBlock` |

## ProfileSummary

| campo | label | tipo |
|---|---|---|
| `primary_text` | optional | string |
| `secondary_text` | optional | string |

## ProfileVideoPlaybackSettings

| campo | label | tipo |
|---|---|---|
| `frame_on_fullscreen` | optional | bool |

## ProfileVisitingSource

| campo | label | tipo |
|---|---|---|
| `person_id` | required | string |
| `source_folder` | optional | enum `FolderTypes` |
| `section_id` | optional | string |
| `visiting_source` | optional | enum `ClientSource` |
| `notification_type` | optional | string |
| `prefetched` | optional | bool |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `is_accidental` | optional | bool |
| `stat_user_source` | optional | enum `StatUserSource` |
| `stat_user_view` | optional | enum `StatUserView` |

## ProgressStep

| campo | label | tipo |
|---|---|---|
| `state` | optional | enum `ProgressStepState` |
| `order_number` | optional | int32 |
| `text` | optional | string |
| `start_ts` | optional | int64 |
| `end_ts` | optional | int64 |

## PromoBannerStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `context` | optional | enum `ClientSource` |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `promo_block_position` | optional | enum `PromoBlockPosition` |
| `unique_id` | optional | string |
| `variant_id` | optional | string |
| `promo_id` | optional | string |
| `chat_instance_id` | optional | string |
| `video_stats` | optional | message `VideoStats` |
| `cta_id` | optional | string |
| `comms_campaign_id` | optional | string |
| `comms_message_id` | optional | string |
| `srv_screen_name` | optional | string |
| `stats_variation_id` | optional | int64 |

## PromoBlock

| campo | label | tipo |
|---|---|---|
| `image_id` | repeated | string |
| `mssg` | optional | string |
| `action` | optional | string |
| `id` | optional | string |
| `header` | optional | string |
| `cancel_text` | optional | string |
| `ok_action` | optional | enum `ActionType` |
| `other_text` | optional | string |
| `other_action` | optional | enum `ActionType` |
| `pictures` | repeated | message `ApplicationFeaturePicture` |
| `ok_payment_product_type` | optional | enum `PaymentProductType` |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `promo_block_position` | optional | enum `PromoBlockPosition` (default 0) |
| `action_provider_type` | optional | enum `ExternalProviderType` |
| `goal_progress` | optional | message `GoalProgress` |
| `counter` | optional | int32 |
| `url` | optional | string |
| `credits_cost` | optional | string |
| `redirect_page` | optional | message `RedirectPage` |
| `terms_required` | optional | bool |
| `show_stats_required` | optional | bool |
| `unique_id` | optional | string |
| `payment_amount` | optional | int32 |
| `buttons` | repeated | message `CallToAction` |
| `stats_required` | repeated | enum `CommonStatsEventType` |
| `screen_header` | optional | string |
| `accent_color` | optional | int32 |
| `stats_tags` | optional | string |
| `offer_auto_topup` | optional | bool |
| `received_activity` | repeated | message `ReceivedActivity` |
| `extra_texts` | repeated | message `PromoBlockText` |
| `context` | optional | enum `ClientSource` |
| `place_after_user` | optional | string |
| `sort_timestamp` | optional | int32 |
| `gifts` | optional | message `GiftProductList` |
| `stickers` | repeated | message `Sticker` |
| `id_list` | repeated | string |
| `variant_id` | optional | string |
| `timer` | optional | int32 |
| `game_mode` | optional | enum `GameMode` |
| `one_time_purchase` | optional | bool |
| `custom_payment_config` | optional | message `ProductPaymentConfig` |
| `albums` | repeated | message `Album` |
| `actions_changing_visibility` | repeated | enum `ActionType` |
| `delay` | optional | int32 |
| `expiry_timestamp` | optional | int64 |
| `stats_variation_id` | optional | int64 |
| `tiw_ideas` | optional | message `TiwIdeas` |
| `range` | optional | message `Range` |
| `active_since_ts` | optional | int64 |
| `disable_gradient` | optional | bool |
| `sort_key` | optional | string |
| `flow_id` | optional | string |
| `product_uid` | optional | string |
| `promo_campaign_id` | optional | string |
| `tag` | optional | string |
| `interests` | repeated | message `Interest` |
| `survey` | optional | message `Survey` |
| `chat_triggers` | repeated | message `ChatTrigger` |
| `unread_events_indicator` | optional | message `UnreadEventsIndicator` |
| `chat_message_id` | optional | string |
| `date_night_dates` | optional | message `DateNightDates` |
| `is_user_online` | optional | bool |
| `user` | optional | message `User` |
| `search_settings` | optional | message `ClientSearchSettings` |
| `users` | repeated | message `User` |
| `price_token` | optional | string |
| `stats_promo_id` | optional | int64 |
| `srv_screen_name` | optional | int64 |
| `ui` | repeated | message `UIElement` |
| `product_list` | optional | message `FeatureProductList` |
| `order_recap` | optional | message `OrderRecap` |
| `debug_info` | optional | string |
| `source_info` | optional | string |

## PromoBlockRequestParams

| campo | label | tipo |
|---|---|---|
| `position` | optional | enum `PromoBlockPosition` |
| `count` | optional | int32 |
| `shown_promo_blocks` | repeated | enum `PromoBlockType` |
| `exclude_promo_blocks` | repeated | enum `PromoBlockType` |

## PromoBlockResponseParams

| campo | label | tipo |
|---|---|---|
| `position` | optional | enum `PromoBlockPosition` |
| `reset_shown_promo_blocks` | optional | bool |

## PromoBlockText

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `PromoBlockTextType` |
| `text` | optional | string |
| `reference` | optional | string |
| `a11y_text` | optional | string |

## PromoRotationConfig

| campo | label | tipo |
|---|---|---|
| `auto_rotation_enabled` | optional | bool |
| `auto_rotation_delay_ms` | optional | int32 |

## PromotedVideoStats

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `action` | optional | enum `VideoStatsAction` |
| `context` | optional | enum `ClientSource` |
| `provider_type` | optional | enum `PromoVideoProviderType` |

## PromotionalUserSearchSettings

| campo | label | tipo |
|---|---|---|
| `gender` | repeated | enum `SexType` |
| `age` | optional | message `SliderValue` |
| `location_id` | optional | int32 |
| `location_name` | optional | string |
| `filter_url` | optional | string |
| `page` | optional | int32 |

## ProviderName

| campo | label | tipo |
|---|---|---|
| `provider` | required | enum `PaymentProviderType` |
| `provider_name` | required | string |
| `description` | optional | string |
| `description2` | optional | string |
| `default_product_uid` | optional | string |
| `description_3` | optional | string |
| `show_disclaimer` | optional | bool |
| `show_top_up` | optional | bool |
| `provider_id` | optional | int32 |
| `support_link` | optional | string |
| `image` | optional | string |
| `image_inactive` | optional | string |
| `integration` | optional | message `ExternalProviderIntegration` |
| `service_action` | optional | string |
| `promo` | optional | message `PromoBlock` |
| `tnc_expanded` | optional | bool |
| `start_transaction_to_display_wizard` | optional | bool |
| `accent_color` | optional | int32 |
| `short_tnc` | optional | string |
| `prefilled_billing_info` | optional | message `BillingInfo` |
| `priority` | optional | int32 |
| `is_billing_email_required` | optional | bool |
| `supported_networks` | repeated | string |
| `supported_auth_methods` | repeated | string |

## ProviderProductId

| campo | label | tipo |
|---|---|---|
| `product_uid` | required | string |
| `provider` | required | enum `PaymentProviderType` |
| `provider_id` | optional | int32 |

## PurchaseError

| campo | label | tipo |
|---|---|---|
| `product_id` | optional | string |
| `offer_id` | optional | string |
| `payment_provider` | optional | enum `PaymentProviderType` |
| `error_type` | optional | enum `PurchaseErrorType` |
| `error_code` | optional | string |
| `error_message` | optional | string |

## PurchaseReceipt

| campo | label | tipo |
|---|---|---|
| `payment_success` | required | bool |
| `transaction_identifier` | required | string |
| `receipt_data` | optional | bytes |
| `error_code` | optional | int32 |
| `provider` | optional | enum `PaymentProviderType` |
| `product_uid` | optional | string |
| `photo_id` | optional | string |
| `receipt_signature` | optional | bytes |
| `provider_id` | optional | int32 |
| `connectivity_type` | optional | enum `ConnectivityType` |
| `environment` | optional | enum `PaymentEnvironment` |
| `error_message` | optional | string |
| `store_transaction_id` | optional | string |
| `operator_id` | optional | int32 |
| `cancellation_reason` | optional | enum `PurchaseCancellationReason` |
| `unique_flow_id` | optional | string |
| `payment_method_nonce` | optional | string |
| `device_data` | optional | string |
| `billing_email` | optional | string |
| `enable_auto_top_up` | optional | bool |
| `debug_logs` | repeated | message `DebugLog` |
| `gift_signature` | optional | string |
| `gift_receiver_email` | optional | string |
| `storekit_version` | optional | string |

## PurchaseTransaction

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `provider` | required | enum `PaymentProviderType` |
| `transaction_id` | required | string |
| `price` | required | string |
| `currency` | required | string |
| `provider_product_uid` | optional | string |
| `provider_account` | optional | string |
| `provider_key` | optional | string |
| `processing_message` | optional | string |
| `redirect_url` | optional | string |
| `provider_id` | optional | int32 |
| `quick_data_entry` | repeated | enum `QuickPaymentDataEntryMethod` |
| `is_carrier_billing` | optional | bool |
| `success_url` | optional | string |
| `error_url` | optional | string |
| `result_url` | optional | string |
| `is_one_step` | optional | bool |
| `fortumo_product_name` | optional | string |
| `fortumo_service_amount` | optional | string |
| `fortumo_tc_id` | optional | string |
| `language_code` | optional | string |
| `hp_external_id` | optional | string |
| `threatmetrix_url` | optional | string |
| `signature` | optional | string |
| `country_code` | optional | string |
| `provider_customer_id` | optional | string |
| `msisdn` | optional | string |
| `mcc` | optional | string |
| `mnc` | optional | string |
| `provider_order_reference` | optional | string |
| `height` | optional | int32 |
| `redirect_items` | repeated | message `PaymentWizardRedirectItem` |
| `unique_flow_id` | optional | string |
| `supported_countries` | repeated | string |
| `supported_networks` | repeated | string |
| `merchant_capability` | repeated | enum `MerchantCapability` |
| `is_hidden_view` | optional | bool |
| `hidden_view_timeout_sec` | optional | int32 |
| `use_chrome_tab` | optional | bool |
| `threatmetrix_profiling_type` | optional | enum `ThreatmetrixProfilingType` |
| `threatmetrix_timeout_sec` | optional | int32 |
| `threatmetrix_session_id` | optional | string |
| `is_upgrade` | optional | bool |
| `upgrade_product_id` | optional | string |
| `upgrade_transaction_id` | optional | string |
| `upgrade_proration_mode` | optional | enum `SubscriptionProrationMode` |
| `supported_auth_methods` | repeated | string |
| `merchant_name` | optional | string |
| `apple_offer` | optional | message `AppleOffer` |
| `merchant_uid` | optional | string |
| `three_d_secure_redirect` | optional | message `ThreeDSecureRedirect` |
| `obfuscated_account_id` | optional | string |
| `obfuscated_profile_id` | optional | string |
| `plaid_params` | optional | message `PlaidParams` |
| `google_offer` | optional | message `GoogleOffer` |
| `debug_logs_enabled` | optional | bool |
| `sku_type` | optional | string |
| `price_token` | optional | string |
| `paypal_params` | optional | message `PayPalParams` |
| `original_external_transaction_id` | optional | string |
| `provider_integration` | optional | message `ExternalProviderIntegration` |

## PurchaseTransactionFailed

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `provider` | optional | enum `PaymentProviderType` |
| `notification` | optional | message `ClientNotification` |
| `form_error` | optional | message `FormFailure` |
| `transaction_id` | optional | string |
| `provider_id` | optional | int32 |
| `type` | optional | enum `TransactionFailureType` |

## PurchaseTransactionSetup

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `provider` | optional | enum `PaymentProviderType` |
| `feature` | optional | enum `FeatureType` |
| `result_url` | optional | string |
| `terms_url` | optional | string |
| `mime_type` | optional | string |
| `error_url` | optional | string |
| `template_name` | optional | string |
| `auto_top_up` | optional | bool |
| `provider_id` | optional | int32 |
| `purchase_params` | optional | message `PurchaseTransactionSetupParams` |
| `sharing_provider_type` | optional | enum `ExternalProviderType` |
| `context` | optional | enum `ClientSource` |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `chat_initial_screen_type` | optional | enum `ChatBlockId` |
| `product_type` | optional | enum `PaymentProductType` |
| `credits_for_product` | optional | enum `PaymentProductType` |
| `connectivity_type` | optional | enum `ConnectivityType` |
| `is_renew` | optional | bool |
| `promo_block_variant_id` | optional | string |
| `shown_terms` | optional | enum `PromoTerms` |
| `price_token` | optional | string |
| `operator_id` | optional | int32 |
| `initiated_from_instant_paywall` | optional | bool |
| `unique_flow_id` | optional | string |
| `is_one_off_purchase` | optional | bool |
| `flow_id` | optional | string |
| `browser_info` | repeated | message `GenericParam` |
| `routing_override` | optional | string |
| `card_scanner_available` | optional | bool |
| `ignore_stored_details` | optional | bool |
| `threatmetrix_profiling_status` | optional | enum `ThreatmetrixProfilingStatus` |
| `threatmetrix_session_id` | optional | string |
| `list_section_context` | optional | message `ListSectionContext` |
| `billing_email` | optional | string |
| `hp_activation_place_id` | optional | int32 |
| `environment` | optional | enum `PaymentEnvironment` |
| `google_pay_token` | optional | string |
| `plaid_institution_id` | optional | string |
| `tmg_integration_params` | optional | message `TmgIntegrationParams` |
| `bank_id` | optional | string |
| `skip_provider_transaction_initiation` | optional | bool |
| `device_profiling_id` | optional | string |
| `token` | optional | string |

## PurchaseTransactionSetupParams

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `msisdn` | optional | string |
| `mcc` | optional | string |
| `mnc` | optional | string |
| `match_id` | optional | string |
| `user_id` | optional | string |
| `sticker_pack_id` | optional | string |
| `chat_message_uid` | optional | string |
| `chat_message` | optional | string |
| `gift_params` | optional | message `GiftPurchaseParams` |
| `cross_sell_order_id` | optional | string |
| `encrypted_user_id` | optional | string |
| `chat_message_params` | optional | message `ChatMessagePurchaseParams` |
| `credits_for_product_uid` | optional | string |
| `tax_id` | optional | string |
| `extra_data_to_sign` | optional | string |
| `billing_info` | optional | message `BillingInfo` |
| `livestream_message` | optional | message `LivestreamChatMessage` |
| `promo_campaign_id` | optional | string |
| `location` | optional | message `Location` |
| `product_to_activate` | optional | enum `PaymentProductType` |
| `virtual_gift_id` | optional | int32 |
| `compliment` | optional | message `Reaction` |
| `vote_type` | optional | enum `VoteResultType` |
| `google_ucb_eea_api_token` | optional | string |

## PurchasedGift

| campo | label | tipo |
|---|---|---|
| `purchase_id` | optional | string |
| `timestamp` | optional | int64 |
| `gift` | optional | message `GiftProduct` |
| `text` | optional | string |
| `is_private` | optional | bool |
| `from_user_id` | optional | string |
| `from_user_name` | optional | string |
| `from_user_preview_photo` | optional | string |
| `from_user_is_deleted` | optional | bool |
| `to_user_id` | optional | string |
| `is_boxed` | optional | bool |
| `box_thumb_url` | optional | string |
| `box_large_url` | optional | string |

## PurchasedGiftAction

| campo | label | tipo |
|---|---|---|
| `gift_purchase_id` | repeated | string |
| `action` | optional | enum `PurchasedGiftActionType` |

## PushInfo

| campo | label | tipo |
|---|---|---|
| `push_id` | optional | string |
| `title` | optional | string |
| `body` | optional | string |
| `tag` | optional | string |
| `redirect_page` | optional | message `RedirectPage` |
| `icon_type` | optional | enum `PushIconType` |
| `timestamp` | optional | int64 |
| `action_type` | optional | enum `PushActionType` |
| `url` | optional | string |
| `silent` | optional | bool |
| `apple_push_info` | optional | message `ApplePushInfo` |
| `android_push_info` | optional | message `AndroidPushInfo` |
| `photo_url` | optional | string |
| `sound` | optional | string |
| `notices` | repeated | message `PersonNotice` |
| `relevant_folder` | optional | enum `FolderTypes` |
| `app_badge` | optional | int32 |
| `call_id` | optional | string |
| `background` | optional | string |
| `dismiss_on_app_open` | optional | bool |
| `ids_to_dismiss` | optional | message `ArrayString` |
| `is_dismissing_push` | optional | bool |

## PushInfoList

| campo | label | tipo |
|---|---|---|
| `push_list` | repeated | message `PushInfo` |

## PushTokenConfirmation

| campo | label | tipo |
|---|---|---|
| `secret` | optional | string |

## Question

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `category_id` | optional | int32 |
| `text` | optional | string |
| `answers` | repeated | message `QuestionAnswer` |
| `own_answer_id` | optional | int32 |
| `other_answer_id` | optional | int32 |
| `icon_url` | optional | string |
| `own_answer` | optional | string |
| `other_answer` | optional | string |
| `sponsored_by` | optional | message `Sponsor` |
| `correct_answer_id` | optional | int32 |
| `image_url` | optional | string |
| `is_deprecated` | optional | bool |
| `gender_lexeme` | optional | message `Lexeme` |
| `question_group` | optional | message `QuestionGroup` |

## QuestionAnswer

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `text` | optional | string |

## QuestionCategory

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `logo_url` | optional | string |
| `accent_color` | optional | int32 |

## QuestionGroup

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `type` | optional | enum `QuestionGroupType` |

## QuestionInfoSection

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `QuestionStatus` |
| `count` | optional | int32 |
| `text` | optional | string |

## QuestionsInfo

| campo | label | tipo |
|---|---|---|
| `sections` | repeated | message `QuestionInfoSection` |
| `action_promo` | optional | message `PromoBlock` |

## QuestionsStats

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `event` | optional | enum `CommonStatsEventType` |
| `other_user_id` | optional | string |
| `question_id` | optional | int32 |

## QuickChat

| campo | label | tipo |
|---|---|---|
| `initial_chat_screen` | optional | message `InitialChatScreen` |
| `chat_messages` | repeated | message `ChatMessage` |

## QuickChatRequest

| campo | label | tipo |
|---|---|---|
| `message_count` | optional | int32 |

## QuickHelloScreenSettings

| campo | label | tipo |
|---|---|---|
| `allow_edit_before_sending` | optional | bool |
| `allow_refresh_button` | optional | bool |

## QuizFinalScore

| campo | label | tipo |
|---|---|---|
| `overall_questions_amount` | optional | int32 |
| `overall_correct_answers_amount` | optional | int32 |

## QuizMatchQuestion

| campo | label | tipo |
|---|---|---|
| `question_id` | optional | string |
| `answer_id` | optional | string |

## QuizMatchSuggestedMatch

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `common_answers` | repeated | message `PromoBlock` |

## QuizRound

| campo | label | tipo |
|---|---|---|
| `current_user_is_ready` | optional | bool |
| `other_user_is_ready` | optional | bool |
| `current_round_idx` | optional | int32 |
| `rounds_amount` | optional | int32 |
| `current_question_idx` | optional | int32 |
| `questions_amount` | optional | int32 |
| `correct_answers_amount` | optional | int32 |

## QuizState

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `QuizStatus` |
| `state_ts` | optional | int64 |
| `state_expires_at_ts` | optional | int64 |
| `next_state` | optional | message `QuizState` |
| `question` | optional | message `Question` |
| `round` | optional | message `QuizRound` |
| `final_score` | optional | message `QuizFinalScore` |
| `state_step` | optional | int32 |

## Range

| campo | label | tipo |
|---|---|---|
| `min_value` | optional | int32 |
| `max_value` | optional | int32 |

## Reaction

| campo | label | tipo |
|---|---|---|
| `user_section` | optional | message `UserSection` |
| `emoji` | optional | string |
| `text` | optional | string |
| `reaction_element` | optional | message `ReactionElement` |
| `explanation` | optional | string |
| `is_toxic` | optional | bool |
| `context` | optional | enum `ReactionContext` |
| `description` | optional | string |
| `style` | optional | enum `ReactionStyle` |

## ReactionElement

| campo | label | tipo |
|---|---|---|
| `photo` | optional | message `Photo` |
| `profile_field` | optional | message `ProfileField` |

## ReceivedActivity

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ReceivedActivityType` |
| `number` | optional | int32 |
| `text` | optional | string |

## ReceivedGifts

| campo | label | tipo |
|---|---|---|
| `gifts` | repeated | message `PurchasedGift` |
| `suggested_gift` | optional | message `GiftProduct` |

## ReceivedVirtualGift

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |
| `virtual_gift` | optional | message `VirtualGift` |

## Rectangle

| campo | label | tipo |
|---|---|---|
| `top_left` | optional | message `Point` |
| `bottom_right` | optional | message `Point` |

## RedirectPage

| campo | label | tipo |
|---|---|---|
| `redirect_page` | optional | enum `ClientSource` (default 0) |
| `user_id` | optional | string |
| `token` | optional | string |
| `common_place_id` | optional | string |
| `section_id` | optional | string |
| `highlight_new` | optional | bool |
| `url` | optional | string |
| `relevant_folder` | optional | enum `FolderTypes` |
| `conversation_id` | optional | string |
| `promo_block_id` | optional | string |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `feedback_item` | optional | message `FeedbackListItem` |
| `terms_type` | optional | enum `TermsType` |
| `call_id` | optional | string |
| `photo_id` | optional | string |
| `game_mode` | optional | enum `GameMode` |
| `user_field` | optional | enum `UserField` |
| `profile_option_type` | optional | enum `ProfileOptionType` |
| `search_settings_type` | optional | enum `SearchSettingsType` |
| `payment_product_type` | optional | enum `PaymentProductType` |
| `profile_quality_walkthrough_step` | optional | enum `ProfileQualityWalkthroughStep` |
| `folder_filter` | optional | enum `UserListFilter` |
| `stream_id` | optional | string |
| `user_type` | optional | enum `UserType` |
| `redirect_screen` | optional | enum `UIScreenType` |
| `redirect_onboarding_page` | optional | enum `OnboardingPageType` |
| `substitute_id` | optional | string |
| `flow_id` | optional | string |
| `message_id` | optional | string |
| `promo_campaign_id` | optional | string |
| `user_section_type` | optional | enum `UserSectionType` |
| `category` | optional | string |
| `video_id` | optional | string |
| `lifestyle_badge_id` | optional | string |
| `page_id` | optional | string |
| `group_id` | optional | int32 |
| `screen_id` | optional | string |
| `discard_after_passing` | optional | bool |
| `is_redirect_inanimate` | optional | bool |
| `post_id` | optional | int64 |
| `collective_id` | optional | int64 |
| `comments_ids` | optional | message `ArrayInt64` |
| `activities_ids` | optional | message `ArrayInt64` |
| `hive_id` | optional | string |
| `hive_list_id` | optional | string |
| `hive_event_id` | optional | string |
| `hive_post_id` | optional | string |
| `hive_post_comment_ids` | optional | message `ArrayString` |
| `id` | optional | string |
| `comms_campaign_id` | optional | string |
| `comms_message_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `chat_id` | optional | string |

## ReferralTrackingParam

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `value` | optional | string |

## ReferralsTrackingEvent

| campo | label | tipo |
|---|---|---|
| `event_name` | optional | string |
| `event_value` | optional | string |
| `params` | repeated | message `ReferralTrackingParam` |

## ReferralsTrackingInfo

| campo | label | tipo |
|---|---|---|
| `app_flyer_events` | repeated | message `ReferralsTrackingEvent` |
| `facebook_events` | repeated | message `ReferralsTrackingEvent` |

## Region

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `abbreviation` | optional | string |

## RegistrationSettings

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `RegistrationFlow` |
| `user_id` | optional | string |
| `default_registration_method` | optional | enum `RegistrationMethod` |
| `default_external_provider` | optional | enum `ExternalProviderType` |
| `offer_marketing_subscription` | optional | bool |
| `marketing_subscription_default_value` | optional | bool |
| `available_registration_methods` | repeated | enum `RegistrationMethod` |

## RegistrationStats

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `RegistrationAction` |
| `method` | optional | enum `RegistrationMethod` |

## Resource

| campo | label | tipo |
|---|---|---|
| `resource_type` | optional | enum `ResourceType` |
| `reference` | optional | message `ResourceReference` |
| `payload_key` | optional | string |
| `payload` | optional | message `ResourcePayload` |

## ResourcePayload

| campo | label | tipo |
|---|---|---|
| `urls` | repeated | string |
| `client_report` | optional | message `ClientReportTypes` |
| `extended_genders` | optional | message `ExtendedGendersList` |
| `good_opener_suggestions` | repeated | message `ChatOpenerList` |
| `notification_channels` | repeated | message `NotificationChannel` |
| `notification_groups` | repeated | message `NotificationChannelGroup` |
| `livestream_reactions_icon` | repeated | message `LivestreamReactionIcon` |
| `animations` | repeated | message `Animation` |
| `durations` | repeated | message `Duration` |
| `tiw_ideas` | repeated | message `TiwIdea` |
| `interests_groups` | optional | message `InterestsGroups` |
| `sharing_providers` | repeated | message `SocialSharingProvider` |
| `pictures` | repeated | message `ApplicationFeaturePicture` |
| `questions` | repeated | message `Question` |
| `pqw_images` | repeated | message `ProfileQualityWalkthroughImage` |
| `mood_statuses` | repeated | message `MoodStatus` |
| `photo_tips` | repeated | message `PhotoTip` |
| `covid_preference_categories` | repeated | message `CovidPreferenceCategory` |
| `paid_subscription_features` | repeated | message `PaidSubscriptionFeature` |
| `support_pages_configuration` | optional | message `SupportPagesConfiguration` |
| `mood_status_emojis` | repeated | string |
| `interests` | repeated | message `Interest` |
| `security_walkthrough_images` | repeated | message `SecurityWalkthroughImage` |
| `ask_me_about_hints` | repeated | message `AskMeAboutHint` |
| `virtual_gifts` | repeated | message `VirtualGift` |
| `texts` | repeated | string |
| `sponsored_interests_ad_campaigns` | repeated | message `SponsoredInterestCampaign` |
| `buzzing_activities` | optional | message `BuzzingActivities` |
| `compliments_smart_prompts` | repeated | message `ComplimentsSmartPrompt` |
| `screen_stories` | repeated | message `ClientScreenStory` |
| `ml_model` | optional | message `MlModel` |
| `profile_updates` | repeated | message `ClientPersonProfileEditForm` |
| `paid_subscription_features_by_groups` | repeated | message `UIElement` |
| `sponsored_opening_move_campaigns` | repeated | message `SponsoredOpeningMoveCampaign` |
| `client_action_on_profile_reasons` | optional | message `ClientActionOnProfileReasons` |
| `client_action_on_profile_confirmation` | optional | message `ClientActionOnProfileConfirmation` |
| `manual_location_explanatory_modal` | optional | message `ManualLocationExplanatoryModal` |
| `manual_location_disclaimer` | optional | message `ManualLocationDisclaimer` |
| `manual_location_profile_section` | optional | message `ManualLocationProfileSection` |

## ResourceReference

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `asset_type` | optional | enum `AssetType` |
| `game_mode` | optional | enum `GameMode` |
| `platform_type` | optional | enum `PlatformType` |
| `ml_model_ref` | optional | message `MlModelRef` |

## ResourceRequest

| campo | label | tipo |
|---|---|---|
| `resource_type` | optional | enum `ResourceType` |
| `reference` | optional | message `ResourceReference` |

## ResubscriptionParams

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `ResubscriptionFlow` |
| `product_id` | optional | string |

## RevealReactionSettings

| campo | label | tipo |
|---|---|---|
| `max_reveals` | optional | int32 |
| `show_balance` | optional | bool |
| `show_profile_tapping_hint` | optional | bool |
| `open_profile_before_revealing` | optional | bool |

## RewardedVideoConfig

| campo | label | tipo |
|---|---|---|
| `external_id` | optional | string |
| `provider_type` | optional | enum `PaymentProviderType` |
| `provider_id` | optional | int32 |
| `flow` | optional | enum `RewardedVideoFlowType` |
| `id` | optional | string |
| `goal_progress` | optional | message `GoalProgress` |
| `promo_campaign_id` | optional | string |
| `extra_external_ids` | repeated | string |
| `remaining_uses` | optional | int32 |
| `amazon_slot` | optional | message `AmazonSlot` |
| `reward_amount` | optional | int32 |
| `nimbus_placement` | optional | message `NimbusPlacement` |
| `targeting_key_values` | repeated | message `TargetingKeyValue` |
| `consent_targeting_key_values` | repeated | message `TargetingKeyValue` |

## RewardedVideoRequest

| campo | label | tipo |
|---|---|---|
| `provider` | optional | enum `PaymentProviderType` |
| `product_type` | optional | enum `PaymentProductType` |
| `flow` | optional | enum `RewardedVideoFlowType` |
| `context` | optional | enum `ClientSource` |

## RewardedVideoStatus

| campo | label | tipo |
|---|---|---|
| `rewarded_video_config_id` | optional | string |
| `goal_progress` | optional | message `GoalProgress` |
| `provider_product_uid` | optional | string |
| `transaction_id` | optional | string |

## RushHourStats

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `RushHourStatsType` |

## SEOInfo

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `link` | optional | string |
| `tags` | repeated | message `MetaTag` |

## SaveProfile

| campo | label | tipo |
|---|---|---|
| `spoken_language` | repeated | message `Language` |
| `updated_values` | repeated | message `UpdatedProfileValues` |
| `remove_all_languages` | optional | bool |

## ScratchCardMiniGameInfo

| campo | label | tipo |
|---|---|---|
| `promo` | optional | message `PromoBlock` |
| `upsell_promo` | optional | message `PromoBlock` |

## ScreenContext

| campo | label | tipo |
|---|---|---|
| `screen` | optional | enum `UIScreenType` |
| `flow_id` | optional | string |
| `screen_id` | optional | string |
| `redirect_page_id` | optional | string |

## SdkIntegration

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SdkType` |
| `app_key` | optional | string |
| `app_secret` | optional | string |
| `url` | optional | string |
| `user_id` | optional | string |
| `additional_params` | repeated | string |
| `delay_ms` | optional | int32 |
| `expires_at` | optional | int64 |
| `web_socket_url` | optional | string |
| `live_query_url` | optional | string |
| `stats_required` | repeated | enum `CommonStatsEventType` |
| `token` | optional | string |
| `source_point_privacy_manager_config` | optional | message `SourcePointPrivacyManagerConfig` |
| `bapi_connection_configuration` | optional | message `BapiConnectionConfiguration` |
| `arkose_auth_methods` | repeated | message `ArkoseAuthMethod` |
| `live_ramp_configuration` | optional | message `LiveRampConfiguration` |

## SdkVersion

| campo | label | tipo |
|---|---|---|
| `sdk_type` | optional | enum `SdkType` |
| `version` | optional | string |

## SearchArea

| campo | label | tipo |
|---|---|---|
| `area_id` | optional | string |
| `radius` | optional | int32 |
| `minimal` | optional | bool |
| `maximal` | optional | bool |

## SearchDistances

| campo | label | tipo |
|---|---|---|
| `unit_type` | optional | enum `Unit` |
| `area` | repeated | message `SearchArea` |

## SearchInterestForm

| campo | label | tipo |
|---|---|---|
| `selected_interests` | repeated | message `Interest` |
| `max_selected_interests` | optional | int32 |

## SearchResult

| campo | label | tipo |
|---|---|---|
| `has_user_voted` | optional | bool |
| `friends_in_common` | optional | int32 |
| `profile_rating` | optional | int32 |
| `album` | optional | message `Album` |
| `interests_in_common` | optional | int32 |
| `sharing_providers` | repeated | message `SocialSharingProvider` |
| `sharing_promo` | optional | message `PromoBlock` |
| `my_vote` | optional | enum `VoteResultType` |
| `match_message` | optional | string |
| `external_contact` | optional | message `PhonebookContact` |
| `type` | optional | enum `SearchResultType` |
| `bumped_into` | optional | bool |
| `social_networks` | repeated | message `SocialNetworkInfo` |
| `show_contact_import_promo_banner` | optional | bool |
| `user` | optional | message `User` |
| `secret_comment_count` | optional | int32 |
| `secret_comment_preview` | repeated | message `SecretComment` |
| `is_secret_comments_enabled` | optional | bool |
| `match_params` | optional | message `MatchParams` |
| `shared_user` | optional | message `ClientGetSharedUser` |

## SearchSettings

| campo | label | tipo |
|---|---|---|
| `context_type` | required | enum `SearchType` |
| `wish` | optional | string |
| `gender` | repeated | enum `SexType` |
| `from_age` | optional | int32 |
| `to_age` | optional | int32 |
| `number` | optional | int32 |
| `location_id` | optional | int32 |
| `previously_saved` | optional | bool |
| `location_name` | optional | string |
| `is_custom_tiw_allowed` | optional | bool |
| `folder_id` | optional | enum `FolderTypes` |
| `filter` | repeated | enum `UserListFilter` |
| `tiw_ideas` | repeated | message `TiwIdea` |
| `tiw_phrase_id` | optional | int32 |
| `nearby_age_range` | repeated | message `SearchSettingsAgeOption` |
| `current_age_option` | optional | int32 |
| `min_age_range` | optional | int32 |
| `vote_on_celebrities` | optional | bool |
| `distance_slider` | optional | message `Slider` |
| `current_distance_from` | optional | int32 |
| `current_distance_to` | optional | int32 |
| `area_id` | optional | string |
| `distances` | optional | message `SearchDistances` |
| `cased_location_name` | optional | string |
| `extended_search_settings` | optional | message `ExtendedSearchSettings` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `game_mode` | optional | enum `GameMode` |

## SearchSettingsAgeOption

| campo | label | tipo |
|---|---|---|
| `age_option_id` | optional | int32 |
| `display_text` | optional | string |

## SearchSettingsContext

| campo | label | tipo |
|---|---|---|
| `search_response_context` | required | enum `SearchType` |

## SearchSettingsFailure

| campo | label | tipo |
|---|---|---|
| `context_type` | required | enum `SearchType` |
| `errors` | repeated | message `FieldError` |

## SearchSettingsForm

| campo | label | tipo |
|---|---|---|
| `tiw_ideas` | repeated | message `TiwIdea` |
| `age_slider_settings` | optional | message `Slider` |
| `distance_slider_settings` | optional | message `Slider` |
| `location_name` | optional | string |
| `alt_location_name` | optional | string |
| `is_gender_hidden` | optional | bool |
| `sorting_settings` | optional | message `SearchSortingSettingsForm` |
| `user_filter_settings` | optional | message `SearchUserFilterSettingsForm` |
| `enable_location_settings` | optional | bool |
| `show_dating_intent` | optional | bool |
| `show_languages_filter` | optional | bool |
| `languages_filter_settings` | optional | message `ExtendedSearchFilter` |
| `use_extended_gender` | optional | bool |
| `extended_gender_settings` | optional | message `ExtendedSearchFilter` |
| `show_advance_filter_as_tab` | optional | bool |
| `tabs_order` | repeated | enum `SearchSettingsTab` |
| `show_enhanced_recommendations` | optional | bool |
| `enhanced_recommendations_settings` | optional | message `ExtendedSearchFilter` |
| `show_verified_profiles_only` | optional | bool |
| `verified_profiles_only` | optional | message `ExtendedSearchFilter` |
| `interests_filter_settings` | optional | message `ExtendedSearchFilter` |
| `ethnicity_filter_settings` | optional | message `ExtendedSearchFilter` |

## SearchSettingsValues

| campo | label | tipo |
|---|---|---|
| `gender` | repeated | enum `SexType` |
| `age` | optional | message `SliderValue` |
| `distance` | optional | message `SliderValue` |
| `location_id` | optional | int32 |
| `tiw_phrase_id` | optional | int32 |
| `game_mode` | optional | enum `GameMode` |
| `game_mode_slider_position` | optional | int32 |
| `allow_men_message_first` | optional | bool |
| `sorting_filter` | optional | enum `UserListFilter` |
| `user_list_filter` | optional | enum `UserListFilter` |
| `can_relax_distance` | optional | bool |
| `can_relax_age` | optional | bool |
| `dating_intent` | optional | message `ExtendedSearchFilter` |
| `show_dating_intent` | optional | bool |
| `languages_filter` | optional | message `ExtendedSearchFilter` |
| `extended_gender` | optional | message `ExtendedSearchFilter` |
| `enable_enhanced_recommendations` | optional | bool |
| `verified_profiles_only` | optional | message `ExtendedSearchFilter` |
| `interests_filter` | optional | message `ExtendedSearchFilter` |
| `ethnicity_filter` | optional | message `ExtendedSearchFilter` |

## SearchSortingSettingsForm

| campo | label | tipo |
|---|---|---|
| `sorting_option` | repeated | message `SearchSortingSettingsOption` |
| `is_locked` | optional | bool |
| `locked_promo_block` | optional | message `PromoBlock` |

## SearchSortingSettingsOption

| campo | label | tipo |
|---|---|---|
| `sorting_filter` | optional | enum `UserListFilter` |
| `name` | optional | string |

## SearchUserFilterSettingsForm

| campo | label | tipo |
|---|---|---|
| `user_list_settings` | repeated | message `SearchUserFilterSettingsOption` |

## SearchUserFilterSettingsOption

| campo | label | tipo |
|---|---|---|
| `user_list_filter` | optional | enum `UserListFilter` |
| `name` | optional | string |

## SeasonalThemingConfig

| campo | label | tipo |
|---|---|---|
| `current_theme` | optional | enum `SeasonalThemingTheme` |
| `enabled_until_ts` | optional | int64 |
| `empower_theme_config` | repeated | enum `EmpowerThemeConfig` |

## SecretComment

| campo | label | tipo |
|---|---|---|
| `icon_id` | optional | int32 |
| `comment` | optional | string |
| `comment_id` | optional | string |
| `is_new` | optional | bool |
| `date` | optional | string |
| `is_reported` | optional | bool |
| `can_report` | optional | bool |
| `can_delete` | optional | bool |

## SectionUser

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `name` | optional | string |
| `age` | optional | int32 |
| `gender` | optional | enum `SexType` |
| `wish` | optional | string |
| `preview_image_url` | optional | string |
| `number_of_photos` | optional | int32 |
| `deleted` | optional | bool |
| `pending` | optional | bool |
| `invisible` | optional | bool |
| `online_status` | optional | enum `OnlineStatus` |
| `unread` | optional | bool |
| `spotlight_id` | optional | int64 |
| `verified_user` | optional | bool |
| `display_message` | optional | string |
| `distance_short` | optional | string |
| `unread_messages` | optional | int32 |
| `things_in_common` | optional | int32 |
| `interests_in_common` | optional | int32 |
| `friends_in_common` | optional | int32 |
| `is_match` | optional | bool |
| `rated_photos` | repeated | message `Photo` |
| `my_vote` | optional | enum `VoteResultType` |
| `progress_data` | optional | message `GoalProgress` |
| `conversation` | optional | bool |
| `common_interests` | repeated | message `Interest` |
| `bumped_into` | optional | bool |
| `is_extended_match` | optional | bool |
| `places_in_common_count` | optional | int32 |
| `is_favourite` | optional | bool |
| `allow_add_to_favourites` | optional | bool |
| `photo` | optional | message `Photo` |
| `came_from` | optional | enum `ClientSource` |
| `encrypted_user_id` | optional | string |

## SectionUserActionList

| campo | label | tipo |
|---|---|---|
| `section_id` | optional | string |
| `person_id` | repeated | string |
| `section_type` | optional | enum `ListSectionType` |
| `items` | repeated | message `SectionUserActionListItem` |

## SectionUserActionListItem

| campo | label | tipo |
|---|---|---|
| `origin_folder` | optional | enum `FolderTypes` |
| `user_id` | optional | string |
| `update_timestamp` | optional | int64 |

## SecurityPageAlternative

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SecurityPageType` |
| `external_provider` | optional | message `ExternalProvider` |
| `logo_url` | optional | string |
| `display_name` | optional | string |

## SecurityWalkthroughImage

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `page` | optional | enum `SecurityWalkthroughPageType` |

## SecurityWalkthroughPage

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SecurityWalkthroughPageType` |
| `selected_notification_types` | repeated | enum `NotificationSettingsType` |
| `selected_notification_methods` | repeated | enum `NotificationMethodType` |
| `notification_settings` | repeated | message `NotificationSetting` |

## SecurityWalkthroughStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `security_walkthrough_page` | optional | enum `SecurityWalkthroughPageType` |

## ServerAccessRequest

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `access_object` | optional | enum `AccessObject` |
| `user_id` | optional | string |
| `object_id` | optional | string |
| `verification_access_object` | optional | message `VerificationAccessObject` |

## ServerAccessResponse

| campo | label | tipo |
|---|---|---|
| `access_object` | optional | enum `AccessObject` |
| `user_id` | optional | string |
| `chat_message_uid` | optional | string |
| `response` | optional | enum `AccessResponseType` |
| `object_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `verification_access_object` | optional | message `VerificationAccessObject` |

## ServerAcknowledgeContentRemoved

| campo | label | tipo |
|---|---|---|
| `timestamp` | optional | int64 |

## ServerAcknowledgeContentRemovedById

| campo | label | tipo |
|---|---|---|
| `statement_ids` | repeated | string |
| `reason_id` | optional | string |

## ServerAddCommentToBffCollectiveChannelPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `text` | optional | string |

## ServerAddSecretComment

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `comment` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerAlbumAction

| campo | label | tipo |
|---|---|---|
| `album_type` | optional | enum `AlbumType` |
| `external_provider` | optional | enum `ExternalProviderType` |

## ServerAppStartup

| campo | label | tipo |
|---|---|---|
| `app_version` | required | string |
| `app_build` | optional | string |
| `user_agent` | required | string |
| `screen_height` | required | int32 |
| `screen_width` | required | int32 |
| `language` | required | int32 |
| `locale` | optional | string |
| `app_name` | optional | string |
| `country_code` | optional | string |
| `device_id` | optional | string |
| `session_id` | optional | string |
| `background_session` | optional | bool |
| `app_type` | optional | string |
| `user_id` | optional | string |
| `referrer` | optional | string |
| `supported_payment_providers` | repeated | enum `PaymentProviderType` |
| `affiliate` | optional | string |
| `timezone_location` | optional | string |
| `timezone_gmt_offset` | optional | int32 |
| `sms_verification_code` | optional | string |
| `invcred_id` | optional | string |
| `open_udid` | optional | string |
| `imsi` | optional | string |
| `deactivate_other_user` | optional | bool |
| `can_send_sms` | optional | bool |
| `hon_badoo_continue_url` | optional | string |
| `vendor_id` | optional | string |
| `advertising_id` | optional | string |
| `a_b_testing_settings` | optional | message `ABTestingSettings` |
| `access_token` | optional | string |
| `radio_type` | optional | enum `RadioType` |
| `build_configuration` | optional | enum `BuildConfiguration` |
| `aps_token` | optional | string |
| `device_regid` | optional | string |
| `ms_push_channel_uri` | optional | string |
| `android_id` | optional | string |
| `mcc` | optional | string |
| `mnc` | optional | string |
| `msisdn` | optional | string |
| `supported_minor_features` | repeated | enum `MinorFeature` |
| `supported_features` | repeated | enum `FeatureType` |
| `embedded_mobile_web` | optional | bool |
| `start_source` | optional | message `ServerAppStatsStartSource` |
| `dev_features` | repeated | string |
| `external_provider_redirect_url` | optional | string |
| `native_external_provider_support` | repeated | enum `ExternalProviderType` |
| `verification_provider_support` | repeated | enum `ExternalProviderType` |
| `web_push_config` | optional | message `WebPushConfig` |
| `support_client_maps` | optional | bool |
| `photo_size_config` | optional | message `PhotoSizeConfig` |
| `user_field_filter_client_login_success` | optional | message `UserFieldFilter` |
| `user_field_filter_chat_message_from` | optional | message `UserFieldFilter` |
| `hotpanel_session_id` | optional | string |
| `supported_notifications` | repeated | enum `ClientNotificationType` |
| `app_platform_type` | optional | enum `PlatformType` |
| `app_product_type` | optional | enum `AppProductType` |
| `respond_external_providers_for_contexts` | repeated | enum `ExternalProviderContext` |
| `device_info` | optional | message `DeviceInfo` |
| `network_operator_name` | optional | string |
| `supported_promo_blocks` | repeated | message `SupportedPromoBlockTypes` |
| `external_provider_apps` | repeated | enum `ExternalProviderType` |
| `lexemes_version` | optional | string |
| `connection_info` | optional | message `ConnectionInfo` |
| `fingerprint` | optional | string |
| `is_first_launch` | optional | bool |
| `user_field_filter_webrtc_start_call` | optional | message `UserFieldFilter` |
| `time_settings` | optional | message `TimeSettings` |
| `google_advertising_limited_ad_tracking` | optional | bool |
| `supported_server_sharing_contexts` | repeated | enum `ClientSource` |
| `supported_onboarding_types` | repeated | enum `OnboardingPageType` |
| `supported_user_substitutes` | repeated | message `SupportedUserSubstituteTypes` |
| `acquired_permissions` | repeated | enum `PermissionType` |
| `appstore_currency` | optional | string |
| `appstore_country` | optional | string |
| `anonymous_session_id` | optional | string |
| `call_id` | optional | string |
| `voip_push_token` | optional | string |
| `testing_properties` | optional | message `TestingProperties` |
| `permissions` | repeated | message `PermissionAcceptanceStats` |
| `app_domain` | optional | string |
| `hotpanel_device_id` | optional | string |
| `cloud_push_settings_stats` | optional | message `CloudPushSettingsStats` |
| `appsflyer_device_id` | optional | string |
| `web_tracking_params` | repeated | message `ReferralTrackingParam` |
| `supported_streaming_sdk` | repeated | enum `SdkType` |
| `wetrend_callback_url` | optional | string |
| `cached_resources` | repeated | message `Resource` |
| `is_cold_start` | optional | bool |
| `supported_screens` | repeated | message `UIScreen` |
| `system_locale` | optional | string |
| `current_user_field_filter` | optional | message `UserFieldFilter` |
| `supported_landings` | repeated | message `Landing` |
| `webrtc_client_state` | optional | enum `WebrtcClientState` |
| `pin_code` | optional | message `PinCode` |
| `supported_rewarded_videos` | repeated | message `RewardedVideoRequest` |
| `sdk_versions` | repeated | message `SdkVersion` |
| `conversation_fields_filter` | optional | message `ConversationFieldFilter` |
| `is_biometric_login_enabled` | optional | bool |
| `build_fingerprint` | optional | string |
| `supported_credit_card_scanners` | repeated | enum `CreditCardScannerType` |
| `supported_tooltips` | repeated | message `SupportedTooltips` |
| `google_iap_sku_name` | optional | string |
| `google_iap_sku_price` | optional | string |
| `google_iap_sku_currency` | optional | string |
| `supported_resubscription_flows` | repeated | enum `ResubscriptionFlow` |
| `is_reconnect_on_change_host` | optional | bool |
| `supported_product_list_view_modes` | repeated | enum `ProductListViewMode` |
| `supported_ad_formats` | repeated | enum `AdFormat` |
| `supported_direct_ad_contexts` | repeated | message `SupportedDirectAdContext` |
| `google_iap_sku_price_micros` | optional | int64 |
| `firebase_analytics_app_instance_id` | optional | string |
| `firebase_installation_id` | optional | string |
| `google_services_status` | optional | int32 |
| `supported_external_ad_platform_types` | repeated | enum `ExternalAdPlatformType` |
| `android_keyguard_is_secured` | optional | bool |
| `google_billing_country` | optional | message `GoogleBillingCountry` |
| `supported_themes` | repeated | enum `SeasonalThemingTheme` |
| `supported_match_screen_themes` | repeated | enum `MatchScreenTheme` |
| `update_location` | optional | message `ServerUpdateLocation` |
| `get_encounters` | optional | message `ServerGetEncounters` |
| `supported_empower_theme_config` | repeated | enum `EmpowerThemeConfig` |
| `xpi_gates` | repeated | string |
| `xpi_experiments` | repeated | string |

## ServerAppStats

| campo | label | tipo |
|---|---|---|
| `start_source` | optional | message `ServerAppStatsStartSource` |
| `tn_source` | optional | message `TrustedNetworkStats` |
| `offerwall_source` | optional | message `OfferwallStats` |
| `sharing_stats` | optional | message `SharingStats` |
| `registration_stats` | optional | message `RegistrationStats` |
| `star_rating_stats` | optional | message `StarRatingStats` |
| `spotlight_stats` | optional | message `SpotlightStats` |
| `invite_stats` | optional | message `InviteStats` |
| `permission_acceptance_stats` | optional | message `PermissionAcceptanceStats` |
| `verification_stats` | optional | message `VerificationStats` |
| `rush_hour_stats` | optional | message `RushHourStats` |
| `image_stats` | repeated | message `ImageStats` |
| `server_response_invalid_stats` | optional | message `ServerResponseInvalidStats` |
| `video_stats` | optional | message `VideoStats` |
| `in_app_notification_stats` | optional | message `InAppNotificationStats` |
| `promo_banner_stats` | optional | message `PromoBannerStats` |
| `client_notification_stats` | optional | message `ClientNotificationStats` |
| `vip_stats` | optional | message `VipStats` |
| `facebook_like_stats` | optional | message `FacebookLikeStats` |
| `common_stats` | optional | message `CommonStats` |
| `promoted_video_stats` | optional | message `PromotedVideoStats` |
| `initial_chat_screen_stats` | optional | message `InitialChatScreenStats` |
| `browser_push_stats` | optional | message `BrowserPushStats` |
| `dwarfs_stats` | optional | message `DwarfsStats` |
| `united_friends_stats` | optional | message `UnitedFriendsStats` |
| `show_mobile_app_ovl_stats` | optional | message `ShowMobileAppOvlStats` |
| `phonecall_verification_stats` | optional | message `PhonecallVerificationStats` |
| `credits_from_friends_stats` | optional | message `CreditsFromFriendsStats` |
| `cloud_push_notification_stats` | repeated | message `CloudPushNotificationStats` |
| `questions_stats` | optional | message `QuestionsStats` |
| `map_source_stats` | optional | message `MapSourceStats` |
| `profile_long_view_stats` | optional | message `ProfileLongViewStats` |
| `onboarding_page_stats` | optional | message `OnboardingPageStats` |
| `client_whats_new_stats` | optional | message `ClientWhatsNewStats` |
| `appsflyer_tracking_params` | repeated | message `ReferralTrackingParam` |
| `ads_stats` | optional | message `AdvertisementStats` |
| `unauthorised_screen_stats` | optional | message `UnauthorisedScreenStats` |
| `folder_filter_stats` | optional | message `FolderFilterStats` |
| `cloud_push_settings_stats` | optional | message `CloudPushSettingsStats` |
| `photo_upload_stats` | optional | message `PhotoUploadStats` |
| `security_walkthrough_stats` | optional | message `SecurityWalkthroughStats` |
| `tooltip_stats` | repeated | message `TooltipStats` |
| `livestream_record_stats` | optional | message `LivestreamRecordStats` |
| `livestream_delivery_time_stats` | optional | message `LivestreamDeliveryTimeStats` |
| `screen_stats` | optional | message `UIScreenStats` |
| `instant_paywall_stats` | optional | message `InstantPaywallStats` |
| `audio_upload_stats` | optional | message `AudioUploadStats` |
| `http_url_stats` | optional | message `HttpUrlStats` |
| `ub_stats` | optional | string |
| `gesture_recognition_stats` | optional | message `GestureRecognitionStats` |
| `app_settings_menu_item_stats` | optional | message `AppSettingsMenuItemStats` |
| `bs_stats` | optional | int32 |
| `live_video_stats` | optional | message `LiveVideoStats` |
| `live_video_error_stats` | optional | message `LiveVideoErrorStats` |
| `installed_apps_stats` | optional | message `InstalledAppsStats` |
| `own_profile_tab_stats` | optional | message `OwnProfileTabStats` |
| `paywall_interaction_stats` | optional | message `PaywallInteractionStats` |
| `d_stats` | optional | string |
| `timestamp` | optional | int64 |
| `apple_purchase_error` | optional | message `ApplePurchaseError` |
| `apple_music_api_stats` | optional | message `AppleMusicApiStats` |
| `apple_music_playback_stats` | optional | message `AppleMusicPlaybackStats` |
| `purchase_error` | optional | message `PurchaseError` |
| `metric_kit_metric_data_availability_stats` | optional | message `MetricKitMetricDataAvailabilityStats` |
| `firebase_tracking_params` | repeated | message `ReferralTrackingParam` |
| `chat_media_viewing_stats` | optional | message `ChatMediaViewingStats` |
| `compliments_stats` | optional | message `ComplimentsStats` |
| `push_token_confirmation` | optional | message `PushTokenConfirmation` |
| `tab_view_stats` | optional | message `TabViewStats` |
| `ml_model_inference_stats` | optional | message `MlModelInferenceStats` |
| `match_screen_stats` | optional | message `MatchScreenStats` |
| `google_ucb_eea_api_stats` | optional | message `GoogleUcbEeaApiStats` |
| `advertising_tracking_params` | repeated | message `GenericParam` |
| `google_pay_sdk_stats` | optional | message `GooglePaySdkStats` |
| `bapi_echo_service_stats` | optional | message `BapiEchoServiceStats` |
| `acdc_stats` | optional | message `ACDCStats` |
| `ai_hardware_stats` | optional | message `AIHardwareStats` |
| `message_moderation_consent_stats` | optional | message `MessageModerationConsentStats` |
| `contacts_picker_stats` | optional | message `ContactsPickerStats` |
| `experimental_live_photo_stats` | optional | message `ExperimentalLivePhotoStats` |

## ServerAppStatsStartSource

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `ServerAppStatsStartSourceType` |
| `source_id` | optional | string |
| `start_screen` | optional | enum `ClientSource` |
| `http_referrer` | optional | string |
| `current_url` | optional | string |

## ServerAppealContentRemoved

| campo | label | tipo |
|---|---|---|
| `statement_ids` | repeated | string |
| `reason_id` | optional | string |
| `email` | optional | string |

## ServerApplyForJob

| campo | label | tipo |
|---|---|---|
| `email` | optional | string |

## ServerAwardKnownForBadge

| campo | label | tipo |
|---|---|---|
| `known_for_badge_id` | optional | int32 |
| `user_id` | optional | string |
| `client_source` | optional | enum `ClientSource` |

## ServerBffCollectiveAddCommentToPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `parent_comment_id` | optional | int64 |
| `text` | optional | string |
| `multimedia` | repeated | message `Multimedia` |

## ServerBffCollectiveCheckNewActivityAvailable

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerBffCollectiveDeleteCommentFromPost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `comment_id` | optional | int64 |

## ServerBffCollectiveDeletePost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ServerBffCollectiveGetRecentActivity

| campo | label | tipo |
|---|---|---|
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerBffCollectiveMarkActivityHandled

| campo | label | tipo |
|---|---|---|
| `activities_ids` | repeated | int64 |

## ServerBffCollectiveMarkGuidelinesAccepted

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerBffCollectiveUpdateSubscriptionStatus

| campo | label | tipo |
|---|---|---|
| `collective_id` | optional | int64 |
| `status` | optional | enum `BffCollectiveUserSubscriptionStatus` |
| `context` | optional | enum `ClientSource` |

## ServerBffCollectiveUpdateTopicSubscriptionStatus

| campo | label | tipo |
|---|---|---|
| `topic_id` | optional | int64 |
| `status` | optional | enum `BffCollectiveTopicUserStatus` |

## ServerBffGetRecentNotifications

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `page_token` | optional | string |

## ServerBffMarkNotifications

| campo | label | tipo |
|---|---|---|
| `notification_ids` | repeated | string |

## ServerBumbleSpeedDatingEndChat

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `end_reason_id` | optional | string |
| `play_again` | optional | bool |

## ServerBumbleSpeedDatingOptIn

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerBumbleSpeedDatingOptOut

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `in_background` | optional | bool |

## ServerBumbleSpeedDatingVote

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `game_id` | optional | string |
| `votes` | repeated | message `BumbleSpeedDatingVote` |
| `play_again` | optional | bool |

## ServerCaptchaAttempt

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `image_id` | required | string |
| `answer` | required | string |
| `stats_data` | optional | string |
| `experimental_captcha_type` | optional | enum `ExperimentalCaptchaType` |

## ServerChangeEmail

| campo | label | tipo |
|---|---|---|
| `updated_email` | optional | string |
| `current_password` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerChangeHiveAdmin

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |
| `admin_user_id` | optional | string |

## ServerChangePassword

| campo | label | tipo |
|---|---|---|
| `current_password` | optional | string |
| `updated_password` | optional | string |
| `change_password_token` | optional | string |
| `remember_me` | optional | bool |
| `source_screen` | optional | enum `UIScreenType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerChatMessageAction

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `message_ids` | repeated | string |
| `action` | optional | enum `ChatMessageActionType` |
| `context` | optional | enum `ClientSource` |

## ServerChatMessageLike

| campo | label | tipo |
|---|---|---|
| `chat_message_id` | optional | string |
| `like` | optional | bool |
| `conversation_id` | optional | string |

## ServerCheckAgeVerification

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckBalance

| campo | label | tipo |
|---|---|---|
| `types` | repeated | enum `BalanceType` |

## ServerCheckBlockDispute

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckDocumentPhotoVerification

| campo | label | tipo |
|---|---|---|
| `context_screen` | optional | enum `UIScreenType` |

## ServerCheckExternalProviderImportProgress

| campo | label | tipo |
|---|---|---|
| `import_id` | optional | string |

## ServerCheckIdVerification

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckImportProfile

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckPasswordRestrictions

| campo | label | tipo |
|---|---|---|
| `new_password` | optional | string |

## ServerCheckPhoneCall

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckPhonePin

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `flow` | optional | enum `PhoneCheckFlow` |
| `pin` | optional | string |
| `screen_context` | optional | message `ScreenContext` |
| `pin_source` | optional | enum `PinSource` |
| `confirm_reassignment` | optional | bool |

## ServerCheckPhotoVerification

| campo | label | tipo |
|---|---|---|
| `context_screen` | optional | enum `UIScreenType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerCheckPin

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `flow` | optional | enum `PinFlow` |
| `pin` | optional | string |

## ServerCheckPurchaseTransaction

| campo | label | tipo |
|---|---|---|
| `transaction_identifier` | optional | string |
| `attempt` | optional | int32 |

## ServerCheckVerificationPin

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `pin` | optional | string |
| `pin_source` | optional | enum `PinSource` |

## ServerClearChatHistory

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |

## ServerCompleteProveAuthFlow

| campo | label | tipo |
|---|---|---|
| `auth_id` | optional | string |
| `is_silent` | optional | bool |

## ServerConfirmScreenStory

| campo | label | tipo |
|---|---|---|
| `screen_story_id` | optional | string |

## ServerConversationAction

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |
| `action` | optional | enum `ConversationAction` |
| `image_id` | optional | string |
| `name` | optional | string |
| `users_to_invite` | repeated | string |
| `is_starred` | optional | bool |
| `user_ids` | repeated | string |

## ServerConversationEvent

| campo | label | tipo |
|---|---|---|
| `events` | repeated | message `ConversationEvent` |

## ServerConversationGetUsersToInvite

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |
| `limit` | optional | int32 |
| `offset` | optional | int32 |
| `search_string` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerCreateBffCollectiveChannelPost

| campo | label | tipo |
|---|---|---|
| `channel_id` | optional | int64 |
| `subject` | optional | string |
| `text` | optional | string |

## ServerCreateBffCollectivePost

| campo | label | tipo |
|---|---|---|
| `collective_id` | optional | string |
| `topic_ids` | repeated | int64 |
| `content_type` | optional | enum `BffCollectiveContentType` |
| `subject` | optional | string |
| `text` | optional | string |
| `resources` | repeated | message `Multimedia` |

## ServerCreateHive

| campo | label | tipo |
|---|---|---|
| `visibility` | optional | enum `HiveVisibility` |
| `screen_context` | optional | message `ScreenContext` |
| `type` | optional | enum `HiveType` |
| `name` | optional | string |
| `description` | optional | string |
| `subcategory` | optional | int32 |

## ServerCreateHiveEvent

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `title` | optional | string |
| `location` | optional | message `Location` |
| `time` | optional | int64 |
| `details` | optional | string |

## ServerCreateHivePost

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `subject` | optional | string |
| `text` | optional | string |

## ServerCreatePoll

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |
| `hive_id` | optional | string |
| `question` | optional | string |
| `answers` | repeated | string |

## ServerDateNightCancel

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |

## ServerDateNightGet

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |

## ServerDateNightInvite

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `action` | optional | enum `ActionType` |
| `timestamp` | optional | int64 |
| `date_id` | optional | string |

## ServerDateNightSelectGame

| campo | label | tipo |
|---|---|---|
| `chosen_game` | optional | enum `DateNightGameKey` |
| `other_user_id` | optional | string |

## ServerDateNightSelectorGetAvailableGames

| campo | label | tipo |
|---|---|---|
| `other_user_id` | optional | string |

## ServerDateNightStart

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |

## ServerDatingHubShareExperience

| campo | label | tipo |
|---|---|---|
| `other_user` | optional | message `User` |
| `experience_id` | optional | string |
| `dating_hub_category_id` | optional | string |
| `text_message` | optional | string |

## ServerDeleteAccount

| campo | label | tipo |
|---|---|---|
| `reason_code` | optional | string |
| `text` | optional | string |
| `current_password` | optional | string |
| `reason_codes` | repeated | string |
| `screen_context` | optional | message `ScreenContext` |

## ServerDeleteAccountFlow

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `reason_ids` | repeated | string |
| `action_id` | optional | string |

## ServerDeleteHive

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |

## ServerDeletePhoto

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `photo_id` | optional | string |
| `photo_id_list` | repeated | string |
| `screen_context` | optional | message `ScreenContext` |

## ServerDeleteSecretComment

| campo | label | tipo |
|---|---|---|
| `comment_id` | optional | string |
| `person_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerEnableExternalFeed

| campo | label | tipo |
|---|---|---|
| `provider_type` | optional | enum `ExternalProviderType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerEncountersVote

| campo | label | tipo |
|---|---|---|
| `person_id` | required | string |
| `vote` | required | enum `VoteResultType` |
| `photo_id` | optional | string |
| `vote_source` | optional | enum `ClientSource` |
| `is_for_cached_encounters` | optional | bool |
| `place_id` | optional | string |
| `client_side_match` | optional | bool |
| `game_mode` | optional | enum `GameMode` |
| `vote_method` | optional | enum `VoteMethod` |
| `is_offline_vote` | optional | bool |
| `reaction` | optional | message `Reaction` |
| `first_photo_id` | optional | string |
| `share_token` | optional | string |
| `is_college_space` | optional | bool |
| `hidden_photo_ids` | repeated | string |
| `is_engaged_vote` | optional | bool |
| `is_vote_on_enhanced_recommendation` | optional | bool |
| `is_vote_on_best_bee` | optional | bool |
| `hp_screen_option` | optional | int32 |
| `promo_source` | optional | enum `PromoBlockType` |
| `vote_beeline_collection_location` | optional | enum `ListCollectionLocation` |
| `is_trending_tab` | optional | bool |
| `chat_message` | optional | message `ChatMessage` |
| `section_id` | optional | string |
| `feed_id` | optional | string |
| `time_spent_on_profile_ms` | optional | int64 |
| `profile_tracking_id` | optional | string |
| `chapters_seen` | optional | int32 |
| `chapter_id` | optional | string |
| `profile_cards_seen` | optional | int32 |
| `stat_user_source` | optional | enum `StatUserSource` |
| `stat_user_view` | optional | enum `StatUserView` |

## ServerErrorMessage

| campo | label | tipo |
|---|---|---|
| `error_code` | required | string |
| `error_message` | required | string |
| `feature` | optional | message `ApplicationFeature` |
| `error_id` | optional | string |
| `error_title` | optional | string |
| `error_eta` | optional | int64 |
| `type` | optional | enum `ServerErrorType` (default 0) |
| `user_field_errors` | repeated | message `UserFieldError` |
| `severity` | optional | enum `ErrorSeverity` |
| `explanation` | optional | message `PromoBlock` |
| `error_action` | optional | string |
| `behaviour` | optional | enum `ErrorBehaviour` |
| `tags` | optional | message `ErrorTags` |
| `retry_ms` | optional | int32 |
| `max_retries` | optional | int32 |
| `token` | optional | string |
| `debug_info` | optional | string |

## ServerExperienceAction

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `action` | optional | enum `ExperienceAction` |
| `experience` | optional | message `Experience` |
| `game_mode` | optional | enum `GameMode` |
| `experiences` | repeated | message `Experience` |
| `screen_context` | optional | message `ScreenContext` |

## ServerExportChat

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |

## ServerExternalAdBidding

| campo | label | tipo |
|---|---|---|
| `requests` | repeated | message `BiddingRequest` |
| `facebook_params` | optional | message `FacebookAuctionParams` |

## ServerFeedbackForm

| campo | label | tipo |
|---|---|---|
| `feedback_type` | required | string |
| `feedback` | required | string |
| `name` | optional | string |
| `email` | optional | string |
| `star_rating` | optional | int32 |
| `screenshot` | optional | bytes |
| `user_dismissed` | optional | bool |
| `type` | optional | enum `FeedbackListItemType` |
| `attachment_ids` | repeated | string |
| `reason_id` | optional | int32 |
| `topic_context` | optional | enum `ClientSource` |
| `binary_rating_type` | optional | enum `BinaryRatingType` |
| `use_user_email` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |

## ServerFeedbackList

| campo | label | tipo |
|---|---|---|
| `client_source` | optional | enum `ClientSource` |

## ServerFinishExternalProviderImport

| campo | label | tipo |
|---|---|---|
| `import_id` | optional | string |
| `finish_contact_import_data` | optional | message `FinishContactImport` |
| `finish_photo_import_data` | optional | message `FinishPhotoImport` |
| `status` | optional | enum `ExternalProviderImportStatus` |

## ServerFinishProfileQualityWalkthrough

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `is_terminated` | optional | bool |

## ServerFinishRegistration

| campo | label | tipo |
|---|---|---|
| `screen` | optional | message `UIScreen` |

## ServerFolderAction

| campo | label | tipo |
|---|---|---|
| `folder_id` | required | enum `FolderTypes` |
| `person_id` | required | string |
| `custom_folder_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerForwardMessages

| campo | label | tipo |
|---|---|---|
| `targets` | repeated | message `ForwardingTarget` |
| `source_id` | optional | string |
| `chat_messages` | repeated | message `ForwardedChatMessage` |
| `mssg` | optional | string |

## ServerGetAlbum

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `album_id` | optional | string |
| `offset` | optional | int32 |
| `count` | optional | int32 |
| `album_type` | optional | enum `AlbumType` |
| `preview_size` | optional | message `PhotoSize` |
| `large_size` | optional | message `PhotoSize` |
| `highlight_new` | optional | bool |
| `photo_request` | optional | message `PhotoRequest` |
| `external_provider` | optional | enum `ExternalProviderType` |
| `game_mode` | optional | enum `GameMode` |
| `default_photo_id` | optional | string |

## ServerGetAssetsToPreload

| campo | label | tipo |
|---|---|---|
| `requested_assets` | repeated | message `AssetRequest` |

## ServerGetAstrologyCosmicConnections

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `other_user_id` | optional | string |

## ServerGetAwardableKnownForBadges

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `client_source` | optional | enum `ClientSource` |

## ServerGetBapiAccessToken

| campo | label | tipo |
|---|---|---|
| `refresh_token` | optional | string |

## ServerGetBeeKeyQrCode

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |

## ServerGetBffCollectiveChannelPost

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |
| `channel_id` | optional | int64 |

## ServerGetBffCollectiveChannelPostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerGetBffCollectiveChannelPostWithComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ServerGetBffCollectiveChannelPosts

| campo | label | tipo |
|---|---|---|
| `channel_id` | optional | int64 |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerGetBffCollectiveDiscoverySwimlanes

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetBffCollectiveInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |

## ServerGetBffCollectiveList

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetBffCollectivePost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `collective_id` | optional | string |

## ServerGetBffCollectivePostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |
| `prev_page_token` | optional | string |

## ServerGetBffCollectivePosts

| campo | label | tipo |
|---|---|---|
| `collective_id` | optional | int64 |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |
| `topic_id` | optional | int64 |

## ServerGetBffCollectivePostsList

| campo | label | tipo |
|---|---|---|
| `list_type` | optional | enum `BffCollectivePostListType` |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerGetBffDiscoveryHome

| campo | label | tipo |
|---|---|---|
| `user_field_filter` | optional | message `UserFieldFilter` |
| `category_id` | optional | int32 |

## ServerGetBffDiscoverySection

| campo | label | tipo |
|---|---|---|
| `section_id` | optional | int32 |
| `number_of_elements` | optional | int32 |
| `last_element_id` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetBillingPlan

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetBrazeAuthData

_(sem campos ou não interpretado)_

## ServerGetBumbleSpeedDatingGame

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `state` | optional | enum `BumbleSpeedDatingGameState` |
| `in_background` | optional | bool |

## ServerGetCaptcha

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `force_new` | optional | bool |
| `context` | optional | enum `ClientSource` |

## ServerGetCaptchaByContext

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `CaptchaContext` |

## ServerGetChatMessages

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |
| `offset` | optional | int32 |
| `message_id` | optional | int64 |
| `count` | optional | int32 |
| `direction` | optional | enum `TraversalDirection` (default 2) |
| `inclusive` | optional | bool |
| `chat_message_ids` | repeated | string |
| `date_modified` | optional | int64 |
| `user_ids` | repeated | string |
| `prev_page_token` | optional | string |
| `next_page_token` | optional | string |
| `conversation_type` | optional | enum `ConversationType` |
| `context` | optional | enum `ClientSource` |
| `sync_token` | optional | string |

## ServerGetChatSuggestions

| campo | label | tipo |
|---|---|---|
| `emojis` | optional | bool |
| `words` | optional | bool |
| `stickers` | optional | bool |
| `gifts` | optional | bool |
| `limit` | optional | int32 |

## ServerGetCities

| campo | label | tipo |
|---|---|---|
| `country_id` | optional | int32 |
| `region_id` | optional | int32 |

## ServerGetCity

| campo | label | tipo |
|---|---|---|
| `city_id` | optional | int32 |
| `user_id` | optional | string |
| `longitude` | optional | double |
| `latitude` | optional | double |

## ServerGetCityName

| campo | label | tipo |
|---|---|---|
| `location_id` | optional | int32 |
| `language_id` | optional | int32 |
| `longitude` | optional | double |
| `latitude` | optional | double |

## ServerGetConversationDetails

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetConversations

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `limit` | optional | int32 |
| `update_timestamp` | optional | int64 |
| `direction` | optional | enum `TraversalDirection` (default 1) |
| `last_conversation_id` | optional | string |
| `folder_filter` | repeated | enum `UserListFilter` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `conversation_types` | repeated | enum `ConversationType` |
| `search_string` | optional | string |
| `folder` | optional | enum `FolderTypes` |
| `page_token` | optional | string |
| `conversation_field_filter` | optional | message `ConversationFieldFilter` |
| `sync_token` | optional | string |
| `background_update` | optional | bool |
| `conversation_ids` | repeated | string |

## ServerGetDailyRewards

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetDatingHubExperienceDetails

| campo | label | tipo |
|---|---|---|
| `dating_hub_experience_id` | optional | string |
| `other_user` | optional | message `User` |
| `share_status` | optional | enum `DatingHubExperienceDetailsShareStatus` |
| `context` | optional | enum `ClientSource` |
| `dating_hub_category_id` | optional | string |

## ServerGetDatingHubHome

| campo | label | tipo |
|---|---|---|
| `other_user` | optional | message `User` |

## ServerGetDeepLink

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `shared_user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetDeleteAccountAlternatives

| campo | label | tipo |
|---|---|---|
| `reason_code` | optional | string |

## ServerGetDevFeature

| campo | label | tipo |
|---|---|---|
| `dev_feature` | optional | string |

## ServerGetDirectAdSettings

| campo | label | tipo |
|---|---|---|
| `contexts` | repeated | enum `ClientSource` |
| `id_list` | repeated | string |

## ServerGetEncounters

| campo | label | tipo |
|---|---|---|
| `number` | required | int32 |
| `last_person_id` | optional | string |
| `requested_person_ids` | repeated | string |
| `context` | optional | enum `ClientSource` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `return_old_search_result_along_with_user` | optional | bool |
| `requested_substitute_ids` | repeated | string |
| `exclude_user_ids` | repeated | string |
| `encounters_queue_state` | repeated | message `EncountersQueueStateItem` |
| `share_token` | optional | string |
| `feed_id` | optional | string |

## ServerGetExperienceForm

| campo | label | tipo |
|---|---|---|
| `types` | repeated | enum `ExperienceType` |
| `context` | optional | enum `ClientSource` |
| `game_mode` | optional | enum `GameMode` |

## ServerGetExternalEndpoints

| campo | label | tipo |
|---|---|---|
| `endpoint_types` | repeated | enum `ExternalEndpointType` |

## ServerGetExternalProviderImportedData

| campo | label | tipo |
|---|---|---|
| `import_id` | optional | string |
| `limit` | optional | int32 |
| `offset` | optional | int32 |
| `photo_params` | optional | message `ImportedPhotoParameters` |

## ServerGetExternalProviders

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ExternalProviderContext` |
| `referrer` | optional | enum `ClientSource` |
| `person_id` | optional | string |
| `icon_size` | optional | enum `IconSize` (default 1) |
| `single_provider` | optional | enum `ExternalProviderType` |

## ServerGetExternalWebappPaymentProviderLink

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |
| `price_token` | optional | string |
| `hp_activation_place_id` | optional | int32 |
| `context` | optional | enum `ClientSource` |
| `purchase_params` | optional | message `PurchaseTransactionSetupParams` |

## ServerGetFinalQuestionsScreen

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `other_user_id` | optional | string |

## ServerGetGiftProductList

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetHiveContent

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |
| `type` | optional | enum `HiveContentType` |

## ServerGetHiveEvent

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |
| `hive_id` | optional | string |
| `hive_event_field_filter` | repeated | enum `HiveEventFieldFilter` |

## ServerGetHiveInfo

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `id` | optional | string |

## ServerGetHiveList

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_list_id` | optional | string |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerGetHivePost

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | string |
| `hive_id` | optional | string |

## ServerGetHivePostComments

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | string |
| `hive_id` | optional | string |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |
| `prev_page_token` | optional | string |

## ServerGetHiveVideoRoomCredentials

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `conversation_id` | optional | string |

## ServerGetHiveVideoRoomStatus

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `conversation_id` | optional | string |
| `include_participants` | optional | bool |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetHives

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |
| `filter` | optional | message `HivesFilter` |

## ServerGetHivesActivity

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetIceBreakersAi

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | optional | string |

## ServerGetInstantMatchQrCode

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetInviteProviders

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `flow` | optional | enum `InviteFlow` |
| `user_id` | optional | string |
| `transaction_id` | optional | string |

## ServerGetLanguages

| campo | label | tipo |
|---|---|---|
| `language_list_type` | required | enum `LanguageListType` |
| `query` | optional | string |
| `main_only` | optional | bool |

## ServerGetLexemes

| campo | label | tipo |
|---|---|---|
| `client_version` | optional | string |
| `full_list` | optional | bool |

## ServerGetLiveVideos

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetLivestreamManagementInfo

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetLivestreamPaymentHistory

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetLivestreamRecordList

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `preferred_count` | optional | int32 |
| `page_token` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetLivestreamRecordTimeline

| campo | label | tipo |
|---|---|---|
| `stream_id` | optional | string |
| `offset_sec` | optional | int32 |
| `duration_sec` | optional | int32 |
| `inlcude_earlier_events` | optional | bool |

## ServerGetLivestreamTips

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetLocationSuggestions

| campo | label | tipo |
|---|---|---|
| `location` | optional | message `GeoLocation` |

## ServerGetMovesMakingMoves

| campo | label | tipo |
|---|---|---|
| `auto_choice` | optional | bool |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerGetMusicServices

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `top_artists_limit` | optional | int32 |
| `supported_services` | repeated | enum `ExternalProviderType` |
| `preview_image_size` | optional | message `PhotoSize` |
| `large_image_size` | optional | message `PhotoSize` |

## ServerGetNextPromoBlocks

| campo | label | tipo |
|---|---|---|
| `showed_promo_blocks` | repeated | enum `PromoBlockType` |
| `promo_block_positions` | repeated | enum `PromoBlockPosition` |
| `context` | optional | enum `ClientSource` |
| `promo_block_request_params` | repeated | message `PromoBlockRequestParams` |

## ServerGetOtpForm

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerGetPersonProfile

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `token` | optional | string |
| `context` | optional | enum `ClientSource` |
| `is_prefetch` | optional | bool |

## ServerGetPhotosStickers

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `search_string` | optional | string |
| `limit` | optional | int32 |
| `page_token` | optional | string |

## ServerGetProductExplanation

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `context` | optional | enum `ClientSource` |
| `user_id` | optional | string |
| `type` | optional | enum `ProductExplanationType` |
| `sticker_pack_id` | optional | string |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `promo_block_id` | optional | string |
| `external_id` | optional | string |
| `provider` | optional | enum `PaymentProviderType` |
| `experimental_user_id` | optional | string |

## ServerGetProductPaymentConfig

| campo | label | tipo |
|---|---|---|
| `products` | repeated | enum `PaymentProductType` |

## ServerGetProfileQualityTip

| campo | label | tipo |
|---|---|---|
| `request_id` | optional | string |
| `profile_field` | optional | message `ProfileField` |

## ServerGetProfileScore

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `push_id` | optional | string |

## ServerGetProfileSummary

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetPromoBlocks

| campo | label | tipo |
|---|---|---|
| `requested_promos` | repeated | message `SupportedPromoBlockTypes` |

## ServerGetPromotedVideo

| campo | label | tipo |
|---|---|---|
| `video_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetPromotionalUserList

| campo | label | tipo |
|---|---|---|
| `folder_id` | required | enum `FolderTypes` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `search_filter` | optional | message `PromotionalUserSearchSettings` |

## ServerGetQuestions

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `requested_status` | optional | enum `QuestionStatus` |
| `other_user_id` | optional | string |
| `limit` | optional | int32 |
| `offset` | optional | int32 |

## ServerGetQuickHelloWithChat

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetQuizMatchFlow

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetRecommendedHives

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `page_token` | optional | string |
| `preferred_count` | optional | int32 |

## ServerGetRegions

| campo | label | tipo |
|---|---|---|
| `country_id` | optional | int32 |

## ServerGetRegistrationEncounters

| campo | label | tipo |
|---|---|---|
| `search_gender` | optional | enum `SexType` |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetReportTypes

| campo | label | tipo |
|---|---|---|
| `report_type` | optional | enum `AbuseReportType` |
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetResources

| campo | label | tipo |
|---|---|---|
| `requests` | repeated | message `ResourceRequest` |

## ServerGetRewardedVideoStatuses

| campo | label | tipo |
|---|---|---|
| `rewarded_video_config_ids` | repeated | string |

## ServerGetRewardedVideos

| campo | label | tipo |
|---|---|---|
| `requests` | repeated | message `RewardedVideoRequest` |

## ServerGetSampleFaces

| campo | label | tipo |
|---|---|---|
| `limit` | optional | int32 |
| `offset` | optional | int32 |
| `search_string` | optional | string |
| `person_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `photo_id` | optional | string |

## ServerGetSearchSettings

| campo | label | tipo |
|---|---|---|
| `context_type` | optional | enum `SearchType` |
| `game_mode` | optional | enum `GameMode` |

## ServerGetSecretComments

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetSecurityCheckResult

| campo | label | tipo |
|---|---|---|
| `security_page_id` | optional | string |

## ServerGetSecurityPage

| campo | label | tipo |
|---|---|---|
| `requested_page_type` | optional | enum `SecurityPageType` |

## ServerGetSharedUser

| campo | label | tipo |
|---|---|---|
| `token` | optional | string |
| `shared_user_field_filter` | optional | message `UserFieldFilter` |
| `id` | optional | string |
| `photo_id` | optional | string |

## ServerGetSigninToken

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `biometry_type` | optional | enum `BiometryType` |

## ServerGetSocialLikeProviders

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetSocialSharingProviders

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `user_id` | optional | string |
| `photo_id` | optional | string |
| `multimedia_id` | optional | string |
| `video_id` | optional | string |
| `award_id` | optional | string |
| `supported_sharing_modes` | repeated | enum `SocialSharingMode` |
| `single_provider` | optional | enum `ExternalProviderType` |
| `default_photo_id` | optional | string |
| `url` | optional | string |
| `sharing_flow` | optional | enum `SharingFlow` |
| `stream_id` | optional | string |
| `duration_id` | optional | int32 |
| `hive_id` | optional | string |

## ServerGetStickerPacks

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetStudentEmailVerificationFlow

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetSubscribedHives

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerGetTerms

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `type` | optional | enum `TermsType` |

## ServerGetTermsByPaymentProduct

| campo | label | tipo |
|---|---|---|
| `product_type` | optional | enum `PaymentProductType` |
| `purchase_params` | optional | message `PurchaseTransactionSetupParams` |
| `terms_type` | optional | enum `TermsConditionsType` (default 0) |
| `provider_id` | optional | int32 |
| `product_uid` | optional | string |
| `connectivity_type` | optional | enum `ConnectivityType` |
| `context` | optional | enum `ClientSource` |
| `subscription_type` | optional | enum `SubscriptionType` |
| `promo_campaign_id` | optional | string |
| `unique_flow_id` | optional | string |
| `is_one_off_purchase` | optional | bool |
| `flow_id` | optional | string |
| `ignore_stored_details` | optional | bool |

## ServerGetTimeSettings

| campo | label | tipo |
|---|---|---|
| `time_settings` | optional | message `TimeSettings` |

## ServerGetTiwIdeas

| campo | label | tipo |
|---|---|---|
| `group` | optional | string |
| `offset` | optional | int32 |
| `limit` | optional | int32 |

## ServerGetTwins

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `limit` | optional | int32 |
| `offset` | optional | int32 |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerGetUrlPreview

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |

## ServerGetUser

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `token` | optional | string |
| `user_field_filter` | required | message `UserFieldFilter` |
| `client_source` | required | enum `ClientSource` |
| `is_prefetch` | optional | bool |
| `visiting_source` | optional | message `ProfileVisitingSource` |
| `default_photo_id` | optional | string |

## ServerGetUserList

| campo | label | tipo |
|---|---|---|
| `folder_id` | required | enum `FolderTypes` |
| `section_id` | optional | string |
| `offset` | optional | int32 |
| `preferred_count` | optional | int32 |
| `version` | optional | string |
| `filter` | repeated | enum `UserListFilter` |
| `search_string` | optional | string |
| `section_user_preview_image_size` | optional | message `PhotoSize` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `showed_promo_blocks` | repeated | enum `PromoBlockType` |
| `source` | optional | enum `ClientSource` |
| `force_deprecated_section_user` | optional | bool |
| `update_timestamp` | optional | int64 |
| `direction` | optional | enum `TraversalDirection` (default 1) |
| `promo_block_request_params` | repeated | message `PromoBlockRequestParams` |
| `verification_method` | optional | message `VerificationAccessObject` |
| `last_user_id` | optional | string |
| `is_for_tabbed_ui` | optional | bool |
| `section_requests` | repeated | message `ListSectionRequest` |
| `user_id` | optional | string |
| `update_user_ids` | repeated | string |
| `include_transient` | optional | bool |
| `filter_match_mode` | repeated | enum `GameMode` |
| `background_update` | optional | bool |
| `sort_timestamp` | optional | int64 |
| `stream_id` | optional | string |
| `page_token` | optional | string |
| `sync_token` | optional | string |
| `search_settings` | optional | message `SearchSettingsValues` |
| `conversation_id` | optional | string |
| `sync_triggers` | repeated | message `FolderSyncTrigger` |
| `request_number` | optional | int32 |
| `include_collections` | optional | bool |
| `sort_option` | optional | enum `FolderSortOptionType` |

## ServerGetUserSubstitute

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerGetUsers

| campo | label | tipo |
|---|---|---|
| `users_ids` | repeated | string |
| `user_field_filter` | required | message `UserFieldFilter` |
| `client_source` | required | enum `ClientSource` |
| `is_prefetch` | optional | bool |

## ServerGetVeriffSession

| campo | label | tipo |
|---|---|---|
| `manual_review` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |

## ServerGoogleImpression

| campo | label | tipo |
|---|---|---|
| `impression_data` | repeated | message `GenericParam` |
| `source` | optional | enum `ClientSource` |
| `google_version` | optional | string |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `promo_block_position` | optional | enum `PromoBlockPosition` |
| `acceptance_data` | repeated | message `GenericParam` |

## ServerHelpCenterGetQuestion

| campo | label | tipo |
|---|---|---|
| `section_id` | optional | int32 |
| `question_id` | optional | int32 |

## ServerHelpCenterGetSectionList

| campo | label | tipo |
|---|---|---|
| `platform` | optional | enum `PlatformType` |
| `filter` | optional | string |

## ServerHiveAcceptInvite

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |

## ServerHiveAddCommentToPost

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `post_id` | optional | string |
| `parent_comment_id` | optional | string |
| `text` | optional | string |

## ServerHiveCancelEvent

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |
| `hive_id` | optional | string |

## ServerHiveDeleteCommentFromPost

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `comment_id` | optional | string |

## ServerHiveDeletePost

| campo | label | tipo |
|---|---|---|
| `hive_id` | optional | string |
| `post_id` | optional | string |

## ServerHiveJoinRequest

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `id` | optional | string |

## ServerHiveJoinRequestApprove

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_join_request_id` | optional | string |

## ServerHiveJoinRequestCancel

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_join_request_id` | optional | string |

## ServerHiveJoinRequestDecline

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_join_request_id` | optional | string |

## ServerHiveLeave

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `id` | optional | string |
| `admin_user_id` | optional | string |

## ServerHiveSearchPlaces

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |

## ServerHiveUpdateAppointment

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `appointment` | optional | message `HiveAppointment` |
| `context` | optional | enum `ClientSource` |

## ServerHiveUpdateAttendingEventStatus

| campo | label | tipo |
|---|---|---|
| `event_id` | optional | string |
| `hive_id` | optional | string |
| `attending_event_status` | optional | enum `HiveEventAttendeeStatus` |

## ServerHiveUpdateBasicInfo

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `description` | optional | string |
| `context` | optional | enum `ClientSource` |
| `group_size_minimum` | optional | int32 |
| `group_size_maximum` | optional | int32 |

## ServerImageAction

| campo | label | tipo |
|---|---|---|
| `action` | required | enum `ImageAction` |
| `image_id` | optional | string |

## ServerImportProfile

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerInitSpotlight

| campo | label | tipo |
|---|---|---|
| `spotlight_server` | optional | bytes |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerInterestsAdCampaignStart

| campo | label | tipo |
|---|---|---|
| `interest_id` | optional | int32 |

## ServerInterestsGet

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `group_id` | optional | int32 |
| `offset` | optional | int32 |
| `limit` | optional | int32 |
| `order` | optional | enum `InterestSortOrder` |
| `super_group_id` | optional | enum `InterestsSuperGroupId` |

## ServerInviteContacts

| campo | label | tipo |
|---|---|---|
| `contact_imports` | repeated | message `ContactImport` |
| `context` | optional | enum `ClientSource` |
| `invite_flow` | optional | enum `InviteFlow` |
| `user_id` | optional | string |
| `photo_id` | optional | string |
| `transaction_id` | optional | string |

## ServerInviteContactsToHive

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |
| `user_ids` | repeated | string |

## ServerJoinBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |

## ServerLeaveBffCollectiveChannel

| campo | label | tipo |
|---|---|---|
| `id` | optional | int64 |

## ServerLeaveHiveVideoRoom

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `conversation_id` | optional | string |

## ServerLivestreamAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `LivestreamAction` |
| `context` | optional | enum `ClientSource` |
| `user_id` | optional | string |
| `chat_message` | optional | message `LivestreamChatMessage` |
| `streamer_field_filter` | optional | message `UserFieldFilter` |
| `chat_field_filter` | optional | message `UserFieldFilter` |
| `stream_id` | optional | string |
| `leave_reason` | optional | enum `LivestreamLeaveReason` |
| `goal` | optional | message `LivestreamGoal` |
| `include_livestream_goals` | optional | bool |
| `direction` | optional | enum `TraversalDirection` |
| `folder_id` | optional | enum `FolderTypes` |
| `section_id` | optional | string |
| `save_records` | optional | bool |
| `endpoint` | optional | message `WebSocketEndpoint` |
| `stream_id_list` | repeated | string |

## ServerLivestreamTokenPurchaseTransaction

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `product_type` | optional | enum `PaymentProductType` |

## ServerLogXpiExposures

| campo | label | tipo |
|---|---|---|
| `gates` | repeated | message `XpiGateExposure` |
| `experiments` | repeated | message `XpiExperimentExposure` |

## ServerLoginByPassword

| campo | label | tipo |
|---|---|---|
| `user` | optional | string |
| `password` | optional | string |
| `user_id` | optional | string |
| `remember_me` | optional | bool |
| `signin_hash` | optional | string |
| `phone_prefix` | optional | string |
| `phone` | optional | string |
| `stats_data` | optional | string |
| `screen_context` | optional | message `ScreenContext` |
| `secret_token` | optional | string |
| `login_hash` | optional | string |

## ServerMopubImpression

| campo | label | tipo |
|---|---|---|
| `impression_json` | optional | string |
| `source` | optional | enum `ClientSource` |
| `mopub_version` | optional | string |

## ServerMovePhoto

| campo | label | tipo |
|---|---|---|
| `source_photo_id` | optional | string |
| `destination_album_id` | optional | string |
| `destination_album_type` | optional | enum `AlbumType` |
| `put_before_photo_id` | optional | string |
| `put_after_photo_id` | optional | string |
| `source_photo_id_list` | repeated | string |

## ServerMultiAppStats

| campo | label | tipo |
|---|---|---|
| `stats` | repeated | message `ServerAppStats` |

## ServerMultiUploadPhoto

| campo | label | tipo |
|---|---|---|
| `photos` | repeated | message `UploadedPhoto` |
| `album_type` | optional | enum `AlbumType` |
| `context` | optional | enum `ClientSource` |
| `related_feature` | optional | enum `FeatureType` |
| `whole_albums` | repeated | message `UploadedAlbum` |
| `photos_to_replace` | repeated | string |
| `requested_by_user_id` | optional | string |
| `game_mode` | optional | enum `GameMode` |
| `screen_context` | optional | message `ScreenContext` |

## ServerMultipleEncountersVotes

| campo | label | tipo |
|---|---|---|
| `votes` | repeated | message `ServerEncountersVote` |

## ServerMusicAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `MusicAction` |
| `provider_type` | optional | enum `ExternalProviderType` |
| `context` | optional | enum `ClientSource` |
| `artist_id` | optional | string |

## ServerOfferAction

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `type` | optional | enum `OfferActionType` |
| `offer_id` | optional | string |
| `user_id` | optional | string |
| `voucher` | optional | string |

## ServerOpenChat

| campo | label | tipo |
|---|---|---|
| `chat_instance_id` | required | string |
| `last_modified` | optional | int64 |
| `folder_id` | optional | enum `FolderTypes` |
| `multimedia_preview_image_size` | optional | message `PhotoSize` |
| `multimedia_large_image_size` | optional | message `PhotoSize` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `message_count` | optional | int32 |
| `initial_screen_user_field_filter` | optional | message `UserFieldFilter` |
| `context` | optional | enum `ClientSource` |
| `conversation_id` | optional | string |
| `user_type` | optional | enum `UserType` |
| `conversation_field_filter` | optional | message `ConversationFieldFilter` |
| `conversation_type` | optional | enum `ConversationType` |
| `message_id` | optional | string |
| `allow_consume_chat_unblocker` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |

## ServerOpenMessenger

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `contacts_user_field_filter` | optional | message `UserFieldFilter` |
| `chat_user_field_filter` | optional | message `UserFieldFilter` |
| `initial_screen_user_field_filter` | optional | message `UserFieldFilter` |
| `context` | optional | enum `ClientSource` |
| `section_requests` | repeated | message `ListSectionRequest` |
| `folder_id` | optional | enum `FolderTypes` |
| `filter` | repeated | enum `UserListFilter` |

## ServerOtpPushNotification

| campo | label | tipo |
|---|---|---|
| `pin` | optional | string |

## ServerPasskeyAuthorizationCancel

| campo | label | tipo |
|---|---|---|
| `reason` | optional | string |
| `error` | optional | string |

## ServerPasskeyAuthorizationCredential

| campo | label | tipo |
|---|---|---|
| `response_json` | optional | string |
| `credential_id` | optional | string |
| `signature` | optional | string |
| `user_id` | optional | string |
| `authenticator_data_raw` | optional | string |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerPasskeyAuthorizationStart

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerPasskeyRegistrationCancel

| campo | label | tipo |
|---|---|---|
| `reason` | optional | string |
| `error` | optional | string |

## ServerPasskeyRegistrationCredential

| campo | label | tipo |
|---|---|---|
| `response_json` | optional | string |
| `credential_id` | optional | string |
| `attestation_object_raw` | optional | string |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerPasskeyRegistrationStart

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerPaymentProviderBanks

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | int32 |

## ServerPaymentUnsubscribe

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SubscriptionType` |
| `reason_id` | optional | string |
| `comment` | optional | string |
| `client_unsubscribe_alternative_supported` | optional | bool |

## ServerPersonProfileEditForm

| campo | label | tipo |
|---|---|---|
| `type` | repeated | enum `ProfileOptionType` |
| `unit_type` | optional | enum `Unit` (default 0) |
| `game_mode` | optional | enum `GameMode` |
| `context` | optional | enum `ClientSource` |
| `profile_field_id` | optional | string |
| `section_type` | optional | enum `UserSectionType` |

## ServerPhotoBlurChoice

| campo | label | tipo |
|---|---|---|
| `accepted_photo_ids` | repeated | string |
| `rejected_photo_ids` | repeated | string |

## ServerProductListEvent

| campo | label | tipo |
|---|---|---|
| `event_type` | optional | enum `ProductListEventType` |
| `original_request` | optional | message `ProductRequest` |
| `original_purchase_request` | optional | message `PurchaseTransactionSetup` |

## ServerPublishHive

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `screen_context` | optional | message `ScreenContext` |

## ServerQuizGetUpdate

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `game_state` | optional | message `QuizState` |

## ServerQuizSendUpdate

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `game_state` | optional | message `QuizState` |

## ServerQuizSetRoundReady

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `is_ready` | optional | bool |

## ServerQuizStartGame

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `call_id` | optional | string |

## ServerQuizStopGame

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |

## ServerRateLivestream

| campo | label | tipo |
|---|---|---|
| `stream_id` | optional | string |
| `rating` | optional | int32 |

## ServerRateSecretComments

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `rating` | optional | enum `SecretCommentRating` |
| `context` | optional | enum `ClientSource` |

## ServerRegistration

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `gender` | optional | enum `SexType` |
| `dob` | optional | string |
| `tiw_phrase_id` | optional | int32 |
| `password` | optional | string |
| `prefer_male` | optional | bool |
| `prefer_female` | optional | bool |
| `invite_id` | optional | string |
| `app_id` | optional | string |
| `user_id` | optional | string |
| `email` | optional | string |
| `phone` | optional | string |
| `location_id` | optional | int32 |
| `phone_confirmed` | optional | bool |
| `phone_prefix` | optional | string |
| `register_for_user` | optional | string |
| `context` | optional | enum `ClientSource` |
| `marketing_subscription` | optional | bool |
| `register_for_stream_id` | optional | string |
| `stats_data` | optional | string |

## ServerRemoveHiveMembers

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `hive_id` | optional | string |
| `user_ids` | repeated | string |

## ServerReportActivtyCounters

| campo | label | tipo |
|---|---|---|
| `counters` | repeated | message `ActivityCounter` |

## ServerReportClientIntegration

| campo | label | tipo |
|---|---|---|
| `provider_type` | optional | enum `ExternalProviderType` |
| `is_connected` | optional | bool |
| `callback_parameters` | optional | string |

## ServerReportMissingOption

| campo | label | tipo |
|---|---|---|
| `field_id` | optional | string |
| `value` | optional | string |

## ServerReportNetworkInfo

| campo | label | tipo |
|---|---|---|
| `client_network_info` | optional | message `ClientNetworkInfo` |
| `external_network_info` | optional | message `ExternalNetworkInfo` |
| `content_url` | optional | string |
| `id` | optional | string |
| `upload_host_info` | optional | message `ExternalNetworkInfo` |
| `upload_response` | optional | bytes |
| `upload_url` | optional | string |
| `type` | optional | enum `NetworkInfoType` |

## ServerReportSecretComment

| campo | label | tipo |
|---|---|---|
| `comment_id` | optional | string |
| `person_id` | optional | string |
| `set_flag` | optional | bool |

## ServerRequestAlbumAccess

| campo | label | tipo |
|---|---|---|
| `person_id` | required | string |
| `album_id` | required | string |
| `album_type` | optional | enum `AlbumType` |

## ServerRequestAlbumAccessLevel

| campo | label | tipo |
|---|---|---|
| `person_id` | required | string |
| `album_id` | optional | string |
| `album_type` | optional | enum `AlbumType` |

## ServerRequestPicture

| campo | label | tipo |
|---|---|---|
| `picture_uri` | required | string |
| `short_id` | optional | string |
| `respond_if_not_found` | optional | bool |
| `preferred_width` | optional | int32 |
| `preferred_height` | optional | int32 |

## ServerRequestVerification

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `user_id` | optional | string |
| `verification_object` | optional | message `VerificationAccessObject` |

## ServerResIcrSubmitAppeal

| campo | label | tipo |
|---|---|---|
| `decision_id` | optional | string |

## ServerResetPassword

| campo | label | tipo |
|---|---|---|
| `flow_type` | optional | enum `ResetPasswordFlowType` |

## ServerResponseInvalidStats

| campo | label | tipo |
|---|---|---|
| `message_bytes` | optional | bytes |
| `type` | optional | enum `ServerMessageInvalidType` (default 1) |
| `error_code` | optional | string |
| `invalid_field_path` | optional | string |
| `invalid_field_value` | optional | string |
| `additional_data` | repeated | string |

## ServerRestorePurchases

| campo | label | tipo |
|---|---|---|
| `apple_receipt_data` | optional | message `AppleReceiptData` |

## ServerRevealProfile

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerReviewEnhancedPhotos

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerReviewUserInput

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `text` | optional | string |
| `screen_context` | optional | message `ScreenContext` |
| `photo_id` | optional | string |

## ServerSaveAnswer

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `question_id` | optional | int32 |
| `answer_id` | optional | int32 |
| `other_user_id` | optional | string |
| `last_answer` | optional | bool |

## ServerSaveBillingEmail

| campo | label | tipo |
|---|---|---|
| `email` | optional | string |
| `token` | optional | string |

## ServerSaveMovesMakingMovesChoice

| campo | label | tipo |
|---|---|---|
| `choice_id` | optional | int32 |
| `auto_choice` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |

## ServerSaveSearchSettings

| campo | label | tipo |
|---|---|---|
| `context_type` | optional | enum `SearchType` |
| `settings` | optional | message `SearchSettingsValues` |
| `extended_settings` | optional | message `ExtendedSearchSettings` |
| `encounters_request` | optional | message `EncountersRequest` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `context` | optional | enum `ClientSource` |
| `game_mode` | optional | enum `GameMode` |
| `reset` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |
| `search_interest_form` | optional | message `SearchInterestForm` |
| `opt_out_filter_relaxation` | optional | bool |

## ServerSaveSourcepointConsent

| campo | label | tipo |
|---|---|---|
| `consent_data` | repeated | message `GenericParam` |
| `sdk_version` | optional | message `SdkVersion` |
| `consent_string` | optional | string |

## ServerSaveUser

| campo | label | tipo |
|---|---|---|
| `user` | optional | message `User` |
| `save_field_filter` | optional | message `UserFieldFilter` |
| `return_field_filter` | optional | message `UserFieldFilter` |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerScreenStoryFlowAction

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |
| `action` | optional | enum `ActionType` |
| `context` | optional | enum `ClientSource` |
| `id` | optional | string |
| `token` | optional | string |

## ServerSearchHives

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerSearchInterests

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `search_string` | optional | string |
| `page_token` | optional | string |
| `count` | optional | int32 |
| `group_id` | optional | int32 |

## ServerSearchLocations

| campo | label | tipo |
|---|---|---|
| `query` | optional | string |
| `limit` | optional | int32 |
| `with_regions` | optional | bool |
| `with_countries` | optional | bool |
| `context` | optional | enum `ClientSource` |
| `within_country` | optional | message `Country` |

## ServerSectionUserAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `SectionActionType` |
| `folder_id` | optional | enum `FolderTypes` |
| `user_list` | repeated | message `SectionUserActionList` |
| `context` | optional | enum `ClientSource` |
| `place_id` | optional | string |
| `verification_method` | optional | message `VerificationAccessObject` |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerSecurityAction

| campo | label | tipo |
|---|---|---|
| `security_page_id` | optional | string |
| `action` | optional | enum `SecurityActionType` |

## ServerSecurityCheck

| campo | label | tipo |
|---|---|---|
| `security_page_id` | optional | string |
| `value` | optional | string |
| `auth_credentials` | optional | message `ExternalProviderSecurityCredentials` |

## ServerSendAgeSignal

| campo | label | tipo |
|---|---|---|
| `isUnder18` | optional | bool |

## ServerSendAntiGhosting

| campo | label | tipo |
|---|---|---|
| `continue_conversation` | optional | bool |
| `chat_id` | optional | string |

## ServerSendArkoseEncryptedData

| campo | label | tipo |
|---|---|---|
| `country_id` | optional | string |
| `phone` | optional | string |
| `email` | optional | string |
| `auth_method` | optional | enum `ExternalProviderType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerSendArkoseToken

| campo | label | tipo |
|---|---|---|
| `token` | optional | string |
| `phone_number` | optional | string |
| `phone_prefix` | optional | string |
| `auth_method` | optional | enum `ExternalProviderType` |
| `screen_context` | optional | message `ScreenContext` |
| `error_type` | optional | enum `ArkoseErrorType` |
| `error_info` | optional | string |

## ServerSendBlockReason

| campo | label | tipo |
|---|---|---|
| `reason_id` | optional | int32 |
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerSendForgotPassword

| campo | label | tipo |
|---|---|---|
| `login` | optional | string |
| `phone_prefix` | optional | string |
| `phone_number` | optional | string |
| `source_screen` | optional | enum `UIScreenType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerSendMobileAppLink

| campo | label | tipo |
|---|---|---|
| `phone_number` | optional | string |
| `phone_prefix` | optional | string |
| `ref_value` | optional | string |
| `context` | optional | enum `ClientSource` |
| `user_id` | optional | string |

## ServerSendMultipleChatMessages

| campo | label | tipo |
|---|---|---|
| `chat_messages` | repeated | message `ChatMessage` |

## ServerSendReaction

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `reaction` | optional | message `Reaction` |
| `user_id` | optional | string |

## ServerSendUnmatchReason

| campo | label | tipo |
|---|---|---|
| `reason_id` | optional | int32 |
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerSendUserReport

| campo | label | tipo |
|---|---|---|
| `report_type_id` | required | string |
| `person_id` | required | string |
| `comment` | optional | string |
| `block_user` | optional | bool |
| `photo_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `message_id` | optional | string |
| `message_id_list` | repeated | string |
| `email` | optional | string |
| `stream_id` | optional | string |
| `report_type` | optional | enum `AbuseReportType` |
| `conversation_id` | optional | string |
| `object_type` | optional | enum `ReportedObjectType` |
| `object_id` | optional | string |
| `report_subtype_id` | optional | int32 |
| `is_feedback_limit_applied` | optional | bool |
| `collectives_content_type` | optional | enum `CollectivesContentType` |
| `post_id` | optional | int64 |
| `comment_id` | optional | int64 |
| `reply_id` | optional | int64 |
| `hive_id` | optional | string |
| `hives_content_type` | optional | enum `HivesContentType` |
| `hive_post_id` | optional | string |
| `hive_comment_id` | optional | string |
| `hive_reply_id` | optional | string |
| `hive_event_id` | optional | string |
| `report_reason_uids` | repeated | string |

## ServerSetVerificationAccessRestrictions

| campo | label | tipo |
|---|---|---|
| `method` | optional | message `VerificationAccessObject` |
| `access_type` | optional | enum `VerificationAccess` |

## ServerSocialShare

| campo | label | tipo |
|---|---|---|
| `shareable_object_id` | optional | string |
| `providers` | repeated | enum `ExternalProviderType` |

## ServerSocketPushAcknowledgement

| campo | label | tipo |
|---|---|---|
| `pushes` | repeated | message `SocketPushInfo` |

## ServerSourcepointInitialize

| campo | label | tipo |
|---|---|---|
| `consent_string` | optional | string |
| `jurisdiction` | optional | enum `ConsentJurisdictionType` |

## ServerSourcepointReshowConsent

| campo | label | tipo |
|---|---|---|
| `reshow_immediately` | optional | bool |

## ServerStartBffCollectiveBroadcast

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ServerStartDocumentPhotoVerification

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerStartExternalProviderImport

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `auth_credentials` | optional | message `ExternalProviderSecurityCredentials` |
| `start_contact_import_data` | optional | message `StartContactImport` |
| `start_photo_import_data` | optional | message `StartPhotoImport` |
| `allow_cache` | optional | bool |
| `limit` | optional | int32 |
| `promo_block_type` | optional | enum `PromoBlockType` |
| `follow_import_data` | optional | message `FollowImportData` |
| `force_new_import` | optional | bool |
| `experience_import_data` | optional | message `ExperienceImport` |

## ServerStartExternalPurchase

| campo | label | tipo |
|---|---|---|
| `payment_provider` | optional | enum `PaymentProviderType` |
| `token` | optional | string |

## ServerStartIdVerification

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `context_screen` | optional | enum `UIScreenType` |

## ServerStartPhotoVerification

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `context_screen` | optional | enum `UIScreenType` |

## ServerStartProfileQualityWalkthrough

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `profile_option` | optional | enum `ProfileOptionType` |
| `visiting_source` | optional | enum `ClientSource` |
| `profile_quality_walkthrough_step` | optional | enum `ProfileQualityWalkthroughStep` |
| `flow_id` | optional | string |
| `screen_context` | optional | message `ScreenContext` |

## ServerStartSecurityWalkthrough

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## ServerStopBffCollectiveBroadcast

| campo | label | tipo |
|---|---|---|
| `post_id` | optional | int64 |

## ServerStopLiveLocationSharing

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `live_location_id` | optional | string |

## ServerSubmitEmail

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `email_address` | optional | string |
| `subscribe_to_marketing` | optional | bool |
| `screen_context` | optional | message `ScreenContext` |

## ServerSubmitEnhancedPhotoDecision

| campo | label | tipo |
|---|---|---|
| `task_id` | optional | string |
| `accepted` | optional | bool |

## ServerSubmitPhoneNumber

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `flow` | optional | enum `PhoneCheckFlow` |
| `phone` | optional | string |
| `phone_prefix` | optional | string |
| `country_id` | optional | string |
| `stats_data` | optional | string |
| `screen_context` | optional | message `ScreenContext` |
| `reset` | optional | bool |

## ServerSubmitQuizMatchAnswers

| campo | label | tipo |
|---|---|---|
| `flow_id` | optional | string |
| `questions` | repeated | message `QuizMatchQuestion` |

## ServerSubmitReferralCode

| campo | label | tipo |
|---|---|---|
| `code` | optional | string |

## ServerSubmitStudentEmail

| campo | label | tipo |
|---|---|---|
| `email` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerSubmitSurveyAnswer

| campo | label | tipo |
|---|---|---|
| `context` | optional | message `ScreenContext` |
| `id` | optional | string |
| `text_answer` | optional | string |

## ServerSubscribeToSecretComments

| campo | label | tipo |
|---|---|---|
| `person_id` | optional | string |
| `subscribe` | optional | bool |

## ServerSwitchPhoneVerificationFlow

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `context_screen` | optional | enum `UIScreenType` |
| `switch_to` | optional | enum `PhoneVerificationFlowType` |
| `screen_context` | optional | message `ScreenContext` |

## ServerSwitchProfileMode

| campo | label | tipo |
|---|---|---|
| `game_mode` | optional | enum `GameMode` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerSwitchRegistrationLogin

| campo | label | tipo |
|---|---|---|
| `email` | optional | string |
| `phone` | optional | string |
| `phone_prefix` | optional | string |
| `marketing_subscription` | optional | bool |

## ServerSyncInstantPaywalls

| campo | label | tipo |
|---|---|---|
| `cached_paywalls` | repeated | message `ProductRequest` |

## ServerTestNextGenService

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |

## ServerUnitedFriendsAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `UnitedFriendsActionType` |
| `friends` | repeated | message `UnitedFriend` |

## ServerUnlinkExternalProvider

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | string |
| `type` | optional | enum `ExternalProviderType` |
| `context` | optional | enum `ExternalProviderContext` |
| `screen_context` | optional | message `ScreenContext` |
| `client_source` | optional | enum `ClientSource` |

## ServerUpdateAskMeAboutHint

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `hint_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `action` | optional | enum `ActionType` |

## ServerUpdateChatPrivateDetector

| campo | label | tipo |
|---|---|---|
| `enable` | optional | bool |
| `chat_instance_id` | optional | string |

## ServerUpdateHive

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `description` | optional | string |
| `visibility` | optional | enum `HiveVisibility` |
| `interests_ids` | repeated | int32 |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |
| `user_ids` | repeated | string |
| `hive_image` | optional | message `HiveImage` |
| `appointment` | optional | message `HiveAppointment` |
| `group_size_minimum` | optional | int32 |
| `group_size_maximum` | optional | int32 |

## ServerUpdateLocation

| campo | label | tipo |
|---|---|---|
| `location` | repeated | message `GeoLocation` |
| `cell_id` | repeated | message `CellID` |
| `android_wifis` | repeated | message `AndroidWifi` |
| `current_timestamp` | optional | int64 |
| `bluetooth_info` | repeated | message `BluetoothInfo` |
| `is_live` | optional | bool |
| `context` | optional | enum `ClientSource` |
| `screen_context` | optional | message `ScreenContext` |

## ServerUpdateSession

| campo | label | tipo |
|---|---|---|
| `affiliate` | optional | string |
| `apsToken` | optional | string |
| `device_regid` | optional | string |
| `ms_push_channel_uri` | optional | string |
| `user_id` | optional | string |
| `my_bluetooth_info` | optional | message `BluetoothInfo` |
| `web_push_config` | optional | message `WebPushConfig` |
| `advertising_id` | optional | string |
| `hotpanel_session_id` | optional | string |
| `connection_info` | optional | message `ConnectionInfo` |
| `google_advertising_limited_ad_tracking` | optional | bool |
| `client_check_results` | repeated | message `ClientCheckResult` |
| `appstore_currency` | optional | string |
| `appstore_country` | optional | string |
| `background_session` | optional | bool |
| `voip_push_token` | optional | string |
| `webrtc_client_state` | optional | enum `WebrtcClientState` |
| `device_info` | optional | message `DeviceInfo` |
| `google_iap_sku_name` | optional | string |
| `google_iap_sku_price` | optional | string |
| `google_iap_sku_currency` | optional | string |
| `google_iap_sku_price_micros` | optional | int64 |
| `google_services_status` | optional | int32 |
| `google_billing_country` | optional | message `GoogleBillingCountry` |

## ServerUpdateShareDate

| campo | label | tipo |
|---|---|---|
| `contact_user_id` | optional | string |
| `time` | optional | string |
| `location_suggestion` | optional | message `LocationSuggestion` |
| `action` | optional | enum `ActionType` |

## ServerUploadPhoto

| campo | label | tipo |
|---|---|---|
| `album_id` | optional | string |
| `photo` | optional | bytes |
| `photo_source` | optional | enum `PhotoSourceType` |
| `guid` | optional | string |
| `upload_trigger` | optional | enum `FeatureType` |
| `photo_to_replace` | optional | string |
| `photo_id` | optional | string |
| `external_provider_photo_source` | optional | enum `ExternalProviderType` |
| `context` | optional | enum `ClientSource` |
| `preview_photo_size` | optional | message `PhotoSize` |
| `album_type` | optional | enum `AlbumType` |
| `requested_by_user_id` | optional | string |
| `game_mode` | optional | enum `GameMode` |
| `screen_context` | optional | message `ScreenContext` |
| `clip_metadata` | optional | message `ClipMetadata` |
| `video_frame` | optional | message `FloatRectangle` |

## ServerUserAction

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `action_type` | optional | enum `UserActionType` |
| `client_source` | optional | enum `ClientSource` |
| `user_field_filter` | optional | message `UserFieldFilter` |
| `stat_user_source` | optional | enum `StatUserSource` |
| `stat_user_view` | optional | enum `StatUserView` |

## ServerUserRemoveVerify

| campo | label | tipo |
|---|---|---|
| `verification_type` | required | enum `UserVerificationMethodType` |
| `external_provider_type` | optional | enum `ExternalProviderType` |
| `show_confirmation_if_verification_lost` | optional | bool |

## ServerUserSubstituteAction

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `action` | optional | enum `UserSubstituteActionType` |

## ServerUserVerifiedGet

| campo | label | tipo |
|---|---|---|
| `context_user_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `type` | optional | enum `UserVerificationMethodType` |

## ServerUserVerify

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserVerificationMethodType` |
| `phone_number` | optional | string |
| `pin_code` | optional | string |
| `phone_pin_request` | optional | bool |
| `external_provider_details` | optional | message `ExternalProviderSecurityCredentials` |
| `switch_phone_number_verification_type` | optional | enum `PhoneNumberVerificationType` |
| `phone_prefix` | optional | string |
| `reset` | optional | bool |
| `photo_id` | optional | string |
| `verify_for_user` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerValidatePhoneNumber

| campo | label | tipo |
|---|---|---|
| `phone_prefix` | optional | string |
| `phone` | optional | string |
| `context` | optional | enum `ClientSource` |
| `country_id` | optional | string |
| `screen_context` | optional | message `ScreenContext` |

## ServerValidatePurchase

| campo | label | tipo |
|---|---|---|
| `transaction_id` | optional | string |
| `validation_url` | optional | string |

## ServerValidateUserField

| campo | label | tipo |
|---|---|---|
| `field_type` | optional | enum `UserField` |
| `value` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerVideoConferenceBroadcastStart

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |

## ServerVideoConferenceBroadcastStop

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |

## ServerVideoConferenceJoinAttempt

| campo | label | tipo |
|---|---|---|
| `conversation_id` | optional | string |

## ServerWarningAcknowledged

| campo | label | tipo |
|---|---|---|
| `screen_context` | optional | message `ScreenContext` |

## ServerWatchLiveLocation

| campo | label | tipo |
|---|---|---|
| `security_token` | optional | string |

## ServerWebrtcCallHeartbeat

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |
| `video_framerate` | optional | int32 |
| `video_bitrate` | optional | int32 |
| `audio_bitrate` | optional | int32 |
| `kbytes_sent_video` | optional | int32 |
| `kbytes_sent_audio` | optional | int32 |
| `packets_sent` | optional | int32 |
| `packets_lost` | optional | int32 |
| `audio_codec` | optional | string |
| `video_codec` | optional | string |
| `is_tcp` | optional | bool |
| `is_relayed` | optional | bool |
| `video_width` | optional | int32 |
| `video_height` | optional | int32 |
| `audio_packets_sent` | optional | int32 |
| `audio_packets_lost` | optional | int32 |
| `video_packets_sent` | optional | int32 |
| `video_packets_lost` | optional | int32 |
| `local_candidate_type` | optional | enum `ICECandidateType` |
| `remote_candidate_type` | optional | enum `ICECandidateType` |

## ServerWebrtcGetCallState

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |

## ServerWebrtcGetCancelCall

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |

## ServerWebrtcGetStartCall

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |
| `user_field_filter` | optional | message `UserFieldFilter` |

## ServerWebrtcStartCall

| campo | label | tipo |
|---|---|---|
| `user_id` | optional | string |
| `context` | optional | enum `ClientSource` |
| `enable_video` | optional | bool |
| `enable_audio` | optional | bool |
| `enabled_streams` | optional | message `WebrtcEnabledStreams` |
| `call_type` | optional | enum `CallType` |

## ServerWouldYouRatherGameAction

| campo | label | tipo |
|---|---|---|
| `action` | optional | enum `WouldYouRatherAction` |
| `game_id` | optional | string |
| `question_id` | optional | int32 |
| `answer_id` | optional | int32 |
| `reaction` | optional | string |
| `context` | optional | enum `ClientSource` |

## ServerXpiEvaluate

| campo | label | tipo |
|---|---|---|
| `gates` | repeated | message `XpiEvaluateRequestEntry` |
| `experiments` | repeated | message `XpiEvaluateRequestEntry` |

## Sexuality

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `name` | optional | string |

## ShareInfo

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |
| `image_url` | optional | string |
| `sharer_user_id` | optional | string |
| `share_token` | optional | string |
| `header` | optional | string |

## SharingStats

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | string |
| `sharing_stats_type` | optional | enum `SharingStatsType` |
| `context` | optional | enum `ClientSource` |
| `uid` | optional | string |
| `promoted_video_id` | optional | string |
| `provider_type` | optional | enum `ExternalProviderType` |
| `multimedia_id` | optional | string |
| `video_provider_type` | optional | enum `PromoVideoProviderType` |
| `photo_id` | optional | string |
| `sharing_flow` | optional | enum `SharingFlow` |

## ShowMobileAppOvlStats

| campo | label | tipo |
|---|---|---|
| `ref_value` | optional | string |

## Slider

| campo | label | tipo |
|---|---|---|
| `min_value` | optional | int32 |
| `max_value` | optional | int32 |
| `step` | optional | int32 |
| `min_range` | optional | int32 |
| `is_left_adjustable` | optional | bool |
| `unit_type` | optional | enum `Unit` (default 0) |
| `fixed_values` | repeated | message `SliderFixedValue` |
| `gap_settings` | repeated | message `SliderGapSettings` |

## SliderFixedValue

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `value` | optional | string |
| `position` | optional | int32 |

## SliderGapSettings

| campo | label | tipo |
|---|---|---|
| `value` | optional | int32 |
| `min_gap` | optional | int32 |

## SliderValue

| campo | label | tipo |
|---|---|---|
| `start` | optional | int32 |
| `fixed_start` | optional | string |
| `end` | optional | int32 |
| `fixed_end` | optional | string |

## SnapCameraFeatureConfig

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `group_ids` | repeated | string |

## SocialLikeProvider

| campo | label | tipo |
|---|---|---|
| `service` | optional | enum `ExternalProviderType` |
| `count` | optional | string |
| `url` | optional | string |
| `locale` | optional | string |
| `title` | optional | string |
| `text` | optional | string |
| `image` | optional | string |
| `application_id` | optional | string |
| `account_id` | optional | string |
| `youtube_channel` | optional | string |
| `twitter_related` | optional | string |
| `vkontakte_page_id` | optional | string |

## SocialNetworkInfo

| campo | label | tipo |
|---|---|---|
| `external_provider` | optional | message `ExternalProvider` |
| `url` | optional | string |
| `handle` | optional | string |

## SocialSharingProvider

| campo | label | tipo |
|---|---|---|
| `sharing_description` | optional | string |
| `sharing_url` | optional | string |
| `sharing_images` | repeated | string |
| `external_provider_details` | optional | message `ExternalProvider` |
| `display_images` | repeated | string |
| `sharing_videos` | repeated | string |
| `display_string` | repeated | string |
| `sharing_page_url` | optional | string |
| `is_server_side` | optional | bool |
| `sharing_header` | optional | string |
| `use_native_sharing` | optional | bool |
| `is_selected` | optional | bool |

## SocketPushInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `MessageType` |
| `id` | optional | string |
| `extended_context` | optional | message `RedirectPage` |
| `user_id` | optional | string |

## SourcePointGppConfig

| campo | label | tipo |
|---|---|---|
| `covered_transaction` | optional | enum `GppConfigOptionType` |
| `opt_out_option_mode` | optional | enum `GppConfigOptionType` |
| `service_provider_mode` | optional | enum `GppConfigOptionType` |

## SourcePointPrivacyManagerConfig

| campo | label | tipo |
|---|---|---|
| `account_id` | optional | int64 |
| `property_name` | optional | string |
| `property_id` | optional | int64 |
| `gdpr_id` | optional | string |
| `ccpa_id` | optional | string |
| `gpp_config` | optional | message `SourcePointGppConfig` |
| `sdk_message_timeout_ms` | optional | int64 |
| `client_global_timeout_ms` | optional | int64 |
| `ccpa_idfa_rejected_id` | optional | string |
| `must_clear_consent_cache` | optional | bool |
| `usnat_id` | optional | string |
| `global_enterprise_id` | optional | string |

## Sponsor

| campo | label | tipo |
|---|---|---|
| `description` | optional | string |

## SponsoredInterestCampaign

| campo | label | tipo |
|---|---|---|
| `interest` | optional | message `Interest` |
| `promos` | repeated | message `PromoBlock` |

## SponsoredOpeningMoveCampaign

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `promos` | repeated | message `PromoBlock` |

## SpotlightCommand

| campo | label | tipo |
|---|---|---|
| `items` | repeated | message `SpotlightCommandItem` |

## SpotlightCommandItem

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `SpotlightCommandItemType` |
| `scroll` | optional | message `SpotlightScroll` |
| `add` | optional | message `SpotlightDiffAdd` |
| `remove` | optional | message `SpotlightDiffRemove` |
| `update` | optional | message `SpotlightDiffUpdate` |
| `full_state` | optional | message `SpotlightFullState` |

## SpotlightDiffAdd

| campo | label | tipo |
|---|---|---|
| `after_spotlight_id` | required | int64 |
| `user` | repeated | message `SectionUser` |
| `user_list` | repeated | message `User` |

## SpotlightDiffRemove

| campo | label | tipo |
|---|---|---|
| `spotlight_id` | required | int64 |

## SpotlightDiffUpdate

| campo | label | tipo |
|---|---|---|
| `changed_data` | required | message `SectionUser` |
| `user_list` | repeated | message `User` |

## SpotlightFullState

| campo | label | tipo |
|---|---|---|
| `user` | repeated | message `SectionUser` |
| `user_list` | repeated | message `User` |

## SpotlightScroll

| campo | label | tipo |
|---|---|---|
| `spotlight_id` | required | int64 |

## SpotlightServerData

| campo | label | tipo |
|---|---|---|
| `server_id` | required | string |
| `city_id` | required | int32 |
| `lang_id` | required | int32 |
| `platform_id` | optional | int32 |
| `rating` | optional | double |
| `male_tolerance` | optional | double |
| `female_tolerance` | optional | double |
| `gender` | optional | int32 |
| `revision_id` | optional | int32 |
| `max_bets` | optional | int32 |

## SpotlightStats

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SpotlightStatsType` |

## SppPurchaseStatistic

| campo | label | tipo |
|---|---|---|
| `source_feature` | optional | enum `FeatureType` |
| `purchase_complete` | optional | bool |

## StarRatingStats

| campo | label | tipo |
|---|---|---|
| `dismissed` | optional | bool |
| `shared` | optional | bool |

## StartContactImport

| campo | label | tipo |
|---|---|---|
| `contact` | repeated | message `PhonebookContact` |
| `flow` | optional | enum `FriendsImportFlow` |
| `person_id` | optional | string |
| `get_all_imported` | optional | bool |
| `invite_channel` | optional | enum `InviteChannel` |
| `invite_flow` | optional | enum `InviteFlow` |

## StartPaywall

| campo | label | tipo |
|---|---|---|
| `selected_product` | optional | string |
| `payment_token` | optional | string |
| `product_request` | optional | message `ProductRequest` |
| `hp_activation_place_id` | optional | int32 |

## StartPhotoImport

| campo | label | tipo |
|---|---|---|
| `album_type` | optional | enum `AlbumType` |
| `all_albums` | optional | bool |

## StartupSettings

| campo | label | tipo |
|---|---|---|
| `providers` | repeated | message `ExternalStatsProvider` |
| `sdk_integrations` | repeated | message `SdkIntegration` |

## Sticker

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `image_id` | optional | string |
| `format` | optional | enum `ImageFormat` |
| `sticker_pack_id` | optional | string |
| `animation` | optional | string |
| `animation_format` | optional | enum `AnimationFormat` |
| `width` | optional | int32 |
| `height` | optional | int32 |

## StickerPack

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `name` | optional | string |
| `image_url` | optional | string |
| `stickers` | repeated | message `Sticker` |
| `unlock_feature` | optional | message `ApplicationFeature` |
| `unlock_promo` | optional | message `PromoBlock` |

## StreamNetworkStats

| campo | label | tipo |
|---|---|---|
| `tx_kbytes` | optional | int32 |
| `rx_kbytes` | optional | int32 |
| `tx_bitrate` | optional | int32 |
| `rx_bitrate` | optional | int32 |
| `tx_packets` | optional | int32 |
| `rx_packets` | optional | int32 |
| `tx_packets_lost` | optional | int32 |
| `rx_packets_lost` | optional | int32 |

## String

| campo | label | tipo |
|---|---|---|
| `value` | optional | string |

## StudentEmailVerificationScreen

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `StudentEmailVerificationScreenType` |
| `id` | optional | string |
| `ui` | repeated | message `UIElement` |

## StudentVerificationInfo

| campo | label | tipo |
|---|---|---|
| `banner_message` | optional | string |
| `student_title` | optional | string |
| `college_badge` | optional | message `ApplicationFeaturePicture` |

## SubscriptionInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `SubscriptionType` |
| `is_enabled` | optional | bool |
| `is_cancellable` | optional | bool |
| `info` | optional | string |
| `unsubscribe_info` | optional | message `UnsubscribeInfo` |
| `promos` | repeated | message `PromoBlock` |
| `expiration_date` | optional | int64 |
| `display_price` | optional | string |
| `name` | optional | string |
| `provider_type` | optional | enum `PaymentProviderType` |
| `provider_id` | optional | int32 |
| `terms_name` | optional | string |
| `expiration_date_formatted` | optional | string |
| `status` | optional | string |

## SuperInterestInfo

| campo | label | tipo |
|---|---|---|
| `interest_id` | optional | int32 |
| `description` | optional | string |
| `picture` | repeated | message `ApplicationFeaturePicture` |
| `flow_id` | optional | string |

## SupportItem

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `type` | optional | enum `SupportItemType` |
| `image_url` | optional | string |
| `popup_promo` | optional | message `PromoBlock` |
| `redirect` | optional | message `RedirectPage` |
| `hp_element` | optional | int32 |
| `content_caption` | optional | string |

## SupportItemGroup

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `subtitle` | optional | string |
| `view_type` | optional | enum `SupportItemGroupViewType` |
| `items` | repeated | message `SupportItem` |
| `text_alignment` | optional | enum `TextAlignment` |

## SupportPage

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `title` | optional | string |
| `image_url` | optional | string |
| `sections` | repeated | message `SupportPageSection` |
| `hp_screen` | optional | int32 |

## SupportPageSection

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `title` | optional | string |
| `groups` | repeated | message `SupportItemGroup` |

## SupportPagesConfiguration

| campo | label | tipo |
|---|---|---|
| `root_page_id` | optional | string |
| `pages` | repeated | message `SupportPage` |

## SupportedDirectAdContext

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `platform_types` | repeated | enum `DirectAdPlatformType` |
| `ad_formats` | repeated | enum `DirectAdFormat` |

## SupportedPromoBlockTypes

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `position` | optional | enum `PromoBlockPosition` |
| `types` | repeated | enum `PromoBlockType` |
| `enable_payment_config` | optional | bool |
| `payment_product_type` | optional | enum `PaymentProductType` |

## SupportedTooltips

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `types` | repeated | enum `TooltipType` |

## SupportedUserSubstituteTypes

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `types` | repeated | enum `UserSubstituteType` |
| `display_strategy` | optional | enum `UserSubstituteDisplayStategy` |

## Survey

| campo | label | tipo |
|---|---|---|
| `questions` | repeated | message `SurveyQuestion` |

## SurveyAnswer

| campo | label | tipo |
|---|---|---|
| `answer_id` | required | int32 |
| `question_id` | required | int32 |
| `answer_text` | optional | string |
| `answer_survey` | optional | message `Survey` |
| `survey_custom_answer` | optional | message `SurveyCustomAnswer` |

## SurveyCustomAnswer

| campo | label | tipo |
|---|---|---|
| `answer_text` | optional | string |
| `buttons` | repeated | message `CallToAction` |
| `min_char` | optional | int32 |
| `max_char` | optional | int32 |
| `answer_placeholder` | optional | string |

## SurveyQuestion

| campo | label | tipo |
|---|---|---|
| `question_text` | optional | string |
| `answers` | repeated | message `SurveyAnswer` |
| `hint` | optional | string |
| `question_id` | optional | int32 |

## SurveyResult

| campo | label | tipo |
|---|---|---|
| `answers` | repeated | message `SurveyAnswer` |
| `context` | optional | enum `ClientSource` |
| `chat_instance_id` | optional | string |

## SystemNotification

| campo | label | tipo |
|---|---|---|
| `id` | required | enum `SystemNotificationID` |
| `registration_method` | optional | string |
| `updated_user_projection` | repeated | enum `UserField` |
| `updated_user` | optional | message `User` |
| `referrals_tracking_info` | optional | message `ReferralsTrackingInfo` |
| `video_id` | optional | string |
| `external_provider` | optional | enum `ExternalProviderType` |
| `updated_long_profile_view_milliseconds` | repeated | int32 |
| `redirect_page` | optional | message `RedirectPage` |
| `shareable_object_id` | optional | string |
| `updated_products` | repeated | enum `PaymentProductType` |
| `folders` | repeated | enum `FolderTypes` |
| `previous_id` | optional | string |
| `current_id` | optional | string |
| `onboarding_page` | optional | message `OnboardingPage` |
| `cache_types` | repeated | enum `CacheType` |
| `token` | optional | string |
| `updated_resources` | repeated | message `Resource` |
| `time_ms` | optional | int32 |
| `updated_users` | repeated | message `User` |
| `sync_trigger_id` | optional | string |

## TabViewStats

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |

## TargetingKeyValue

| campo | label | tipo |
|---|---|---|
| `key` | optional | string |
| `value` | optional | string |

## TestingProperties

| campo | label | tipo |
|---|---|---|
| `enable_lexeme_ids` | optional | bool |

## ThreeDSecureRedirect

| campo | label | tipo |
|---|---|---|
| `version` | optional | string |
| `url` | optional | string |
| `is_post` | optional | bool |
| `params` | repeated | message `GenericParam` |

## TimeSettings

| campo | label | tipo |
|---|---|---|
| `tz_offset` | optional | int32 |
| `tz_name` | optional | string |
| `tz_location` | optional | string |
| `device_time` | optional | int64 |
| `device_time_ms` | optional | int64 |
| `server_start_time_ms` | optional | int64 |
| `server_end_time_ms` | optional | int64 |

## TiwIdea

| campo | label | tipo |
|---|---|---|
| `tiw_phrase_id` | optional | int32 |
| `tiw_phrase` | optional | string |
| `show_interested_in` | optional | bool |
| `default_for_new_users` | optional | bool |
| `tiw_description` | optional | string |
| `icon_url` | optional | string |
| `type` | optional | enum `TiwIdeaType` |

## TiwIdeas

| campo | label | tipo |
|---|---|---|
| `tiw_ideas` | repeated | message `TiwIdea` |

## TmgIntegrationParams

| campo | label | tipo |
|---|---|---|
| `internal_product_id` | optional | string |
| `sku_name` | optional | string |
| `live_credits_amount` | optional | int32 |

## TogglingOption

| campo | label | tipo |
|---|---|---|
| `header` | optional | string |
| `message` | optional | string |
| `toggle_period_sec` | optional | int32 |
| `time_left_sec` | optional | int32 |
| `preferred_alternative` | optional | message `TogglingOption` |
| `accept_text` | optional | string |
| `refuse_text` | optional | string |

## TogglingReason

| campo | label | tipo |
|---|---|---|
| `text` | optional | string |
| `id` | optional | string |

## Tooltip

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `TooltipType` |
| `frequency` | optional | int32 |
| `buttons` | repeated | message `CallToAction` |
| `stats_only` | optional | bool |
| `text` | optional | string |
| `title` | optional | string |
| `order` | optional | int32 |
| `potential_match_frequency` | optional | int32 |
| `conditions` | repeated | message `TooltipCondition` |
| `stats_variation_id` | optional | int64 |
| `highlight_only` | optional | bool |
| `user_section_type` | optional | enum `UserSectionType` |
| `a11y_text` | optional | string |
| `duration_sec` | optional | int32 |
| `image` | optional | message `ApplicationFeaturePicture` |

## TooltipCondition

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `TooltipConditionType` |
| `number` | optional | int32 |

## TooltipConfig

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `tooltips` | repeated | message `Tooltip` |

## TooltipStats

| campo | label | tipo |
|---|---|---|
| `context` | optional | enum `ClientSource` |
| `tooltip_type` | optional | enum `TooltipType` |
| `event_type` | optional | enum `CommonStatsEventType` |
| `user_section_type` | optional | enum `UserSectionType` |
| `tooltip_conditions` | repeated | message `TooltipCondition` |

## TracesSamplingGroup

| campo | label | tipo |
|---|---|---|
| `default_sampling_rate` | optional | double |
| `group` | optional | enum `TracesGroup` |
| `custom_sampling_rate` | repeated | message `CustomTracesSamplingRate` |

## TrackingCodeSelect

| campo | label | tipo |
|---|---|---|
| `page` | required | enum `PageType` |

## TrustedNetworkStats

| campo | label | tipo |
|---|---|---|
| `provider_id` | optional | string |
| `person_id` | optional | string |
| `source_screen` | optional | enum `ClientSource` |

## UIElement

| campo | label | tipo |
|---|---|---|
| `children` | repeated | message `UIElement` |
| `reference` | optional | int32 |
| `text` | optional | string |
| `image` | optional | message `ApplicationFeaturePicture` |
| `call_to_action` | optional | message `CallToAction` |
| `animation` | optional | message `Animation` |
| `ref` | optional | string |
| `progress` | optional | message `GoalProgress` |
| `timer_sec` | optional | int64 |
| `length` | optional | int32 |
| `token` | optional | string |
| `quantity` | optional | int32 |
| `country` | optional | message `Country` |
| `preselected` | optional | bool |
| `location` | optional | message `Location` |
| `color` | optional | int32 |
| `game_mode` | optional | enum `GameMode` |
| `photo_verification_reject_type` | optional | enum `PhotoVerificationRejectType` |
| `search_settings` | optional | message `SearchSettingsValues` |
| `is_completed` | optional | bool |
| `user` | optional | message `User` |
| `extra_id` | optional | int32 |
| `timestamp` | optional | int64 |
| `tiw_ideas` | optional | message `TiwIdeas` |
| `show_marketing_subscription_dialog` | optional | bool |
| `profile_option` | optional | message `ClientProfileOption` |
| `biometry_type` | optional | enum `BiometryType` |
| `moves_making_moves_choice` | optional | message `MovesMakingMovesChoice` |
| `interests` | repeated | message `Interest` |
| `groups` | repeated | message `Group` |
| `long_extra_id` | optional | int64 |
| `string_id` | optional | string |
| `a11y_text` | optional | string |
| `ratio` | optional | float |
| `delete_account_alternative_type` | optional | enum `DeleteAccountAlternativeType` |
| `colour` | optional | message `Color` |
| `is_active` | optional | bool |
| `style` | optional | string |
| `number` | optional | int64 |
| `user_section_type` | optional | enum `UserSectionType` |

## UIScreen

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UIScreenType` |
| `version` | optional | enum `UIScreenVersion` |
| `variation` | optional | string |
| `ui` | repeated | message `UIElement` |
| `is_blocking` | optional | bool |
| `is_back_navigation_allowed` | optional | bool |
| `discard_after_passing` | optional | bool |
| `child_screens` | repeated | message `UIScreen` |
| `exit_actions` | repeated | message `Action` |
| `entry_actions` | repeated | message `Action` |
| `stats_variation_id` | optional | int64 |
| `srv_screen_name` | optional | int64 |
| `id` | optional | string |
| `disabled_stats_events` | repeated | enum `CommonStatsEventType` |
| `promo_id` | optional | int64 |

## UIScreenStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `CommonStatsEventType` |
| `screen` | optional | message `UIScreen` |
| `screen_story_id` | optional | string |
| `flow_id` | optional | string |
| `group_id` | optional | string |
| `dismiss_flow_id` | optional | string |
| `dismiss_group_id` | optional | string |

## UIScreenStory

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `initial_screens_state` | repeated | enum `UIScreenType` |
| `screens` | repeated | message `UIScreen` |
| `flow_id` | optional | string |
| `priority_level` | optional | int32 |
| `initial_screens_ids_state` | repeated | string |
| `group` | optional | message `UIStoryGroup` |

## UIStoryGroup

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `priority` | optional | enum `UIScreenStoryPriority` |

## UnauthorisedScreenStats

| campo | label | tipo |
|---|---|---|
| `sign_out_reason` | optional | enum `SignOutReason` |
| `previous_user_id` | optional | string |
| `previous_session_id` | optional | string |

## UnitedFriend

| campo | label | tipo |
|---|---|---|
| `preview_photo_url` | optional | string |
| `external_provider_type` | optional | enum `ExternalProviderType` |
| `user_id` | optional | string |
| `name` | optional | string |
| `access_level` | optional | enum `UserAccessLevel` |
| `experimental_friends_count` | optional | int32 |

## UnitedFriends

| campo | label | tipo |
|---|---|---|
| `state` | optional | enum `UnitedFriendsState` |
| `total_count` | optional | int32 |
| `connection_provider` | optional | message `ExternalProvider` |
| `sections` | repeated | message `UnitedFriendsSection` |
| `includes_current_user` | optional | bool |

## UnitedFriendsFilter

| campo | label | tipo |
|---|---|---|
| `offset` | optional | int32 |
| `count` | optional | int32 |
| `section_type` | optional | enum `UnitedFriendsSectionType` |

## UnitedFriendsSection

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UnitedFriendsSectionType` |
| `name` | optional | string |
| `total_count` | optional | int32 |
| `friends` | repeated | message `UnitedFriend` |
| `text` | optional | string |

## UnitedFriendsStats

| campo | label | tipo |
|---|---|---|
| `client_source` | optional | enum `ClientSource` |
| `section_type` | optional | enum `UnitedFriendsSectionType` |
| `event_type` | optional | enum `CommonStatsEventType` |
| `user_id` | optional | string |

## UnreadEventsIndicator

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UnreadEventsIndicatorType` |
| `badge_text` | optional | string |

## UnsubscribeInfo

| campo | label | tipo |
|---|---|---|
| `flow` | optional | enum `UnsubscribeFlow` (default 0) |
| `info` | optional | string |
| `url` | optional | string |
| `client_api_data` | optional | message `UnsubscribeInfoClientApi` |
| `reasons` | repeated | message `UnsubscribeReason` |
| `immediate_unsubscription` | optional | bool |

## UnsubscribeInfoClientApi

| campo | label | tipo |
|---|---|---|
| `provider` | optional | enum `PaymentProviderType` |
| `provider_key` | optional | string |
| `transaction_id` | optional | string |

## UnsubscribeReason

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `text` | optional | string |

## UpdatedProfileValues

| campo | label | tipo |
|---|---|---|
| `profile_option_id` | optional | string |
| `profile_option_value` | optional | string |
| `profile_option_type` | optional | enum `ProfileOptionType` |

## UploadedAlbum

| campo | label | tipo |
|---|---|---|
| `album_id` | optional | string |
| `external_provider_id` | optional | string |
| `skipped_photo_ids` | repeated | string |

## UploadedPhoto

| campo | label | tipo |
|---|---|---|
| `photo_id` | optional | string |
| `photo_source` | optional | enum `PhotoSourceType` |
| `external_provider_id` | optional | string |
| `external_album_id` | optional | string |

## UrlPreview

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `url` | optional | string |
| `image` | optional | string |
| `description` | optional | string |

## User

| campo | label | tipo |
|---|---|---|
| `user_id` | required | string |
| `user_type` | optional | enum `ExternalProviderType` |
| `projection` | repeated | enum `UserField` |
| `client_source` | optional | enum `ClientSource` |
| `access_level` | optional | enum `UserAccessLevel` (default 10) |
| `email` | optional | string |
| `unconfirmed_email` | optional | string |
| `billing_email` | optional | string |
| `phone` | optional | string |
| `account_confirmed` | optional | bool |
| `email_confirmed` | optional | bool |
| `has_finished_onboarding` | optional | bool |
| `profile_complete_percent` | optional | int32 |
| `allow_edit_dob` | optional | bool |
| `allow_edit_gender` | optional | bool |
| `gender_change_limit` | optional | int32 |
| `allow_edit_name` | optional | bool |
| `location` | optional | message `GeoLocation` |
| `country` | optional | message `Country` |
| `region` | optional | message `Region` |
| `city` | optional | message `City` |
| `verified_information` | optional | message `ClientUserVerifiedGet` |
| `credits_rewards` | optional | message `CreditsRewards` |
| `name` | optional | string |
| `nickname` | optional | string |
| `age` | optional | int32 |
| `dob` | optional | string |
| `gender` | optional | enum `SexType` |
| `extended_gender` | optional | message `ExtendedGender` |
| `sexuality` | repeated | message `Sexuality` |
| `is_newbie` | optional | bool |
| `is_deleted` | optional | bool |
| `is_hot` | optional | bool |
| `is_invisible` | optional | bool |
| `is_unread` | optional | bool |
| `is_verified` | optional | bool |
| `verification_status` | optional | enum `VerificationStatus` |
| `extended_match_hours` | optional | int32 |
| `is_extended_match` | optional | bool |
| `has_paid_vip` | optional | bool |
| `has_riseup` | optional | bool |
| `last_riseup_time_message` | optional | string |
| `match_extender_id` | optional | string |
| `rematch_type` | optional | enum `RematchType` |
| `is_best_bet` | optional | bool |
| `photo_count` | optional | int32 |
| `video_count` | optional | int32 |
| `personal_info_source` | optional | message `ExternalProvider` |
| `online_status` | optional | enum `OnlineStatus` |
| `online_status_text` | optional | string |
| `online_last_timestamp` | optional | int64 |
| `online_status_expires_at` | optional | int64 |
| `profile_photo` | optional | message `Photo` |
| `profile_caption` | optional | string |
| `wish` | optional | string |
| `albums` | repeated | message `Album` |
| `music_services` | repeated | message `MusicService` |
| `music_services_available` | optional | bool |
| `spotify_mood_song` | optional | message `MusicTrack` |
| `interests_total` | optional | int32 |
| `interests_in_common` | optional | int32 |
| `interests` | repeated | message `Interest` |
| `your_life_interests` | repeated | message `Interest` |
| `bumped_into_places` | repeated | message `BumpedInto` |
| `has_bumped_into_places` | optional | bool |
| `social_networks` | repeated | message `SocialNetworkInfo` |
| `profile_score` | optional | message `ProfileScore` |
| `profile_score_numeric` | optional | int32 |
| `spoken_languages` | repeated | message `Language` |
| `profile_fields` | repeated | message `ProfileField` |
| `displayed_about_me` | repeated | string |
| `profile_summary` | optional | message `ProfileSummary` |
| `tiw_idea` | optional | message `TiwIdea` |
| `friends_in_common_text` | optional | string |
| `friends_in_common` | optional | int32 |
| `places_in_common` | repeated | message `CommonPlace` |
| `distance` | optional | int32 |
| `distance_long` | optional | string |
| `location_name` | optional | string |
| `distance_short` | optional | string |
| `distance_away` | optional | string |
| `distance_badge` | optional | string |
| `my_vote` | optional | enum `VoteResultType` |
| `their_vote` | optional | enum `VoteResultType` |
| `match_message` | optional | string |
| `match_photo` | optional | message `Photo` |
| `match_reaction_symbol` | optional | string |
| `match_reaction` | optional | message `Reaction` |
| `is_match` | optional | bool |
| `match_date` | optional | int64 |
| `match_mode` | optional | enum `GameMode` |
| `is_crush` | optional | bool |
| `their_vote_mode` | optional | enum `GameMode` |
| `rematch_action` | optional | enum `RematchAction` |
| `is_spark` | optional | bool |
| `pre_match_time_left` | optional | message `GoalProgress` |
| `reply_time_left` | optional | message `GoalProgress` |
| `connection_expired_timestamp` | optional | int64 |
| `is_blocked` | optional | bool |
| `blocked_you` | optional | bool |
| `is_favourite` | optional | bool |
| `favourited_you` | optional | bool |
| `is_friend` | optional | bool |
| `is_conversation` | optional | bool |
| `unread_messages_count` | optional | int32 |
| `last_message_type` | optional | enum `ChatMessageType` |
| `last_message` | optional | message `ChatMessage` |
| `last_message_status` | optional | enum `ChatMessageStatus` |
| `allow_add_to_favourites` | optional | bool |
| `allow_chat` | optional | bool |
| `allow_quick_chat` | optional | bool |
| `allow_chat_from_match_screen` | optional | bool |
| `is_chat_blocked` | optional | bool |
| `clear_chat_version` | optional | int64 |
| `allow_voting` | optional | bool |
| `has_mobile_app` | optional | bool |
| `vote_hint` | optional | string |
| `popularity_level` | optional | enum `PopularityLevel` |
| `popularity_pnb_place` | optional | int32 |
| `popularity_visitors_today` | optional | int32 |
| `popularity_visitors_month` | optional | int32 |
| `display_message` | optional | string |
| `chat_messages` | repeated | message `ChatMessage` |
| `display_image` | optional | string |
| `allow_smile` | optional | bool |
| `allow_send_gift` | optional | bool |
| `allow_crush` | optional | bool |
| `allow_spark` | optional | bool |
| `secret_comment_count` | optional | int32 |
| `secret_comment_preview` | repeated | message `SecretComment` |
| `is_secret_comments_enabled` | optional | bool |
| `received_gifts` | optional | message `ReceivedGifts` |
| `is_visitor` | optional | bool |
| `came_from` | optional | enum `ClientSource` |
| `came_from_text` | optional | string |
| `is_inapp_promo_partner` | optional | bool |
| `came_from_product` | optional | enum `PaymentProductType` |
| `came_from_product_promo` | optional | message `PromoBlock` |
| `allow_sharing` | optional | bool |
| `last_active` | optional | int64 |
| `last_active_string` | optional | string |
| `united_friends` | optional | message `UnitedFriends` |
| `is_removed` | optional | bool |
| `update_timestamp` | optional | int64 |
| `sort_timestamp` | optional | int64 |
| `sort_key` | optional | string |
| `spotlight_id` | optional | int64 |
| `encrypted_user_id` | optional | string |
| `is_locked` | optional | bool |
| `profile_blocker_promo` | optional | message `PromoBlock` |
| `accent_color` | optional | int32 |
| `game_mode` | optional | enum `GameMode` |
| `game_mode_enabled` | optional | bool |
| `allow_webrtc_call` | optional | bool |
| `webrtc_status` | optional | enum `WebrtcStatus` |
| `webrtc_voice_status` | optional | enum `WebrtcStatus` |
| `origin_folder` | optional | enum `FolderTypes` |
| `type` | optional | enum `UserType` |
| `questions_info` | optional | message `QuestionsInfo` |
| `sections` | repeated | message `UserSection` |
| `edit_sections` | repeated | message `UserSection` |
| `is_transient` | optional | bool |
| `lookalikes_info` | optional | message `LookalikesInfo` |
| `jobs` | repeated | message `Experience` |
| `educations` | repeated | message `Experience` |
| `hometown` | optional | message `Location` |
| `residence` | optional | message `Location` |
| `travel_location` | optional | message `Location` |
| `current_location_text` | optional | string |
| `quick_chat` | optional | message `QuickChat` |
| `livestream_info` | optional | message `LivestreamInfo` |
| `livestream_badge` | optional | enum `LivestreamBadge` |
| `livestream_status` | optional | enum `LivestreamStatus` |
| `livestream_followers_count` | optional | int32 |
| `livestream_followed_by_me` | optional | bool |
| `livestream_credits_spent` | optional | int32 |
| `livestream_viewer_is_muted` | optional | bool |
| `livestream_follows_me` | optional | bool |
| `livestream_preview` | optional | message `Photo` |
| `livestream_has_goal` | optional | bool |
| `livestream_record_list` | optional | message `LivestreamRecordList` |
| `was_live_at` | optional | int64 |
| `ghost_progress` | optional | message `GoalProgress` |
| `has_livestream_records` | optional | bool |
| `livestream_records_count` | optional | int32 |
| `livestream_last_recorded_id` | optional | string |
| `livestream_is_user_reaction_muted` | optional | bool |
| `is_in_private_mode` | optional | bool |
| `is_from_roulette` | optional | bool |
| `show_your_move_indicator` | optional | bool |
| `connection_status_indicator` | optional | enum `ConnectionStatusIndicator` |
| `system_badges` | repeated | message `UserSystemBadge` |
| `allow_questions_from_match_screen` | optional | bool |
| `connection_id` | optional | string |
| `visited_at` | optional | int64 |
| `liked_at` | optional | int64 |
| `favourited_me_at` | optional | int64 |
| `has_password` | optional | bool |
| `connection_status_indicator_changed_at` | optional | int64 |
| `people_nearby_chat_badge` | optional | string |
| `user_reporting_config` | optional | message `UserReportingConfig` |
| `allow_reaction` | optional | bool |
| `is_not_interested` | optional | bool |
| `mood_status` | optional | message `MoodStatus` |
| `unread_events_indicator` | optional | message `UnreadEventsIndicator` |
| `covid_preferences_info` | optional | message `CovidPreferencesInfo` |
| `dating_intent` | optional | message `DatingIntent` |
| `show_your_life_in_bff_profile` | optional | bool |
| `is_eligible_for_group_chat` | optional | bool |
| `smart_photo_reorder_enabled` | optional | bool |
| `their_ask_me_about_hint` | optional | message `AskMeAboutHint` |
| `allow_add_ask_me_about_hint` | optional | bool |
| `show_ethnicity` | optional | bool |
| `allow_virtual_gifts` | optional | bool |
| `their_virtual_gift` | optional | message `ReceivedVirtualGift` |
| `student_verification_info` | optional | message `StudentVerificationInfo` |
| `known_for_badges` | repeated | message `KnownForBadge` |
| `show_verified_student_banner` | optional | bool |
| `share_info` | optional | message `ShareInfo` |
| `screenshot_share_prompt` | optional | message `PromoBlock` |
| `scratch_card_mini_game` | optional | message `ScratchCardMiniGameInfo` |
| `beeline_info` | optional | message `BeelineInfo` |
| `hidden_photo_ids` | repeated | string |
| `is_inactive_chat` | optional | bool |
| `chat_openers_from_match_screen` | repeated | message `ChatOpener` |
| `photos_stickers` | repeated | message `PhotoStickersPlacement` |
| `allow_compliments_onboarding` | optional | bool |
| `match_screen_common_interests` | repeated | message `Interest` |
| `is_enhanced_recommendation` | optional | bool |
| `allow_quick_hello_with_chat` | optional | bool |
| `is_best_bee` | optional | bool |
| `connection_status_indicators` | repeated | message `ConnectionStatusIndicatorInfo` |
| `super_interests` | repeated | message `SuperInterestInfo` |
| `cta_promo_banner` | optional | message `PromoBlock` |
| `buzzing_activity` | optional | message `BuzzingActivity` |
| `commonalities` | optional | message `UserCommonalities` |
| `astrology` | optional | message `AstrologyInfo` |
| `opening_move_promo` | optional | message `PromoBlock` |
| `profile_insights` | optional | message `ProfileInsights` |
| `match_screen_info` | optional | message `MatchScreenInfo` |
| `inactive_chat_after_timestamp` | optional | int64 |
| `my_causes_and_communities` | repeated | message `Interest` |
| `traits` | repeated | message `Interest` |
| `is_discover_user` | optional | bool |
| `tips_feedback_screen` | optional | message `PromoBlock` |
| `profile_two` | optional | string |
| `profile_two_id` | optional | string |
| `profile_two_grant` | optional | string |
| `stat_user_source` | optional | enum `StatUserSource` |
| `is_device_location` | optional | bool |
| `first_message_info` | optional | message `FirstMessageInfo` |
| `contacts_for_credits` | optional | message `ContactsForCredits` |

## UserActionOnProfileAlternativeActionNudge

| campo | label | tipo |
|---|---|---|
| `title` | optional | string |
| `description` | optional | string |
| `icon` | optional | message `ApplicationFeaturePicture` |

## UserActionOnProfileConfirmationOption

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `icon` | optional | message `ApplicationFeaturePicture` |

## UserActionOnProfileReason

| campo | label | tipo |
|---|---|---|
| `id` | optional | int32 |
| `name` | optional | string |
| `stats_id` | optional | int32 |

## UserBasicInfo

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `gender` | optional | enum `SexType` |
| `dob` | optional | string |

## UserCommonalities

| campo | label | tipo |
|---|---|---|
| `items` | repeated | message `UserCommonality` |

## UserCommonality

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserCommonalityType` |
| `label` | optional | string |
| `emoji` | optional | string |
| `picture` | optional | message `ApplicationFeaturePicture` |
| `accessibility_text` | optional | string |
| `hp_element` | optional | int32 |
| `badge_type` | optional | message `UserCommonalityBadgeType` |
| `id` | optional | string |

## UserCommonalityBadgeType

| campo | label | tipo |
|---|---|---|
| `lifestyle_badge_type` | optional | enum `LifestyleBadgeType` |

## UserFieldError

| campo | label | tipo |
|---|---|---|
| `user_field` | optional | enum `UserField` |
| `error_type` | optional | enum `FieldErrorType` (default 0) |
| `error_message` | optional | string |
| `validation_error_type` | optional | enum `FieldValidationErrorType` |

## UserFieldFilter

| campo | label | tipo |
|---|---|---|
| `projection` | repeated | enum `UserField` |
| `request_albums` | repeated | message `ServerGetAlbum` |
| `request_interests` | optional | message `ServerInterestsGet` |
| `profile_photo_size` | optional | message `PhotoSizeSpec` |
| `profile_photo_request` | optional | message `PhotoRequest` |
| `united_friends_filter` | repeated | message `UnitedFriendsFilter` |
| `client_source` | optional | enum `ClientSource` |
| `profile_option_types` | repeated | enum `ProfileOptionType` |
| `request_music_services` | optional | message `ServerGetMusicServices` |
| `verification_methods` | repeated | enum `UserVerificationMethodType` |
| `game_mode` | optional | enum `GameMode` |
| `quick_chat_request` | optional | message `QuickChatRequest` |
| `system_badges` | repeated | enum `UserSystemBadgeType` |
| `connection_status_indicators` | repeated | enum `ConnectionStatusIndicator` |
| `section_attachments` | repeated | enum `UserSectionAttachmentType` |

## UserReportReason

| campo | label | tipo |
|---|---|---|
| `uid` | optional | string |
| `name` | optional | string |
| `text` | optional | string |
| `hp_element` | optional | int32 |
| `feedback_type` | optional | enum `UserReportFeedbackType` |
| `max_comment_length` | optional | int32 |
| `is_email_required` | optional | bool |
| `dsa_report` | optional | message `DsaReport` |
| `subreasons` | repeated | message `UserReportReason` |
| `header_text` | optional | string |
| `header_description` | optional | string |

## UserReportSubtype

| campo | label | tipo |
|---|---|---|
| `id` | required | int32 |
| `name` | optional | string |
| `feedback_type` | optional | enum `UserReportFeedbackType` |
| `is_email_required` | optional | bool |
| `max_comment_length` | optional | int32 |
| `hp_element` | optional | int32 |

## UserReportType

| campo | label | tipo |
|---|---|---|
| `uid` | required | string |
| `name` | required | string |
| `message_required` | optional | bool |
| `text` | optional | string |
| `highlighted` | optional | bool |
| `icon` | optional | message `ApplicationFeaturePicture` |
| `feedback_type` | optional | enum `UserReportFeedbackType` |
| `is_email_required` | optional | bool |
| `max_comment_length` | optional | int32 |
| `hp_element` | optional | int32 |
| `category` | optional | enum `UserReportTypeCategory` |
| `subtypes` | repeated | message `UserReportSubtype` |
| `id` | optional | int32 |
| `dsa_report` | optional | message `DsaReport` |

## UserReportingConfig

| campo | label | tipo |
|---|---|---|
| `hidden_subtype_ids` | repeated | int32 |
| `featured_types` | repeated | message `UserReportType` |

## UserSection

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserSectionType` |
| `show_before_profile_header` | optional | bool |
| `photo_id` | repeated | string |
| `show_private_photo_blocker` | optional | bool |
| `field_id` | optional | string |
| `show_photo_in_original_size` | optional | bool |
| `profile_options` | repeated | enum `ProfileOptionType` |
| `header` | optional | string |
| `message` | optional | string |
| `show_reaction` | optional | bool |
| `footline` | repeated | string |
| `footlines` | repeated | message `UserSectionFootline` |
| `user_profile_data` | repeated | enum `UserSectionProfileDataType` |
| `is_new` | optional | bool |
| `is_action_allowed` | optional | bool |
| `show_beemail` | optional | bool |
| `show_share_profile_control` | optional | bool |
| `attachments` | repeated | message `UserSectionAttachment` |
| `is_highlighted` | optional | bool |
| `children` | repeated | message `UserSection` |
| `flow_id` | optional | string |
| `promo_blocks` | repeated | message `PromoBlock` |
| `reactions` | repeated | string |
| `commonality_ids` | repeated | string |

## UserSectionAttachment

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserSectionAttachmentType` |
| `header` | optional | string |
| `message` | optional | string |
| `pictures` | repeated | message `ApplicationFeaturePicture` |
| `call_to_action` | optional | message `CallToAction` |
| `secondary_cta` | optional | message `CallToAction` |
| `id` | optional | string |

## UserSectionFootline

| campo | label | tipo |
|---|---|---|
| `message` | optional | string |
| `icon_url` | optional | string |
| `type` | optional | enum `UserSectionFootlineType` |

## UserSubstitute

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `type` | optional | enum `UserSubstituteType` |
| `display_strategy` | optional | enum `UserSubstituteDisplayStategy` |
| `promo_block` | optional | message `PromoBlock` |
| `promos` | repeated | message `PromoBlock` |
| `settings` | optional | message `UserSubstituteSettings` |

## UserSubstituteSettings

| campo | label | tipo |
|---|---|---|
| `min_images_preload_number` | optional | int32 |
| `min_video_length_sec` | optional | int32 |

## UserSystemBadge

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserSystemBadgeType` |
| `name` | optional | string |
| `explanation` | optional | message `PromoBlock` |
| `is_hidden` | optional | bool |
| `accessibility_text` | optional | string |

## UserVerificationMethodStatus

| campo | label | tipo |
|---|---|---|
| `type` | required | enum `UserVerificationMethodType` |
| `name` | optional | string |
| `display_message` | optional | string |
| `verification_data` | optional | string |
| `is_connected` | optional | bool |
| `is_confirmed` | optional | bool |
| `external_provider_data` | optional | message `ExternalProvider` |
| `allow_unlink` | optional | bool (default True) |
| `pin_length` | optional | int32 |
| `phone_number_verification_type` | optional | enum `PhoneNumberVerificationType` |
| `payment_product_type` | optional | enum `PaymentProductType` |
| `phone_number` | optional | string |
| `phone_prefix` | optional | string |
| `seconds_to_wait` | optional | int32 |
| `photo_verification` | optional | message `PhotoVerificationStatus` |
| `access_restrictions` | optional | message `VerificationAccessRestrictions` |
| `external_account_url` | optional | string |
| `access_request_promo` | optional | message `PromoBlock` |
| `allowed_switch_types` | repeated | enum `PhoneNumberVerificationType` |
| `verification_promo` | optional | message `PromoBlock` |
| `request_status` | optional | enum `VerificationRequestStatus` |
| `allow_auto_submit` | optional | bool |
| `check_again_in` | optional | int32 |
| `countdown_sec` | optional | int32 |
| `flow_state` | optional | enum `VerificationFlowState` |

## VerificationAccessObject

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserVerificationMethodType` |
| `provider_type` | optional | enum `ExternalProviderType` |

## VerificationAccessRestrictions

| campo | label | tipo |
|---|---|---|
| `available_options` | repeated | enum `VerificationAccess` |
| `chosen_option` | optional | enum `VerificationAccess` (default 1) |
| `disclaimer` | optional | string |
| `people_with_access` | optional | int32 |
| `feed_connected` | optional | bool |

## VerificationStats

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `UserVerificationMethodType` |
| `provider_type` | optional | enum `ExternalProviderType` |
| `event` | optional | enum `CommonStatsEventType` |

## VideoAutoplaySettings

| campo | label | tipo |
|---|---|---|
| `profile_video_options` | repeated | enum `AutoplayVideoPlaybackType` |

## VideoCallMsgInfo

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `VideoCallMessageType` |
| `duration` | optional | int32 |
| `show_redial` | optional | bool |
| `status_messages` | repeated | message `VideoCallStatusMessage` |
| `redial_type` | optional | enum `VideoCallRedialType` |

## VideoCallStatusMessage

| campo | label | tipo |
|---|---|---|
| `status` | optional | enum `VideoCallMessageType` |
| `text` | optional | string |

## VideoConferenceBroadcast

| campo | label | tipo |
|---|---|---|
| `stream_url` | optional | string |
| `key` | optional | string |
| `broadcast_url` | optional | string |

## VideoConferenceConnection

| campo | label | tipo |
|---|---|---|
| `room_id` | optional | string |
| `session_token` | optional | string |
| `conference_system` | optional | enum `VideoConferenceSystem` |

## VideoFormat

| campo | label | tipo |
|---|---|---|
| `encoding` | optional | enum `VideoEncoding` |
| `max_bit_rate_kbps` | optional | int32 |
| `max_resolution` | optional | message `PhotoSize` |
| `resolution` | optional | message `PhotoSize` |
| `max_portrait_resolution` | optional | message `PhotoSize` |

## VideoPlaybackEvent

| campo | label | tipo |
|---|---|---|
| `type` | optional | enum `VideoPlaybackEventType` |
| `progress` | optional | float |

## VideoSize

| campo | label | tipo |
|---|---|---|
| `width` | optional | int32 |
| `height` | optional | int32 |

## VideoStats

| campo | label | tipo |
|---|---|---|
| `client_source` | optional | enum `ClientSource` |
| `action` | optional | enum `VideoStatsAction` |
| `video_id` | optional | string |
| `video_url` | optional | string |
| `playback_events` | repeated | message `VideoPlaybackEvent` |
| `user_id` | optional | string |

## VideoUploadSettings

| campo | label | tipo |
|---|---|---|
| `min_duration` | optional | int64 |
| `max_duration` | optional | int64 |
| `max_size_bytes` | optional | int64 |
| `format` | optional | message `VideoFormat` |
| `max_recording_duration_sec` | optional | int64 |
| `audio_format` | optional | message `AudioFormat` |

## VipStats

| campo | label | tipo |
|---|---|---|
| `event` | optional | enum `VipStatsEvent` |

## VirtualGift

| campo | label | tipo |
|---|---|---|
| `id` | required | int32 |
| `picture` | optional | message `ApplicationFeaturePicture` |

## VoicePromptsSettings

| campo | label | tipo |
|---|---|---|
| `max_number_of_answers` | optional | int32 |
| `audio_recording_settings` | optional | message `AudioRecordingSettings` |

## VotingQuota

| campo | label | tipo |
|---|---|---|
| `yes_votes_quota` | optional | int32 |
| `no_votes_quota` | optional | int32 |
| `promo_blocks` | repeated | message `PromoBlock` |

## WebPushConfig

| campo | label | tipo |
|---|---|---|
| `subscriptionId` | optional | string |
| `endpoint` | optional | string |
| `delete` | optional | bool |
| `p256dh_key` | optional | string |
| `auth_key` | optional | string |
| `device_token` | optional | string |
| `EXPERIMENTAL_P256DH` | optional | string |
| `EXPERIMENTAL_AUTH` | optional | string |

## WebPushInitParams

| campo | label | tipo |
|---|---|---|
| `application_server_key` | optional | string |
| `web_service_url` | optional | string |
| `web_site_push_id` | optional | string |
| `params` | repeated | message `GenericParam` |

## WebSocketEndpoint

| campo | label | tipo |
|---|---|---|
| `id` | optional | string |
| `url` | optional | string |
| `channels` | repeated | string |
| `hmac_token` | optional | string |
| `token_ts` | optional | int64 |
| `token` | optional | string |
| `expiring_ts` | optional | int64 |

## WebSpecificOptions

| campo | label | tipo |
|---|---|---|
| `open_search_filter` | optional | bool |
| `credits_promo_popup` | optional | message `CreditPromoPopup` |
| `highlight_lexemes` | optional | bool |
| `tracking_pixel_url` | optional | string |
| `legacy_xsrf_token` | optional | string |
| `enable_stats_slow_viewer` | optional | bool |

## WebrtcCallAction

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |
| `action` | optional | enum `WebrtcCallActionType` |
| `disconnect_reason` | optional | enum `WebrtcCallDisconnectReason` |
| `action_message` | optional | string |
| `enabled_streams` | optional | message `WebrtcEnabledStreams` |
| `feedback` | optional | int32 |
| `updated_status` | optional | enum `WebrtcStatus` |
| `can_receive_streams` | optional | message `WebrtcEnabledStreams` |
| `feedback_type` | optional | enum `FeedbackType` |

## WebrtcCallConfigure

| campo | label | tipo |
|---|---|---|
| `call_id` | optional | string |
| `candidates` | optional | string |
| `sdp` | optional | string |
| `is_answer` | optional | bool |
| `ice_candidate` | optional | message `WebrtcIceCandidate` |
| `camera_type` | optional | enum `WebrtcCameraType` |

## WebrtcEnabledStreams

| campo | label | tipo |
|---|---|---|
| `enable_video` | optional | bool |
| `enable_audio` | optional | bool |

## WebrtcIceCandidate

| campo | label | tipo |
|---|---|---|
| `candidate` | optional | string |
| `stream_index` | optional | int32 |
| `stream_name` | optional | string |

## WebrtcServerConfig

| campo | label | tipo |
|---|---|---|
| `url` | optional | string |
| `username` | optional | string |
| `credential` | optional | string |

## WelcomeData

| campo | label | tipo |
|---|---|---|
| `total_registered_counter` | optional | int32 |
| `total_online_counter` | optional | int32 |

## WhatsNewPage

| campo | label | tipo |
|---|---|---|
| `promo_block` | optional | message `PromoBlock` |
| `inner_promo_blocks` | repeated | message `PromoBlock` |

## WouldYouRatherGame

| campo | label | tipo |
|---|---|---|
| `game_id` | optional | string |
| `user` | optional | message `User` |
| `questions` | repeated | message `Question` |
| `next_question_id` | optional | int32 |
| `current_ts` | optional | int64 |
| `next_ts` | optional | int64 |
| `banner` | optional | message `PromoBlock` |

## WouldYouRatherGameSettings

| campo | label | tipo |
|---|---|---|
| `waiting_time_threshold_sec` | optional | int32 |
| `question_timer_sec` | optional | int32 |

## XpiEvaluateExperimentResult

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `variant` | optional | string |

## XpiEvaluateGateResult

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `value` | optional | bool |

## XpiEvaluateRequestEntry

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `log` | optional | bool |

## XpiExperimentExposure

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `variant` | optional | string |
| `client_time_ms` | optional | int64 |

## XpiGateExposure

| campo | label | tipo |
|---|---|---|
| `name` | optional | string |
| `value` | optional | bool |
| `client_time_ms` | optional | int64 |
