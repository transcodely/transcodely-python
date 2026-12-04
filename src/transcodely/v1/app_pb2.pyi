from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from transcodely.v1 import common_pb2 as _common_pb2
from transcodely.v1 import subtitles_pb2 as _subtitles_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class AppStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    APP_STATUS_UNSPECIFIED: _ClassVar[AppStatus]
    APP_STATUS_ACTIVE: _ClassVar[AppStatus]
    APP_STATUS_ARCHIVED: _ClassVar[AppStatus]
    APP_STATUS_SUSPENDED: _ClassVar[AppStatus]
APP_STATUS_UNSPECIFIED: AppStatus
APP_STATUS_ACTIVE: AppStatus
APP_STATUS_ARCHIVED: AppStatus
APP_STATUS_SUSPENDED: AppStatus

class App(_message.Message):
    __slots__ = ("id", "org_id", "name", "description", "status", "created_at", "updated_at", "archived_at", "hosting_enabled", "hosting_status", "cdn_hostname", "hosting_config", "object", "monthly_spend_limit_eur", "player_config", "caption_glossary", "cue_style")
    ID_FIELD_NUMBER: _ClassVar[int]
    ORG_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    ARCHIVED_AT_FIELD_NUMBER: _ClassVar[int]
    HOSTING_ENABLED_FIELD_NUMBER: _ClassVar[int]
    HOSTING_STATUS_FIELD_NUMBER: _ClassVar[int]
    CDN_HOSTNAME_FIELD_NUMBER: _ClassVar[int]
    HOSTING_CONFIG_FIELD_NUMBER: _ClassVar[int]
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    MONTHLY_SPEND_LIMIT_EUR_FIELD_NUMBER: _ClassVar[int]
    PLAYER_CONFIG_FIELD_NUMBER: _ClassVar[int]
    CAPTION_GLOSSARY_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    id: str
    org_id: str
    name: str
    description: str
    status: AppStatus
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    archived_at: _timestamp_pb2.Timestamp
    hosting_enabled: bool
    hosting_status: str
    cdn_hostname: str
    hosting_config: HostingConfig
    object: str
    monthly_spend_limit_eur: float
    player_config: PlayerConfig
    caption_glossary: str
    cue_style: _subtitles_pb2.CueStyle
    def __init__(self, id: _Optional[str] = ..., org_id: _Optional[str] = ..., name: _Optional[str] = ..., description: _Optional[str] = ..., status: _Optional[_Union[AppStatus, str]] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., archived_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., hosting_enabled: bool = ..., hosting_status: _Optional[str] = ..., cdn_hostname: _Optional[str] = ..., hosting_config: _Optional[_Union[HostingConfig, _Mapping]] = ..., object: _Optional[str] = ..., monthly_spend_limit_eur: _Optional[float] = ..., player_config: _Optional[_Union[PlayerConfig, _Mapping]] = ..., caption_glossary: _Optional[str] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ...) -> None: ...

class PlayerConfig(_message.Message):
    __slots__ = ("captions",)
    CAPTIONS_FIELD_NUMBER: _ClassVar[int]
    captions: CaptionStyle
    def __init__(self, captions: _Optional[_Union[CaptionStyle, _Mapping]] = ...) -> None: ...

class CaptionStyle(_message.Message):
    __slots__ = ("background_color", "background_opacity", "text_color", "font_scale")
    BACKGROUND_COLOR_FIELD_NUMBER: _ClassVar[int]
    BACKGROUND_OPACITY_FIELD_NUMBER: _ClassVar[int]
    TEXT_COLOR_FIELD_NUMBER: _ClassVar[int]
    FONT_SCALE_FIELD_NUMBER: _ClassVar[int]
    background_color: str
    background_opacity: float
    text_color: str
    font_scale: float
    def __init__(self, background_color: _Optional[str] = ..., background_opacity: _Optional[float] = ..., text_color: _Optional[str] = ..., font_scale: _Optional[float] = ...) -> None: ...

class UpdatePlayerConfigRequest(_message.Message):
    __slots__ = ("id", "player_config")
    ID_FIELD_NUMBER: _ClassVar[int]
    PLAYER_CONFIG_FIELD_NUMBER: _ClassVar[int]
    id: str
    player_config: PlayerConfig
    def __init__(self, id: _Optional[str] = ..., player_config: _Optional[_Union[PlayerConfig, _Mapping]] = ...) -> None: ...

class UpdatePlayerConfigResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class CreateAppRequest(_message.Message):
    __slots__ = ("org_id", "name", "description", "enable_hosting")
    ORG_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    ENABLE_HOSTING_FIELD_NUMBER: _ClassVar[int]
    org_id: str
    name: str
    description: str
    enable_hosting: bool
    def __init__(self, org_id: _Optional[str] = ..., name: _Optional[str] = ..., description: _Optional[str] = ..., enable_hosting: bool = ...) -> None: ...

class CreateAppResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class GetAppRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class GetAppResponse(_message.Message):
    __slots__ = ("app", "effective_limits")
    APP_FIELD_NUMBER: _ClassVar[int]
    EFFECTIVE_LIMITS_FIELD_NUMBER: _ClassVar[int]
    app: App
    effective_limits: AppEffectiveLimits
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ..., effective_limits: _Optional[_Union[AppEffectiveLimits, _Mapping]] = ...) -> None: ...

class AppEffectiveLimits(_message.Message):
    __slots__ = ("max_output_duration_seconds", "allowed_quality_tiers", "free_tier")
    MAX_OUTPUT_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    ALLOWED_QUALITY_TIERS_FIELD_NUMBER: _ClassVar[int]
    FREE_TIER_FIELD_NUMBER: _ClassVar[int]
    max_output_duration_seconds: int
    allowed_quality_tiers: _containers.RepeatedScalarFieldContainer[_common_pb2.QualityTier]
    free_tier: bool
    def __init__(self, max_output_duration_seconds: _Optional[int] = ..., allowed_quality_tiers: _Optional[_Iterable[_Union[_common_pb2.QualityTier, str]]] = ..., free_tier: bool = ...) -> None: ...

class UpdateAppRequest(_message.Message):
    __slots__ = ("id", "name", "description", "caption_glossary", "cue_style")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CAPTION_GLOSSARY_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    description: str
    caption_glossary: str
    cue_style: _subtitles_pb2.CueStyle
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., description: _Optional[str] = ..., caption_glossary: _Optional[str] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ...) -> None: ...

class UpdateAppResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class ListAppsRequest(_message.Message):
    __slots__ = ("org_id", "pagination", "include_archived")
    ORG_ID_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    org_id: str
    pagination: _common_pb2.PaginationRequest
    include_archived: bool
    def __init__(self, org_id: _Optional[str] = ..., pagination: _Optional[_Union[_common_pb2.PaginationRequest, _Mapping]] = ..., include_archived: bool = ...) -> None: ...

class ListAppsResponse(_message.Message):
    __slots__ = ("apps", "pagination")
    APPS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    apps: _containers.RepeatedCompositeFieldContainer[App]
    pagination: _common_pb2.PaginationResponse
    def __init__(self, apps: _Optional[_Iterable[_Union[App, _Mapping]]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationResponse, _Mapping]] = ...) -> None: ...

class ArchiveAppRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class ArchiveAppResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class EnableHostingRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class EnableHostingResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class HostingConfig(_message.Message):
    __slots__ = ("default_visibility", "max_upload_size_bytes", "cors_allowed_origins", "auto_profile_defaults", "delete_source_after_days", "guide_pages_enabled", "delivery_regions", "allowed_embed_domains")
    DEFAULT_VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    MAX_UPLOAD_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    CORS_ALLOWED_ORIGINS_FIELD_NUMBER: _ClassVar[int]
    AUTO_PROFILE_DEFAULTS_FIELD_NUMBER: _ClassVar[int]
    DELETE_SOURCE_AFTER_DAYS_FIELD_NUMBER: _ClassVar[int]
    GUIDE_PAGES_ENABLED_FIELD_NUMBER: _ClassVar[int]
    DELIVERY_REGIONS_FIELD_NUMBER: _ClassVar[int]
    ALLOWED_EMBED_DOMAINS_FIELD_NUMBER: _ClassVar[int]
    default_visibility: str
    max_upload_size_bytes: int
    cors_allowed_origins: _containers.RepeatedScalarFieldContainer[str]
    auto_profile_defaults: AutoProfileDefaults
    delete_source_after_days: int
    guide_pages_enabled: bool
    delivery_regions: _containers.RepeatedScalarFieldContainer[str]
    allowed_embed_domains: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, default_visibility: _Optional[str] = ..., max_upload_size_bytes: _Optional[int] = ..., cors_allowed_origins: _Optional[_Iterable[str]] = ..., auto_profile_defaults: _Optional[_Union[AutoProfileDefaults, _Mapping]] = ..., delete_source_after_days: _Optional[int] = ..., guide_pages_enabled: bool = ..., delivery_regions: _Optional[_Iterable[str]] = ..., allowed_embed_domains: _Optional[_Iterable[str]] = ...) -> None: ...

class AutoProfileDefaults(_message.Message):
    __slots__ = ("format", "codec", "max_resolution", "quality_tier", "encoding_mode")
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    CODEC_FIELD_NUMBER: _ClassVar[int]
    MAX_RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    QUALITY_TIER_FIELD_NUMBER: _ClassVar[int]
    ENCODING_MODE_FIELD_NUMBER: _ClassVar[int]
    format: str
    codec: str
    max_resolution: str
    quality_tier: str
    encoding_mode: str
    def __init__(self, format: _Optional[str] = ..., codec: _Optional[str] = ..., max_resolution: _Optional[str] = ..., quality_tier: _Optional[str] = ..., encoding_mode: _Optional[str] = ...) -> None: ...

class UpdateHostingConfigRequest(_message.Message):
    __slots__ = ("id", "hosting_config", "clear_allowed_embed_domains", "clear_cors_allowed_origins")
    ID_FIELD_NUMBER: _ClassVar[int]
    HOSTING_CONFIG_FIELD_NUMBER: _ClassVar[int]
    CLEAR_ALLOWED_EMBED_DOMAINS_FIELD_NUMBER: _ClassVar[int]
    CLEAR_CORS_ALLOWED_ORIGINS_FIELD_NUMBER: _ClassVar[int]
    id: str
    hosting_config: HostingConfig
    clear_allowed_embed_domains: bool
    clear_cors_allowed_origins: bool
    def __init__(self, id: _Optional[str] = ..., hosting_config: _Optional[_Union[HostingConfig, _Mapping]] = ..., clear_allowed_embed_domains: bool = ..., clear_cors_allowed_origins: bool = ...) -> None: ...

class UpdateHostingConfigResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class UpdateSpendLimitRequest(_message.Message):
    __slots__ = ("app_id", "monthly_spend_limit_eur")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    MONTHLY_SPEND_LIMIT_EUR_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    monthly_spend_limit_eur: float
    def __init__(self, app_id: _Optional[str] = ..., monthly_spend_limit_eur: _Optional[float] = ...) -> None: ...

class UpdateSpendLimitResponse(_message.Message):
    __slots__ = ("app",)
    APP_FIELD_NUMBER: _ClassVar[int]
    app: App
    def __init__(self, app: _Optional[_Union[App, _Mapping]] = ...) -> None: ...

class GetSpendRequest(_message.Message):
    __slots__ = ("app_id",)
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    def __init__(self, app_id: _Optional[str] = ...) -> None: ...

class GetSpendResponse(_message.Message):
    __slots__ = ("period_start", "period_end", "spent_eur", "monthly_spend_limit_eur", "currency", "warning_triggered", "limit_reached")
    PERIOD_START_FIELD_NUMBER: _ClassVar[int]
    PERIOD_END_FIELD_NUMBER: _ClassVar[int]
    SPENT_EUR_FIELD_NUMBER: _ClassVar[int]
    MONTHLY_SPEND_LIMIT_EUR_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    WARNING_TRIGGERED_FIELD_NUMBER: _ClassVar[int]
    LIMIT_REACHED_FIELD_NUMBER: _ClassVar[int]
    period_start: _timestamp_pb2.Timestamp
    period_end: _timestamp_pb2.Timestamp
    spent_eur: float
    monthly_spend_limit_eur: float
    currency: str
    warning_triggered: bool
    limit_reached: bool
    def __init__(self, period_start: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., period_end: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., spent_eur: _Optional[float] = ..., monthly_spend_limit_eur: _Optional[float] = ..., currency: _Optional[str] = ..., warning_triggered: bool = ..., limit_reached: bool = ...) -> None: ...

class GetPricingRequest(_message.Message):
    __slots__ = ("app_id",)
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    def __init__(self, app_id: _Optional[str] = ...) -> None: ...

class PricingEntry(_message.Message):
    __slots__ = ("rule_type", "rule_key", "label", "group_label", "unit", "base_price", "multiplier", "custom", "list_base_price", "list_multiplier")
    RULE_TYPE_FIELD_NUMBER: _ClassVar[int]
    RULE_KEY_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    GROUP_LABEL_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    BASE_PRICE_FIELD_NUMBER: _ClassVar[int]
    MULTIPLIER_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_FIELD_NUMBER: _ClassVar[int]
    LIST_BASE_PRICE_FIELD_NUMBER: _ClassVar[int]
    LIST_MULTIPLIER_FIELD_NUMBER: _ClassVar[int]
    rule_type: str
    rule_key: str
    label: str
    group_label: str
    unit: str
    base_price: float
    multiplier: float
    custom: bool
    list_base_price: float
    list_multiplier: float
    def __init__(self, rule_type: _Optional[str] = ..., rule_key: _Optional[str] = ..., label: _Optional[str] = ..., group_label: _Optional[str] = ..., unit: _Optional[str] = ..., base_price: _Optional[float] = ..., multiplier: _Optional[float] = ..., custom: bool = ..., list_base_price: _Optional[float] = ..., list_multiplier: _Optional[float] = ...) -> None: ...

class GetPricingResponse(_message.Message):
    __slots__ = ("app_id", "currency", "entries")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    currency: str
    entries: _containers.RepeatedCompositeFieldContainer[PricingEntry]
    def __init__(self, app_id: _Optional[str] = ..., currency: _Optional[str] = ..., entries: _Optional[_Iterable[_Union[PricingEntry, _Mapping]]] = ...) -> None: ...
