from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from transcodely.v1 import playback_pb2 as _playback_pb2
from transcodely.v1 import subtitles_pb2 as _subtitles_pb2
from transcodely.v1 import video_text_track_pb2 as _video_text_track_pb2
from transcodely.v1 import viewer_progress_pb2 as _viewer_progress_pb2
from transcodely.v1 import viewer_progress_report_pb2 as _viewer_progress_report_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class VideoStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_STATUS_UNSPECIFIED: _ClassVar[VideoStatus]
    VIDEO_STATUS_UPLOADING: _ClassVar[VideoStatus]
    VIDEO_STATUS_PROCESSING: _ClassVar[VideoStatus]
    VIDEO_STATUS_READY: _ClassVar[VideoStatus]
    VIDEO_STATUS_ERROR: _ClassVar[VideoStatus]
    VIDEO_STATUS_ARCHIVED: _ClassVar[VideoStatus]
    VIDEO_STATUS_DELETED: _ClassVar[VideoStatus]
    VIDEO_STATUS_UPLOADED: _ClassVar[VideoStatus]

class UploadProcessing(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    UPLOAD_PROCESSING_UNSPECIFIED: _ClassVar[UploadProcessing]
    UPLOAD_PROCESSING_AUTO: _ClassVar[UploadProcessing]
    UPLOAD_PROCESSING_NONE: _ClassVar[UploadProcessing]

class VideoVisibility(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_VISIBILITY_UNSPECIFIED: _ClassVar[VideoVisibility]
    VIDEO_VISIBILITY_PUBLIC: _ClassVar[VideoVisibility]
    VIDEO_VISIBILITY_UNLISTED: _ClassVar[VideoVisibility]
    VIDEO_VISIBILITY_PRIVATE: _ClassVar[VideoVisibility]

class VideoTruncationReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_TRUNCATION_REASON_UNSPECIFIED: _ClassVar[VideoTruncationReason]
    VIDEO_TRUNCATION_REASON_FREE_TIER_LIMIT: _ClassVar[VideoTruncationReason]

class FreeTrialStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    FREE_TRIAL_STATUS_UNSPECIFIED: _ClassVar[FreeTrialStatus]
    FREE_TRIAL_STATUS_AVAILABLE: _ClassVar[FreeTrialStatus]
    FREE_TRIAL_STATUS_USED: _ClassVar[FreeTrialStatus]
    FREE_TRIAL_STATUS_UNAVAILABLE: _ClassVar[FreeTrialStatus]

class FreeTrialUnavailableReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    FREE_TRIAL_UNAVAILABLE_REASON_UNSPECIFIED: _ClassVar[FreeTrialUnavailableReason]
    FREE_TRIAL_UNAVAILABLE_REASON_DISABLED: _ClassVar[FreeTrialUnavailableReason]
    FREE_TRIAL_UNAVAILABLE_REASON_EMAIL_NOT_VERIFIED: _ClassVar[FreeTrialUnavailableReason]
    FREE_TRIAL_UNAVAILABLE_REASON_USER_REQUIRED: _ClassVar[FreeTrialUnavailableReason]
    FREE_TRIAL_UNAVAILABLE_REASON_DAILY_LIMIT: _ClassVar[FreeTrialUnavailableReason]

class VideoListOrder(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_LIST_ORDER_UNSPECIFIED: _ClassVar[VideoListOrder]
    VIDEO_LIST_ORDER_CREATED_AT_DESC: _ClassVar[VideoListOrder]
    VIDEO_LIST_ORDER_TITLE_ASC: _ClassVar[VideoListOrder]
    VIDEO_LIST_ORDER_DURATION_DESC: _ClassVar[VideoListOrder]
    VIDEO_LIST_ORDER_SIZE_DESC: _ClassVar[VideoListOrder]

class GuidePageSetting(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    GUIDE_PAGE_SETTING_UNSPECIFIED: _ClassVar[GuidePageSetting]
    GUIDE_PAGE_SETTING_DEFAULT: _ClassVar[GuidePageSetting]
    GUIDE_PAGE_SETTING_ON: _ClassVar[GuidePageSetting]
    GUIDE_PAGE_SETTING_OFF: _ClassVar[GuidePageSetting]

class VideoHighlightStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_HIGHLIGHT_STATUS_UNSPECIFIED: _ClassVar[VideoHighlightStatus]
    VIDEO_HIGHLIGHT_STATUS_PENDING: _ClassVar[VideoHighlightStatus]
    VIDEO_HIGHLIGHT_STATUS_READY: _ClassVar[VideoHighlightStatus]
    VIDEO_HIGHLIGHT_STATUS_FAILED: _ClassVar[VideoHighlightStatus]
VIDEO_STATUS_UNSPECIFIED: VideoStatus
VIDEO_STATUS_UPLOADING: VideoStatus
VIDEO_STATUS_PROCESSING: VideoStatus
VIDEO_STATUS_READY: VideoStatus
VIDEO_STATUS_ERROR: VideoStatus
VIDEO_STATUS_ARCHIVED: VideoStatus
VIDEO_STATUS_DELETED: VideoStatus
VIDEO_STATUS_UPLOADED: VideoStatus
UPLOAD_PROCESSING_UNSPECIFIED: UploadProcessing
UPLOAD_PROCESSING_AUTO: UploadProcessing
UPLOAD_PROCESSING_NONE: UploadProcessing
VIDEO_VISIBILITY_UNSPECIFIED: VideoVisibility
VIDEO_VISIBILITY_PUBLIC: VideoVisibility
VIDEO_VISIBILITY_UNLISTED: VideoVisibility
VIDEO_VISIBILITY_PRIVATE: VideoVisibility
VIDEO_TRUNCATION_REASON_UNSPECIFIED: VideoTruncationReason
VIDEO_TRUNCATION_REASON_FREE_TIER_LIMIT: VideoTruncationReason
FREE_TRIAL_STATUS_UNSPECIFIED: FreeTrialStatus
FREE_TRIAL_STATUS_AVAILABLE: FreeTrialStatus
FREE_TRIAL_STATUS_USED: FreeTrialStatus
FREE_TRIAL_STATUS_UNAVAILABLE: FreeTrialStatus
FREE_TRIAL_UNAVAILABLE_REASON_UNSPECIFIED: FreeTrialUnavailableReason
FREE_TRIAL_UNAVAILABLE_REASON_DISABLED: FreeTrialUnavailableReason
FREE_TRIAL_UNAVAILABLE_REASON_EMAIL_NOT_VERIFIED: FreeTrialUnavailableReason
FREE_TRIAL_UNAVAILABLE_REASON_USER_REQUIRED: FreeTrialUnavailableReason
FREE_TRIAL_UNAVAILABLE_REASON_DAILY_LIMIT: FreeTrialUnavailableReason
VIDEO_LIST_ORDER_UNSPECIFIED: VideoListOrder
VIDEO_LIST_ORDER_CREATED_AT_DESC: VideoListOrder
VIDEO_LIST_ORDER_TITLE_ASC: VideoListOrder
VIDEO_LIST_ORDER_DURATION_DESC: VideoListOrder
VIDEO_LIST_ORDER_SIZE_DESC: VideoListOrder
GUIDE_PAGE_SETTING_UNSPECIFIED: GuidePageSetting
GUIDE_PAGE_SETTING_DEFAULT: GuidePageSetting
GUIDE_PAGE_SETTING_ON: GuidePageSetting
GUIDE_PAGE_SETTING_OFF: GuidePageSetting
VIDEO_HIGHLIGHT_STATUS_UNSPECIFIED: VideoHighlightStatus
VIDEO_HIGHLIGHT_STATUS_PENDING: VideoHighlightStatus
VIDEO_HIGHLIGHT_STATUS_READY: VideoHighlightStatus
VIDEO_HIGHLIGHT_STATUS_FAILED: VideoHighlightStatus

class VideoCostLine(_message.Message):
    __slots__ = ("kind", "amount")
    KIND_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    kind: str
    amount: float
    def __init__(self, kind: _Optional[str] = ..., amount: _Optional[float] = ...) -> None: ...

class Video(_message.Message):
    __slots__ = ("id", "app_id", "source", "status", "visibility", "title", "description", "tags", "input_size_bytes", "input_content_type", "job_id", "preset", "playback_url", "embed_url", "embed_code", "poster_url", "viewer_ticket", "duration_seconds", "hover_preview_url", "hover_preview_mp4_url", "renditions", "text_tracks", "insights", "highlights", "output_size_bytes", "encoding_cost", "captions_cost", "total_cost", "cost_breakdown", "error_message", "created_at", "updated_at", "ready_at", "source_pinned", "source_scheduled_for_deletion_at", "source_deleted_at", "source_expires_at", "guide_page_enabled", "guide_url", "guide_page", "free_trial", "truncation", "object", "expires_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    INPUT_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    INPUT_CONTENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    JOB_ID_FIELD_NUMBER: _ClassVar[int]
    PRESET_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_URL_FIELD_NUMBER: _ClassVar[int]
    EMBED_URL_FIELD_NUMBER: _ClassVar[int]
    EMBED_CODE_FIELD_NUMBER: _ClassVar[int]
    POSTER_URL_FIELD_NUMBER: _ClassVar[int]
    VIEWER_TICKET_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    HOVER_PREVIEW_URL_FIELD_NUMBER: _ClassVar[int]
    HOVER_PREVIEW_MP4_URL_FIELD_NUMBER: _ClassVar[int]
    RENDITIONS_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACKS_FIELD_NUMBER: _ClassVar[int]
    INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    HIGHLIGHTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    ENCODING_COST_FIELD_NUMBER: _ClassVar[int]
    CAPTIONS_COST_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COST_FIELD_NUMBER: _ClassVar[int]
    COST_BREAKDOWN_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    READY_AT_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PINNED_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SCHEDULED_FOR_DELETION_AT_FIELD_NUMBER: _ClassVar[int]
    SOURCE_DELETED_AT_FIELD_NUMBER: _ClassVar[int]
    SOURCE_EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    GUIDE_PAGE_ENABLED_FIELD_NUMBER: _ClassVar[int]
    GUIDE_URL_FIELD_NUMBER: _ClassVar[int]
    GUIDE_PAGE_FIELD_NUMBER: _ClassVar[int]
    FREE_TRIAL_FIELD_NUMBER: _ClassVar[int]
    TRUNCATION_FIELD_NUMBER: _ClassVar[int]
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    source: str
    status: str
    visibility: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    input_size_bytes: int
    input_content_type: str
    job_id: str
    preset: str
    playback_url: str
    embed_url: str
    embed_code: str
    poster_url: str
    viewer_ticket: str
    duration_seconds: float
    hover_preview_url: str
    hover_preview_mp4_url: str
    renditions: _containers.RepeatedCompositeFieldContainer[VideoRendition]
    text_tracks: _containers.RepeatedCompositeFieldContainer[VideoTextTrack]
    insights: _containers.RepeatedCompositeFieldContainer[_subtitles_pb2.TranscriptInsights]
    highlights: _containers.RepeatedCompositeFieldContainer[VideoHighlight]
    output_size_bytes: int
    encoding_cost: float
    captions_cost: float
    total_cost: float
    cost_breakdown: _containers.RepeatedCompositeFieldContainer[VideoCostLine]
    error_message: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    ready_at: _timestamp_pb2.Timestamp
    source_pinned: bool
    source_scheduled_for_deletion_at: _timestamp_pb2.Timestamp
    source_deleted_at: _timestamp_pb2.Timestamp
    source_expires_at: _timestamp_pb2.Timestamp
    guide_page_enabled: bool
    guide_url: str
    guide_page: GuidePageSetting
    free_trial: VideoFreeTrial
    truncation: VideoTruncation
    object: str
    expires_at: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., source: _Optional[str] = ..., status: _Optional[str] = ..., visibility: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., input_size_bytes: _Optional[int] = ..., input_content_type: _Optional[str] = ..., job_id: _Optional[str] = ..., preset: _Optional[str] = ..., playback_url: _Optional[str] = ..., embed_url: _Optional[str] = ..., embed_code: _Optional[str] = ..., poster_url: _Optional[str] = ..., viewer_ticket: _Optional[str] = ..., duration_seconds: _Optional[float] = ..., hover_preview_url: _Optional[str] = ..., hover_preview_mp4_url: _Optional[str] = ..., renditions: _Optional[_Iterable[_Union[VideoRendition, _Mapping]]] = ..., text_tracks: _Optional[_Iterable[_Union[VideoTextTrack, _Mapping]]] = ..., insights: _Optional[_Iterable[_Union[_subtitles_pb2.TranscriptInsights, _Mapping]]] = ..., highlights: _Optional[_Iterable[_Union[VideoHighlight, _Mapping]]] = ..., output_size_bytes: _Optional[int] = ..., encoding_cost: _Optional[float] = ..., captions_cost: _Optional[float] = ..., total_cost: _Optional[float] = ..., cost_breakdown: _Optional[_Iterable[_Union[VideoCostLine, _Mapping]]] = ..., error_message: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., ready_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., source_pinned: bool = ..., source_scheduled_for_deletion_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., source_deleted_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., source_expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., guide_page_enabled: bool = ..., guide_url: _Optional[str] = ..., guide_page: _Optional[_Union[GuidePageSetting, str]] = ..., free_trial: _Optional[_Union[VideoFreeTrial, _Mapping]] = ..., truncation: _Optional[_Union[VideoTruncation, _Mapping]] = ..., object: _Optional[str] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class VideoRendition(_message.Message):
    __slots__ = ("id", "resolution", "codec", "bitrate_kbps", "width", "height", "size_bytes", "quality_tier")
    ID_FIELD_NUMBER: _ClassVar[int]
    RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    CODEC_FIELD_NUMBER: _ClassVar[int]
    BITRATE_KBPS_FIELD_NUMBER: _ClassVar[int]
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    HEIGHT_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    QUALITY_TIER_FIELD_NUMBER: _ClassVar[int]
    id: str
    resolution: str
    codec: str
    bitrate_kbps: int
    width: int
    height: int
    size_bytes: int
    quality_tier: str
    def __init__(self, id: _Optional[str] = ..., resolution: _Optional[str] = ..., codec: _Optional[str] = ..., bitrate_kbps: _Optional[int] = ..., width: _Optional[int] = ..., height: _Optional[int] = ..., size_bytes: _Optional[int] = ..., quality_tier: _Optional[str] = ...) -> None: ...

class VideoTextTrack(_message.Message):
    __slots__ = ("id", "kind", "language", "label", "format", "auto_generated", "in_manifest", "url", "created_at", "transcript_renditions", "translated_from", "updated_at", "cue_style", "is_default", "style_variant", "stale", "status", "uploaded", "failure_message")
    ID_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    AUTO_GENERATED_FIELD_NUMBER: _ClassVar[int]
    IN_MANIFEST_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    TRANSCRIPT_RENDITIONS_FIELD_NUMBER: _ClassVar[int]
    TRANSLATED_FROM_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    IS_DEFAULT_FIELD_NUMBER: _ClassVar[int]
    STYLE_VARIANT_FIELD_NUMBER: _ClassVar[int]
    STALE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    UPLOADED_FIELD_NUMBER: _ClassVar[int]
    FAILURE_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    id: str
    kind: str
    language: str
    label: str
    format: str
    auto_generated: bool
    in_manifest: bool
    url: str
    created_at: _timestamp_pb2.Timestamp
    transcript_renditions: _containers.RepeatedCompositeFieldContainer[_subtitles_pb2.TranscriptRendition]
    translated_from: str
    updated_at: _timestamp_pb2.Timestamp
    cue_style: _subtitles_pb2.CueStyle
    is_default: bool
    style_variant: _subtitles_pb2.CueStylePreset
    stale: bool
    status: _video_text_track_pb2.VideoTextTrackStatus
    uploaded: bool
    failure_message: str
    def __init__(self, id: _Optional[str] = ..., kind: _Optional[str] = ..., language: _Optional[str] = ..., label: _Optional[str] = ..., format: _Optional[str] = ..., auto_generated: bool = ..., in_manifest: bool = ..., url: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., transcript_renditions: _Optional[_Iterable[_Union[_subtitles_pb2.TranscriptRendition, _Mapping]]] = ..., translated_from: _Optional[str] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., is_default: bool = ..., style_variant: _Optional[_Union[_subtitles_pb2.CueStylePreset, str]] = ..., stale: bool = ..., status: _Optional[_Union[_video_text_track_pb2.VideoTextTrackStatus, str]] = ..., uploaded: bool = ..., failure_message: _Optional[str] = ...) -> None: ...

class CreateUploadRequest(_message.Message):
    __slots__ = ("app_id", "filename", "content_type", "size_bytes", "title", "description", "tags", "visibility", "preset", "hover_previews", "auto_captions", "auto_insights", "highlights", "source_pinned", "auto_translations", "cue_style", "free_trial", "processing", "expires_at")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    FILENAME_FIELD_NUMBER: _ClassVar[int]
    CONTENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    PRESET_FIELD_NUMBER: _ClassVar[int]
    HOVER_PREVIEWS_FIELD_NUMBER: _ClassVar[int]
    AUTO_CAPTIONS_FIELD_NUMBER: _ClassVar[int]
    AUTO_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    HIGHLIGHTS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PINNED_FIELD_NUMBER: _ClassVar[int]
    AUTO_TRANSLATIONS_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    FREE_TRIAL_FIELD_NUMBER: _ClassVar[int]
    PROCESSING_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    filename: str
    content_type: str
    size_bytes: int
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    visibility: str
    preset: str
    hover_previews: bool
    auto_captions: bool
    auto_insights: bool
    highlights: HighlightsConfig
    source_pinned: bool
    auto_translations: _containers.RepeatedScalarFieldContainer[str]
    cue_style: _subtitles_pb2.CueStyle
    free_trial: FreeTrialOptions
    processing: UploadProcessing
    expires_at: _timestamp_pb2.Timestamp
    def __init__(self, app_id: _Optional[str] = ..., filename: _Optional[str] = ..., content_type: _Optional[str] = ..., size_bytes: _Optional[int] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., visibility: _Optional[str] = ..., preset: _Optional[str] = ..., hover_previews: bool = ..., auto_captions: bool = ..., auto_insights: bool = ..., highlights: _Optional[_Union[HighlightsConfig, _Mapping]] = ..., source_pinned: bool = ..., auto_translations: _Optional[_Iterable[str]] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., free_trial: _Optional[_Union[FreeTrialOptions, _Mapping]] = ..., processing: _Optional[_Union[UploadProcessing, str]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CreateUploadResponse(_message.Message):
    __slots__ = ("video", "upload_url", "upload_expires_at")
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    video: Video
    upload_url: str
    upload_expires_at: _timestamp_pb2.Timestamp
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ..., upload_url: _Optional[str] = ..., upload_expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CompleteUploadRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class CompleteUploadResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class CreateFromUrlRequest(_message.Message):
    __slots__ = ("app_id", "url", "title", "description", "tags", "visibility", "preset", "hover_previews", "auto_captions", "auto_insights", "highlights", "source_pinned", "auto_translations", "cue_style", "free_trial", "expires_at")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    PRESET_FIELD_NUMBER: _ClassVar[int]
    HOVER_PREVIEWS_FIELD_NUMBER: _ClassVar[int]
    AUTO_CAPTIONS_FIELD_NUMBER: _ClassVar[int]
    AUTO_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    HIGHLIGHTS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PINNED_FIELD_NUMBER: _ClassVar[int]
    AUTO_TRANSLATIONS_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    FREE_TRIAL_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    url: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    visibility: str
    preset: str
    hover_previews: bool
    auto_captions: bool
    auto_insights: bool
    highlights: HighlightsConfig
    source_pinned: bool
    auto_translations: _containers.RepeatedScalarFieldContainer[str]
    cue_style: _subtitles_pb2.CueStyle
    free_trial: FreeTrialOptions
    expires_at: _timestamp_pb2.Timestamp
    def __init__(self, app_id: _Optional[str] = ..., url: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., visibility: _Optional[str] = ..., preset: _Optional[str] = ..., hover_previews: bool = ..., auto_captions: bool = ..., auto_insights: bool = ..., highlights: _Optional[_Union[HighlightsConfig, _Mapping]] = ..., source_pinned: bool = ..., auto_translations: _Optional[_Iterable[str]] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., free_trial: _Optional[_Union[FreeTrialOptions, _Mapping]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CreateFromUrlResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class FreeTrialOptions(_message.Message):
    __slots__ = ("source_duration_seconds",)
    SOURCE_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    source_duration_seconds: float
    def __init__(self, source_duration_seconds: _Optional[float] = ...) -> None: ...

class VideoFreeTrial(_message.Message):
    __slots__ = ("max_duration_seconds", "clipped")
    MAX_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    CLIPPED_FIELD_NUMBER: _ClassVar[int]
    max_duration_seconds: int
    clipped: bool
    def __init__(self, max_duration_seconds: _Optional[int] = ..., clipped: bool = ...) -> None: ...

class VideoTruncation(_message.Message):
    __slots__ = ("reason", "source_duration_seconds", "encoded_duration_seconds")
    REASON_FIELD_NUMBER: _ClassVar[int]
    SOURCE_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    ENCODED_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    reason: VideoTruncationReason
    source_duration_seconds: float
    encoded_duration_seconds: float
    def __init__(self, reason: _Optional[_Union[VideoTruncationReason, str]] = ..., source_duration_seconds: _Optional[float] = ..., encoded_duration_seconds: _Optional[float] = ...) -> None: ...

class GetFreeTrialRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetFreeTrialResponse(_message.Message):
    __slots__ = ("free_trial",)
    FREE_TRIAL_FIELD_NUMBER: _ClassVar[int]
    free_trial: FreeTrial
    def __init__(self, free_trial: _Optional[_Union[FreeTrial, _Mapping]] = ...) -> None: ...

class FreeTrial(_message.Message):
    __slots__ = ("status", "unavailable_reason", "max_duration_seconds", "max_upload_bytes", "video_id")
    STATUS_FIELD_NUMBER: _ClassVar[int]
    UNAVAILABLE_REASON_FIELD_NUMBER: _ClassVar[int]
    MAX_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    MAX_UPLOAD_BYTES_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    status: FreeTrialStatus
    unavailable_reason: FreeTrialUnavailableReason
    max_duration_seconds: int
    max_upload_bytes: int
    video_id: str
    def __init__(self, status: _Optional[_Union[FreeTrialStatus, str]] = ..., unavailable_reason: _Optional[_Union[FreeTrialUnavailableReason, str]] = ..., max_duration_seconds: _Optional[int] = ..., max_upload_bytes: _Optional[int] = ..., video_id: _Optional[str] = ...) -> None: ...

class UploadPart(_message.Message):
    __slots__ = ("part_number", "upload_url")
    PART_NUMBER_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    part_number: int
    upload_url: str
    def __init__(self, part_number: _Optional[int] = ..., upload_url: _Optional[str] = ...) -> None: ...

class CompletedPart(_message.Message):
    __slots__ = ("part_number", "etag")
    PART_NUMBER_FIELD_NUMBER: _ClassVar[int]
    ETAG_FIELD_NUMBER: _ClassVar[int]
    part_number: int
    etag: str
    def __init__(self, part_number: _Optional[int] = ..., etag: _Optional[str] = ...) -> None: ...

class CreateMultipartUploadRequest(_message.Message):
    __slots__ = ("app_id", "filename", "content_type", "size_bytes", "total_parts", "part_size_bytes", "title", "description", "tags", "visibility", "preset", "hover_previews", "auto_captions", "auto_insights", "highlights", "source_pinned", "auto_translations", "cue_style", "free_trial", "processing", "expires_at")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    FILENAME_FIELD_NUMBER: _ClassVar[int]
    CONTENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    TOTAL_PARTS_FIELD_NUMBER: _ClassVar[int]
    PART_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    PRESET_FIELD_NUMBER: _ClassVar[int]
    HOVER_PREVIEWS_FIELD_NUMBER: _ClassVar[int]
    AUTO_CAPTIONS_FIELD_NUMBER: _ClassVar[int]
    AUTO_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    HIGHLIGHTS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PINNED_FIELD_NUMBER: _ClassVar[int]
    AUTO_TRANSLATIONS_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    FREE_TRIAL_FIELD_NUMBER: _ClassVar[int]
    PROCESSING_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    filename: str
    content_type: str
    size_bytes: int
    total_parts: int
    part_size_bytes: int
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    visibility: str
    preset: str
    hover_previews: bool
    auto_captions: bool
    auto_insights: bool
    highlights: HighlightsConfig
    source_pinned: bool
    auto_translations: _containers.RepeatedScalarFieldContainer[str]
    cue_style: _subtitles_pb2.CueStyle
    free_trial: FreeTrialOptions
    processing: UploadProcessing
    expires_at: _timestamp_pb2.Timestamp
    def __init__(self, app_id: _Optional[str] = ..., filename: _Optional[str] = ..., content_type: _Optional[str] = ..., size_bytes: _Optional[int] = ..., total_parts: _Optional[int] = ..., part_size_bytes: _Optional[int] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., visibility: _Optional[str] = ..., preset: _Optional[str] = ..., hover_previews: bool = ..., auto_captions: bool = ..., auto_insights: bool = ..., highlights: _Optional[_Union[HighlightsConfig, _Mapping]] = ..., source_pinned: bool = ..., auto_translations: _Optional[_Iterable[str]] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., free_trial: _Optional[_Union[FreeTrialOptions, _Mapping]] = ..., processing: _Optional[_Union[UploadProcessing, str]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CreateMultipartUploadResponse(_message.Message):
    __slots__ = ("video", "upload_id", "parts", "urls_expire_at")
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    PARTS_FIELD_NUMBER: _ClassVar[int]
    URLS_EXPIRE_AT_FIELD_NUMBER: _ClassVar[int]
    video: Video
    upload_id: str
    parts: _containers.RepeatedCompositeFieldContainer[UploadPart]
    urls_expire_at: _timestamp_pb2.Timestamp
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ..., upload_id: _Optional[str] = ..., parts: _Optional[_Iterable[_Union[UploadPart, _Mapping]]] = ..., urls_expire_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class GetUploadPartUrlsRequest(_message.Message):
    __slots__ = ("id", "upload_id", "part_numbers")
    ID_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    PART_NUMBERS_FIELD_NUMBER: _ClassVar[int]
    id: str
    upload_id: str
    part_numbers: _containers.RepeatedScalarFieldContainer[int]
    def __init__(self, id: _Optional[str] = ..., upload_id: _Optional[str] = ..., part_numbers: _Optional[_Iterable[int]] = ...) -> None: ...

class GetUploadPartUrlsResponse(_message.Message):
    __slots__ = ("parts", "urls_expire_at")
    PARTS_FIELD_NUMBER: _ClassVar[int]
    URLS_EXPIRE_AT_FIELD_NUMBER: _ClassVar[int]
    parts: _containers.RepeatedCompositeFieldContainer[UploadPart]
    urls_expire_at: _timestamp_pb2.Timestamp
    def __init__(self, parts: _Optional[_Iterable[_Union[UploadPart, _Mapping]]] = ..., urls_expire_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class GetMultipartUploadRequest(_message.Message):
    __slots__ = ("id", "upload_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    upload_id: str
    def __init__(self, id: _Optional[str] = ..., upload_id: _Optional[str] = ...) -> None: ...

class GetMultipartUploadResponse(_message.Message):
    __slots__ = ("upload_id", "total_parts", "size_bytes", "uploaded_parts")
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    TOTAL_PARTS_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    UPLOADED_PARTS_FIELD_NUMBER: _ClassVar[int]
    upload_id: str
    total_parts: int
    size_bytes: int
    uploaded_parts: _containers.RepeatedCompositeFieldContainer[UploadedPart]
    def __init__(self, upload_id: _Optional[str] = ..., total_parts: _Optional[int] = ..., size_bytes: _Optional[int] = ..., uploaded_parts: _Optional[_Iterable[_Union[UploadedPart, _Mapping]]] = ...) -> None: ...

class UploadedPart(_message.Message):
    __slots__ = ("part_number", "etag", "size_bytes")
    PART_NUMBER_FIELD_NUMBER: _ClassVar[int]
    ETAG_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    part_number: int
    etag: str
    size_bytes: int
    def __init__(self, part_number: _Optional[int] = ..., etag: _Optional[str] = ..., size_bytes: _Optional[int] = ...) -> None: ...

class CompleteMultipartUploadRequest(_message.Message):
    __slots__ = ("id", "upload_id", "parts")
    ID_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    PARTS_FIELD_NUMBER: _ClassVar[int]
    id: str
    upload_id: str
    parts: _containers.RepeatedCompositeFieldContainer[CompletedPart]
    def __init__(self, id: _Optional[str] = ..., upload_id: _Optional[str] = ..., parts: _Optional[_Iterable[_Union[CompletedPart, _Mapping]]] = ...) -> None: ...

class CompleteMultipartUploadResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class AbortMultipartUploadRequest(_message.Message):
    __slots__ = ("id", "upload_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    upload_id: str
    def __init__(self, id: _Optional[str] = ..., upload_id: _Optional[str] = ...) -> None: ...

class AbortMultipartUploadResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetVideoRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class GetVideoResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class ListVideosRequest(_message.Message):
    __slots__ = ("page_size", "page_token", "status", "app_id", "query", "tags", "visibility", "order_by")
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    ORDER_BY_FIELD_NUMBER: _ClassVar[int]
    page_size: int
    page_token: str
    status: str
    app_id: str
    query: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    visibility: str
    order_by: VideoListOrder
    def __init__(self, page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., status: _Optional[str] = ..., app_id: _Optional[str] = ..., query: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., visibility: _Optional[str] = ..., order_by: _Optional[_Union[VideoListOrder, str]] = ...) -> None: ...

class ListVideosResponse(_message.Message):
    __slots__ = ("videos", "next_page_token", "total_count")
    VIDEOS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    videos: _containers.RepeatedCompositeFieldContainer[Video]
    next_page_token: str
    total_count: int
    def __init__(self, videos: _Optional[_Iterable[_Union[Video, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., total_count: _Optional[int] = ...) -> None: ...

class UpdateVideoRequest(_message.Message):
    __slots__ = ("id", "title", "description", "tags", "visibility", "clear_tags", "source_pinned", "guide_page", "expires_at", "clear_expires_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    CLEAR_TAGS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PINNED_FIELD_NUMBER: _ClassVar[int]
    GUIDE_PAGE_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    CLEAR_EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    visibility: str
    clear_tags: bool
    source_pinned: bool
    guide_page: GuidePageSetting
    expires_at: _timestamp_pb2.Timestamp
    clear_expires_at: bool
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., visibility: _Optional[str] = ..., clear_tags: bool = ..., source_pinned: bool = ..., guide_page: _Optional[_Union[GuidePageSetting, str]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., clear_expires_at: bool = ...) -> None: ...

class UpdateVideoResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class DeleteVideoRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class DeleteVideoResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class WatchVideoRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class WatchVideoResponse(_message.Message):
    __slots__ = ("video", "event_type")
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    EVENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    video: Video
    event_type: str
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ..., event_type: _Optional[str] = ...) -> None: ...

class GetUsageRequest(_message.Message):
    __slots__ = ("billing_month",)
    BILLING_MONTH_FIELD_NUMBER: _ClassVar[int]
    billing_month: str
    def __init__(self, billing_month: _Optional[str] = ...) -> None: ...

class GetUsageResponse(_message.Message):
    __slots__ = ("usage",)
    USAGE_FIELD_NUMBER: _ClassVar[int]
    usage: UsageSummary
    def __init__(self, usage: _Optional[_Union[UsageSummary, _Mapping]] = ...) -> None: ...

class UsageSummary(_message.Message):
    __slots__ = ("billing_month", "videos_encoded", "encoding_minutes", "encoding_cost", "storage_gb_avg", "storage_cost", "videos_hosted", "retained_source_gb_avg", "retained_source_cost", "egress_gb", "egress_cost", "total_requests", "egress_by_region", "total_cost", "currency", "hosting_estimated_from", "daily")
    BILLING_MONTH_FIELD_NUMBER: _ClassVar[int]
    VIDEOS_ENCODED_FIELD_NUMBER: _ClassVar[int]
    ENCODING_MINUTES_FIELD_NUMBER: _ClassVar[int]
    ENCODING_COST_FIELD_NUMBER: _ClassVar[int]
    STORAGE_GB_AVG_FIELD_NUMBER: _ClassVar[int]
    STORAGE_COST_FIELD_NUMBER: _ClassVar[int]
    VIDEOS_HOSTED_FIELD_NUMBER: _ClassVar[int]
    RETAINED_SOURCE_GB_AVG_FIELD_NUMBER: _ClassVar[int]
    RETAINED_SOURCE_COST_FIELD_NUMBER: _ClassVar[int]
    EGRESS_GB_FIELD_NUMBER: _ClassVar[int]
    EGRESS_COST_FIELD_NUMBER: _ClassVar[int]
    TOTAL_REQUESTS_FIELD_NUMBER: _ClassVar[int]
    EGRESS_BY_REGION_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COST_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    HOSTING_ESTIMATED_FROM_FIELD_NUMBER: _ClassVar[int]
    DAILY_FIELD_NUMBER: _ClassVar[int]
    billing_month: str
    videos_encoded: int
    encoding_minutes: float
    encoding_cost: float
    storage_gb_avg: float
    storage_cost: float
    videos_hosted: int
    retained_source_gb_avg: float
    retained_source_cost: float
    egress_gb: float
    egress_cost: float
    total_requests: int
    egress_by_region: _containers.RepeatedCompositeFieldContainer[RegionEgressUsage]
    total_cost: float
    currency: str
    hosting_estimated_from: str
    daily: _containers.RepeatedCompositeFieldContainer[DailyUsage]
    def __init__(self, billing_month: _Optional[str] = ..., videos_encoded: _Optional[int] = ..., encoding_minutes: _Optional[float] = ..., encoding_cost: _Optional[float] = ..., storage_gb_avg: _Optional[float] = ..., storage_cost: _Optional[float] = ..., videos_hosted: _Optional[int] = ..., retained_source_gb_avg: _Optional[float] = ..., retained_source_cost: _Optional[float] = ..., egress_gb: _Optional[float] = ..., egress_cost: _Optional[float] = ..., total_requests: _Optional[int] = ..., egress_by_region: _Optional[_Iterable[_Union[RegionEgressUsage, _Mapping]]] = ..., total_cost: _Optional[float] = ..., currency: _Optional[str] = ..., hosting_estimated_from: _Optional[str] = ..., daily: _Optional[_Iterable[_Union[DailyUsage, _Mapping]]] = ...) -> None: ...

class DailyUsage(_message.Message):
    __slots__ = ("date", "storage_bytes", "egress_bytes", "request_count", "encoding_cost", "egress_by_region")
    DATE_FIELD_NUMBER: _ClassVar[int]
    STORAGE_BYTES_FIELD_NUMBER: _ClassVar[int]
    EGRESS_BYTES_FIELD_NUMBER: _ClassVar[int]
    REQUEST_COUNT_FIELD_NUMBER: _ClassVar[int]
    ENCODING_COST_FIELD_NUMBER: _ClassVar[int]
    EGRESS_BY_REGION_FIELD_NUMBER: _ClassVar[int]
    date: str
    storage_bytes: int
    egress_bytes: int
    request_count: int
    encoding_cost: float
    egress_by_region: _containers.RepeatedCompositeFieldContainer[RegionEgressBytes]
    def __init__(self, date: _Optional[str] = ..., storage_bytes: _Optional[int] = ..., egress_bytes: _Optional[int] = ..., request_count: _Optional[int] = ..., encoding_cost: _Optional[float] = ..., egress_by_region: _Optional[_Iterable[_Union[RegionEgressBytes, _Mapping]]] = ...) -> None: ...

class RegionEgressUsage(_message.Message):
    __slots__ = ("region", "egress_bytes", "egress_gb", "egress_cost")
    REGION_FIELD_NUMBER: _ClassVar[int]
    EGRESS_BYTES_FIELD_NUMBER: _ClassVar[int]
    EGRESS_GB_FIELD_NUMBER: _ClassVar[int]
    EGRESS_COST_FIELD_NUMBER: _ClassVar[int]
    region: str
    egress_bytes: int
    egress_gb: float
    egress_cost: float
    def __init__(self, region: _Optional[str] = ..., egress_bytes: _Optional[int] = ..., egress_gb: _Optional[float] = ..., egress_cost: _Optional[float] = ...) -> None: ...

class RegionEgressBytes(_message.Message):
    __slots__ = ("region", "egress_bytes")
    REGION_FIELD_NUMBER: _ClassVar[int]
    EGRESS_BYTES_FIELD_NUMBER: _ClassVar[int]
    region: str
    egress_bytes: int
    def __init__(self, region: _Optional[str] = ..., egress_bytes: _Optional[int] = ...) -> None: ...

class GetStatsRequest(_message.Message):
    __slots__ = ("video_id", "start_date", "end_date")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    start_date: str
    end_date: str
    def __init__(self, video_id: _Optional[str] = ..., start_date: _Optional[str] = ..., end_date: _Optional[str] = ...) -> None: ...

class GetStatsResponse(_message.Message):
    __slots__ = ("daily", "totals")
    DAILY_FIELD_NUMBER: _ClassVar[int]
    TOTALS_FIELD_NUMBER: _ClassVar[int]
    daily: _containers.RepeatedCompositeFieldContainer[VideoStatsDay]
    totals: VideoStatsTotals
    def __init__(self, daily: _Optional[_Iterable[_Union[VideoStatsDay, _Mapping]]] = ..., totals: _Optional[_Union[VideoStatsTotals, _Mapping]] = ...) -> None: ...

class VideoStatsDay(_message.Message):
    __slots__ = ("date", "plays", "watch_seconds", "unique_viewers")
    DATE_FIELD_NUMBER: _ClassVar[int]
    PLAYS_FIELD_NUMBER: _ClassVar[int]
    WATCH_SECONDS_FIELD_NUMBER: _ClassVar[int]
    UNIQUE_VIEWERS_FIELD_NUMBER: _ClassVar[int]
    date: str
    plays: int
    watch_seconds: int
    unique_viewers: int
    def __init__(self, date: _Optional[str] = ..., plays: _Optional[int] = ..., watch_seconds: _Optional[int] = ..., unique_viewers: _Optional[int] = ...) -> None: ...

class VideoStatsTotals(_message.Message):
    __slots__ = ("plays", "watch_seconds", "unique_viewers")
    PLAYS_FIELD_NUMBER: _ClassVar[int]
    WATCH_SECONDS_FIELD_NUMBER: _ClassVar[int]
    UNIQUE_VIEWERS_FIELD_NUMBER: _ClassVar[int]
    plays: int
    watch_seconds: int
    unique_viewers: int
    def __init__(self, plays: _Optional[int] = ..., watch_seconds: _Optional[int] = ..., unique_viewers: _Optional[int] = ...) -> None: ...

class ListTopVideosRequest(_message.Message):
    __slots__ = ("app_id", "start_date", "end_date", "limit")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    start_date: str
    end_date: str
    limit: int
    def __init__(self, app_id: _Optional[str] = ..., start_date: _Optional[str] = ..., end_date: _Optional[str] = ..., limit: _Optional[int] = ...) -> None: ...

class ListTopVideosResponse(_message.Message):
    __slots__ = ("items",)
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[TopVideo]
    def __init__(self, items: _Optional[_Iterable[_Union[TopVideo, _Mapping]]] = ...) -> None: ...

class TopVideo(_message.Message):
    __slots__ = ("video_id", "title", "poster_url", "plays", "watch_seconds", "unique_viewers")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    POSTER_URL_FIELD_NUMBER: _ClassVar[int]
    PLAYS_FIELD_NUMBER: _ClassVar[int]
    WATCH_SECONDS_FIELD_NUMBER: _ClassVar[int]
    UNIQUE_VIEWERS_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    title: str
    poster_url: str
    plays: int
    watch_seconds: int
    unique_viewers: int
    def __init__(self, video_id: _Optional[str] = ..., title: _Optional[str] = ..., poster_url: _Optional[str] = ..., plays: _Optional[int] = ..., watch_seconds: _Optional[int] = ..., unique_viewers: _Optional[int] = ...) -> None: ...

class GetPlaybackSeriesRequest(_message.Message):
    __slots__ = ("app_id", "start_date", "end_date")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    start_date: str
    end_date: str
    def __init__(self, app_id: _Optional[str] = ..., start_date: _Optional[str] = ..., end_date: _Optional[str] = ...) -> None: ...

class GetPlaybackSeriesResponse(_message.Message):
    __slots__ = ("daily", "totals", "start_date", "end_date")
    DAILY_FIELD_NUMBER: _ClassVar[int]
    TOTALS_FIELD_NUMBER: _ClassVar[int]
    START_DATE_FIELD_NUMBER: _ClassVar[int]
    END_DATE_FIELD_NUMBER: _ClassVar[int]
    daily: _containers.RepeatedCompositeFieldContainer[VideoStatsDay]
    totals: VideoStatsTotals
    start_date: str
    end_date: str
    def __init__(self, daily: _Optional[_Iterable[_Union[VideoStatsDay, _Mapping]]] = ..., totals: _Optional[_Union[VideoStatsTotals, _Mapping]] = ..., start_date: _Optional[str] = ..., end_date: _Optional[str] = ...) -> None: ...

class GetSourceDownloadUrlRequest(_message.Message):
    __slots__ = ("video_id",)
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    def __init__(self, video_id: _Optional[str] = ...) -> None: ...

class GetSourceDownloadUrlResponse(_message.Message):
    __slots__ = ("download_url", "expires_at", "size_bytes", "content_type")
    DOWNLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    CONTENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    download_url: str
    expires_at: _timestamp_pb2.Timestamp
    size_bytes: int
    content_type: str
    def __init__(self, download_url: _Optional[str] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., size_bytes: _Optional[int] = ..., content_type: _Optional[str] = ...) -> None: ...

class GetSeoMarkupRequest(_message.Message):
    __slots__ = ("video_id", "watch_url", "deep_link_param", "language")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    WATCH_URL_FIELD_NUMBER: _ClassVar[int]
    DEEP_LINK_PARAM_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    watch_url: str
    deep_link_param: str
    language: str
    def __init__(self, video_id: _Optional[str] = ..., watch_url: _Optional[str] = ..., deep_link_param: _Optional[str] = ..., language: _Optional[str] = ...) -> None: ...

class GetSeoMarkupResponse(_message.Message):
    __slots__ = ("json_ld", "sitemap_entry", "html_fragment")
    JSON_LD_FIELD_NUMBER: _ClassVar[int]
    SITEMAP_ENTRY_FIELD_NUMBER: _ClassVar[int]
    HTML_FRAGMENT_FIELD_NUMBER: _ClassVar[int]
    json_ld: str
    sitemap_entry: str
    html_fragment: str
    def __init__(self, json_ld: _Optional[str] = ..., sitemap_entry: _Optional[str] = ..., html_fragment: _Optional[str] = ...) -> None: ...

class GenerateInsightsRequest(_message.Message):
    __slots__ = ("id", "language", "hint", "glossary", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    HINT_FIELD_NUMBER: _ClassVar[int]
    GLOSSARY_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    language: str
    hint: str
    glossary: str
    app_id: str
    def __init__(self, id: _Optional[str] = ..., language: _Optional[str] = ..., hint: _Optional[str] = ..., glossary: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class GenerateInsightsResponse(_message.Message):
    __slots__ = ("insights",)
    INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    insights: _subtitles_pb2.TranscriptInsights
    def __init__(self, insights: _Optional[_Union[_subtitles_pb2.TranscriptInsights, _Mapping]] = ...) -> None: ...

class TranslateCaptionsRequest(_message.Message):
    __slots__ = ("id", "source_language", "target_languages", "include_insights", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    TARGET_LANGUAGES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    source_language: str
    target_languages: _containers.RepeatedScalarFieldContainer[str]
    include_insights: bool
    app_id: str
    def __init__(self, id: _Optional[str] = ..., source_language: _Optional[str] = ..., target_languages: _Optional[_Iterable[str]] = ..., include_insights: bool = ..., app_id: _Optional[str] = ...) -> None: ...

class TranslationInFlight(_message.Message):
    __slots__ = ("language", "job_id")
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    JOB_ID_FIELD_NUMBER: _ClassVar[int]
    language: str
    job_id: str
    def __init__(self, language: _Optional[str] = ..., job_id: _Optional[str] = ...) -> None: ...

class TranslateCaptionsResponse(_message.Message):
    __slots__ = ("job_id", "video_id", "source_language", "target_languages", "in_flight", "estimated_fee_eur", "insights_included")
    JOB_ID_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    TARGET_LANGUAGES_FIELD_NUMBER: _ClassVar[int]
    IN_FLIGHT_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_FEE_EUR_FIELD_NUMBER: _ClassVar[int]
    INSIGHTS_INCLUDED_FIELD_NUMBER: _ClassVar[int]
    job_id: str
    video_id: str
    source_language: str
    target_languages: _containers.RepeatedScalarFieldContainer[str]
    in_flight: _containers.RepeatedCompositeFieldContainer[TranslationInFlight]
    estimated_fee_eur: float
    insights_included: bool
    def __init__(self, job_id: _Optional[str] = ..., video_id: _Optional[str] = ..., source_language: _Optional[str] = ..., target_languages: _Optional[_Iterable[str]] = ..., in_flight: _Optional[_Iterable[_Union[TranslationInFlight, _Mapping]]] = ..., estimated_fee_eur: _Optional[float] = ..., insights_included: bool = ...) -> None: ...

class RestyleCaptionsRequest(_message.Message):
    __slots__ = ("id", "language", "cue_style", "app_id", "make_default")
    ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    MAKE_DEFAULT_FIELD_NUMBER: _ClassVar[int]
    id: str
    language: str
    cue_style: _subtitles_pb2.CueStyle
    app_id: str
    make_default: bool
    def __init__(self, id: _Optional[str] = ..., language: _Optional[str] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., app_id: _Optional[str] = ..., make_default: bool = ...) -> None: ...

class RestyleCaptionsResponse(_message.Message):
    __slots__ = ("job_id", "video_id", "language", "cue_style", "style_variant", "adds_variant")
    JOB_ID_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    CUE_STYLE_FIELD_NUMBER: _ClassVar[int]
    STYLE_VARIANT_FIELD_NUMBER: _ClassVar[int]
    ADDS_VARIANT_FIELD_NUMBER: _ClassVar[int]
    job_id: str
    video_id: str
    language: str
    cue_style: _subtitles_pb2.CueStyle
    style_variant: _subtitles_pb2.CueStylePreset
    adds_variant: bool
    def __init__(self, job_id: _Optional[str] = ..., video_id: _Optional[str] = ..., language: _Optional[str] = ..., cue_style: _Optional[_Union[_subtitles_pb2.CueStyle, _Mapping]] = ..., style_variant: _Optional[_Union[_subtitles_pb2.CueStylePreset, str]] = ..., adds_variant: bool = ...) -> None: ...

class SetDefaultCaptionStyleRequest(_message.Message):
    __slots__ = ("id", "language", "style_variant", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    STYLE_VARIANT_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    language: str
    style_variant: _subtitles_pb2.CueStylePreset
    app_id: str
    def __init__(self, id: _Optional[str] = ..., language: _Optional[str] = ..., style_variant: _Optional[_Union[_subtitles_pb2.CueStylePreset, str]] = ..., app_id: _Optional[str] = ...) -> None: ...

class SetDefaultCaptionStyleResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class DeleteCaptionStyleRequest(_message.Message):
    __slots__ = ("id", "language", "style_variant", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    STYLE_VARIANT_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    language: str
    style_variant: _subtitles_pb2.CueStylePreset
    app_id: str
    def __init__(self, id: _Optional[str] = ..., language: _Optional[str] = ..., style_variant: _Optional[_Union[_subtitles_pb2.CueStylePreset, str]] = ..., app_id: _Optional[str] = ...) -> None: ...

class DeleteCaptionStyleResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...

class HighlightsConfig(_message.Message):
    __slots__ = ("enabled", "max_count", "min_seconds", "max_seconds", "padding_seconds")
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    MAX_COUNT_FIELD_NUMBER: _ClassVar[int]
    MIN_SECONDS_FIELD_NUMBER: _ClassVar[int]
    MAX_SECONDS_FIELD_NUMBER: _ClassVar[int]
    PADDING_SECONDS_FIELD_NUMBER: _ClassVar[int]
    enabled: bool
    max_count: int
    min_seconds: float
    max_seconds: float
    padding_seconds: float
    def __init__(self, enabled: bool = ..., max_count: _Optional[int] = ..., min_seconds: _Optional[float] = ..., max_seconds: _Optional[float] = ..., padding_seconds: _Optional[float] = ...) -> None: ...

class VideoHighlight(_message.Message):
    __slots__ = ("id", "start_seconds", "end_seconds", "title", "status", "error_code", "playback_url", "poster_url", "duration_seconds", "job_id", "language", "created_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    START_SECONDS_FIELD_NUMBER: _ClassVar[int]
    END_SECONDS_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_URL_FIELD_NUMBER: _ClassVar[int]
    POSTER_URL_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    JOB_ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    start_seconds: float
    end_seconds: float
    title: str
    status: VideoHighlightStatus
    error_code: str
    playback_url: str
    poster_url: str
    duration_seconds: float
    job_id: str
    language: str
    created_at: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., start_seconds: _Optional[float] = ..., end_seconds: _Optional[float] = ..., title: _Optional[str] = ..., status: _Optional[_Union[VideoHighlightStatus, str]] = ..., error_code: _Optional[str] = ..., playback_url: _Optional[str] = ..., poster_url: _Optional[str] = ..., duration_seconds: _Optional[float] = ..., job_id: _Optional[str] = ..., language: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class GenerateHighlightsRequest(_message.Message):
    __slots__ = ("id", "language", "config", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    CONFIG_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    language: str
    config: HighlightsConfig
    app_id: str
    def __init__(self, id: _Optional[str] = ..., language: _Optional[str] = ..., config: _Optional[_Union[HighlightsConfig, _Mapping]] = ..., app_id: _Optional[str] = ...) -> None: ...

class GenerateHighlightsResponse(_message.Message):
    __slots__ = ("highlights",)
    HIGHLIGHTS_FIELD_NUMBER: _ClassVar[int]
    highlights: _containers.RepeatedCompositeFieldContainer[VideoHighlight]
    def __init__(self, highlights: _Optional[_Iterable[_Union[VideoHighlight, _Mapping]]] = ...) -> None: ...

class CreateTextTrackResponse(_message.Message):
    __slots__ = ("text_track", "upload_url", "upload_url_expires_at")
    TEXT_TRACK_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_URL_EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    text_track: VideoTextTrack
    upload_url: str
    upload_url_expires_at: _timestamp_pb2.Timestamp
    def __init__(self, text_track: _Optional[_Union[VideoTextTrack, _Mapping]] = ..., upload_url: _Optional[str] = ..., upload_url_expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CompleteTextTrackUploadResponse(_message.Message):
    __slots__ = ("text_track",)
    TEXT_TRACK_FIELD_NUMBER: _ClassVar[int]
    text_track: VideoTextTrack
    def __init__(self, text_track: _Optional[_Union[VideoTextTrack, _Mapping]] = ...) -> None: ...

class DeleteTextTrackResponse(_message.Message):
    __slots__ = ("video",)
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    video: Video
    def __init__(self, video: _Optional[_Union[Video, _Mapping]] = ...) -> None: ...
