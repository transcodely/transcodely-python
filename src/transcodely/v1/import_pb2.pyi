from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from transcodely.v1 import common_pb2 as _common_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ImportStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_STATUS_UNSPECIFIED: _ClassVar[ImportStatus]
    IMPORT_STATUS_DRAFT: _ClassVar[ImportStatus]
    IMPORT_STATUS_RUNNING: _ClassVar[ImportStatus]
    IMPORT_STATUS_PAUSED: _ClassVar[ImportStatus]
    IMPORT_STATUS_COMPLETED: _ClassVar[ImportStatus]
    IMPORT_STATUS_CANCELED: _ClassVar[ImportStatus]

class ImportPauseReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_PAUSE_REASON_UNSPECIFIED: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_SPEND_CAP_REACHED: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_SPEND_LIMIT_REACHED: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_BILLING: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_HOSTING_UNAVAILABLE: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_MANUAL: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_SOURCE_CREDENTIALS_INVALID: _ClassVar[ImportPauseReason]
    IMPORT_PAUSE_REASON_SOURCE_CREDENTIALS_EXPIRED: _ClassVar[ImportPauseReason]

class ImportItemStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_ITEM_STATUS_UNSPECIFIED: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_PENDING: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_RUNNING: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_SUCCEEDED: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_FAILED: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_SKIPPED: _ClassVar[ImportItemStatus]
    IMPORT_ITEM_STATUS_CANCELED: _ClassVar[ImportItemStatus]

class ImportSourceType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_SOURCE_TYPE_UNSPECIFIED: _ClassVar[ImportSourceType]
    IMPORT_SOURCE_TYPE_URLS: _ClassVar[ImportSourceType]
    IMPORT_SOURCE_TYPE_VIMEO: _ClassVar[ImportSourceType]

class ImportSourceSkipReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_SOURCE_SKIP_REASON_UNSPECIFIED: _ClassVar[ImportSourceSkipReason]
    IMPORT_SOURCE_SKIP_REASON_NO_DOWNLOAD_ACCESS: _ClassVar[ImportSourceSkipReason]
    IMPORT_SOURCE_SKIP_REASON_NOT_OWNER: _ClassVar[ImportSourceSkipReason]
    IMPORT_SOURCE_SKIP_REASON_SOURCE_UNAVAILABLE: _ClassVar[ImportSourceSkipReason]

class ImportMappingFormat(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    IMPORT_MAPPING_FORMAT_UNSPECIFIED: _ClassVar[ImportMappingFormat]
    IMPORT_MAPPING_FORMAT_CSV: _ClassVar[ImportMappingFormat]
    IMPORT_MAPPING_FORMAT_JSON: _ClassVar[ImportMappingFormat]
IMPORT_STATUS_UNSPECIFIED: ImportStatus
IMPORT_STATUS_DRAFT: ImportStatus
IMPORT_STATUS_RUNNING: ImportStatus
IMPORT_STATUS_PAUSED: ImportStatus
IMPORT_STATUS_COMPLETED: ImportStatus
IMPORT_STATUS_CANCELED: ImportStatus
IMPORT_PAUSE_REASON_UNSPECIFIED: ImportPauseReason
IMPORT_PAUSE_REASON_SPEND_CAP_REACHED: ImportPauseReason
IMPORT_PAUSE_REASON_SPEND_LIMIT_REACHED: ImportPauseReason
IMPORT_PAUSE_REASON_BILLING: ImportPauseReason
IMPORT_PAUSE_REASON_HOSTING_UNAVAILABLE: ImportPauseReason
IMPORT_PAUSE_REASON_MANUAL: ImportPauseReason
IMPORT_PAUSE_REASON_SOURCE_CREDENTIALS_INVALID: ImportPauseReason
IMPORT_PAUSE_REASON_SOURCE_CREDENTIALS_EXPIRED: ImportPauseReason
IMPORT_ITEM_STATUS_UNSPECIFIED: ImportItemStatus
IMPORT_ITEM_STATUS_PENDING: ImportItemStatus
IMPORT_ITEM_STATUS_RUNNING: ImportItemStatus
IMPORT_ITEM_STATUS_SUCCEEDED: ImportItemStatus
IMPORT_ITEM_STATUS_FAILED: ImportItemStatus
IMPORT_ITEM_STATUS_SKIPPED: ImportItemStatus
IMPORT_ITEM_STATUS_CANCELED: ImportItemStatus
IMPORT_SOURCE_TYPE_UNSPECIFIED: ImportSourceType
IMPORT_SOURCE_TYPE_URLS: ImportSourceType
IMPORT_SOURCE_TYPE_VIMEO: ImportSourceType
IMPORT_SOURCE_SKIP_REASON_UNSPECIFIED: ImportSourceSkipReason
IMPORT_SOURCE_SKIP_REASON_NO_DOWNLOAD_ACCESS: ImportSourceSkipReason
IMPORT_SOURCE_SKIP_REASON_NOT_OWNER: ImportSourceSkipReason
IMPORT_SOURCE_SKIP_REASON_SOURCE_UNAVAILABLE: ImportSourceSkipReason
IMPORT_MAPPING_FORMAT_UNSPECIFIED: ImportMappingFormat
IMPORT_MAPPING_FORMAT_CSV: ImportMappingFormat
IMPORT_MAPPING_FORMAT_JSON: ImportMappingFormat

class ImportSource(_message.Message):
    __slots__ = ("type", "vimeo")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    VIMEO_FIELD_NUMBER: _ClassVar[int]
    type: ImportSourceType
    vimeo: VimeoImportSource
    def __init__(self, type: _Optional[_Union[ImportSourceType, str]] = ..., vimeo: _Optional[_Union[VimeoImportSource, _Mapping]] = ...) -> None: ...

class VimeoImportSource(_message.Message):
    __slots__ = ("access_token", "folder_ids", "include_text_tracks", "visibility_mapping", "access_token_set", "account_name")
    class VisibilityMappingEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ACCESS_TOKEN_FIELD_NUMBER: _ClassVar[int]
    FOLDER_IDS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEXT_TRACKS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_MAPPING_FIELD_NUMBER: _ClassVar[int]
    ACCESS_TOKEN_SET_FIELD_NUMBER: _ClassVar[int]
    ACCOUNT_NAME_FIELD_NUMBER: _ClassVar[int]
    access_token: str
    folder_ids: _containers.RepeatedScalarFieldContainer[str]
    include_text_tracks: bool
    visibility_mapping: _containers.ScalarMap[str, str]
    access_token_set: bool
    account_name: str
    def __init__(self, access_token: _Optional[str] = ..., folder_ids: _Optional[_Iterable[str]] = ..., include_text_tracks: bool = ..., visibility_mapping: _Optional[_Mapping[str, str]] = ..., access_token_set: bool = ..., account_name: _Optional[str] = ...) -> None: ...

class ImportDefaults(_message.Message):
    __slots__ = ("visibility", "preset", "auto_captions", "auto_translations", "tags")
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    PRESET_FIELD_NUMBER: _ClassVar[int]
    AUTO_CAPTIONS_FIELD_NUMBER: _ClassVar[int]
    AUTO_TRANSLATIONS_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    visibility: str
    preset: str
    auto_captions: bool
    auto_translations: _containers.RepeatedScalarFieldContainer[str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, visibility: _Optional[str] = ..., preset: _Optional[str] = ..., auto_captions: bool = ..., auto_translations: _Optional[_Iterable[str]] = ..., tags: _Optional[_Iterable[str]] = ...) -> None: ...

class ImportTextTrackInput(_message.Message):
    __slots__ = ("url", "language", "kind")
    URL_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    url: str
    language: str
    kind: str
    def __init__(self, url: _Optional[str] = ..., language: _Optional[str] = ..., kind: _Optional[str] = ...) -> None: ...

class ImportItemInput(_message.Message):
    __slots__ = ("url", "external_id", "title", "description", "tags", "duration_seconds", "visibility", "text_tracks")
    URL_FIELD_NUMBER: _ClassVar[int]
    EXTERNAL_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACKS_FIELD_NUMBER: _ClassVar[int]
    url: str
    external_id: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    duration_seconds: float
    visibility: str
    text_tracks: _containers.RepeatedCompositeFieldContainer[ImportTextTrackInput]
    def __init__(self, url: _Optional[str] = ..., external_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., duration_seconds: _Optional[float] = ..., visibility: _Optional[str] = ..., text_tracks: _Optional[_Iterable[_Union[ImportTextTrackInput, _Mapping]]] = ...) -> None: ...

class ImportQuote(_message.Message):
    __slots__ = ("item_count", "known_duration_seconds", "unknown_duration_items", "estimated_encode_eur", "estimated_storage_eur_per_month", "currency", "free_encode_seconds_applied")
    ITEM_COUNT_FIELD_NUMBER: _ClassVar[int]
    KNOWN_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    UNKNOWN_DURATION_ITEMS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_ENCODE_EUR_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_STORAGE_EUR_PER_MONTH_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    FREE_ENCODE_SECONDS_APPLIED_FIELD_NUMBER: _ClassVar[int]
    item_count: int
    known_duration_seconds: float
    unknown_duration_items: int
    estimated_encode_eur: float
    estimated_storage_eur_per_month: float
    currency: str
    free_encode_seconds_applied: float
    def __init__(self, item_count: _Optional[int] = ..., known_duration_seconds: _Optional[float] = ..., unknown_duration_items: _Optional[int] = ..., estimated_encode_eur: _Optional[float] = ..., estimated_storage_eur_per_month: _Optional[float] = ..., currency: _Optional[str] = ..., free_encode_seconds_applied: _Optional[float] = ...) -> None: ...

class ImportCounts(_message.Message):
    __slots__ = ("pending", "running", "succeeded", "failed", "skipped", "canceled")
    PENDING_FIELD_NUMBER: _ClassVar[int]
    RUNNING_FIELD_NUMBER: _ClassVar[int]
    SUCCEEDED_FIELD_NUMBER: _ClassVar[int]
    FAILED_FIELD_NUMBER: _ClassVar[int]
    SKIPPED_FIELD_NUMBER: _ClassVar[int]
    CANCELED_FIELD_NUMBER: _ClassVar[int]
    pending: int
    running: int
    succeeded: int
    failed: int
    skipped: int
    canceled: int
    def __init__(self, pending: _Optional[int] = ..., running: _Optional[int] = ..., succeeded: _Optional[int] = ..., failed: _Optional[int] = ..., skipped: _Optional[int] = ..., canceled: _Optional[int] = ...) -> None: ...

class Import(_message.Message):
    __slots__ = ("id", "app_id", "status", "pause_reason", "source", "defaults", "max_spend_eur", "spent_eur", "reserved_eur", "quote", "counts", "created_at", "updated_at", "started_at", "completed_at", "canceled_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PAUSE_REASON_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    DEFAULTS_FIELD_NUMBER: _ClassVar[int]
    MAX_SPEND_EUR_FIELD_NUMBER: _ClassVar[int]
    SPENT_EUR_FIELD_NUMBER: _ClassVar[int]
    RESERVED_EUR_FIELD_NUMBER: _ClassVar[int]
    QUOTE_FIELD_NUMBER: _ClassVar[int]
    COUNTS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    CANCELED_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    status: ImportStatus
    pause_reason: ImportPauseReason
    source: ImportSource
    defaults: ImportDefaults
    max_spend_eur: float
    spent_eur: float
    reserved_eur: float
    quote: ImportQuote
    counts: ImportCounts
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    canceled_at: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., status: _Optional[_Union[ImportStatus, str]] = ..., pause_reason: _Optional[_Union[ImportPauseReason, str]] = ..., source: _Optional[_Union[ImportSource, _Mapping]] = ..., defaults: _Optional[_Union[ImportDefaults, _Mapping]] = ..., max_spend_eur: _Optional[float] = ..., spent_eur: _Optional[float] = ..., reserved_eur: _Optional[float] = ..., quote: _Optional[_Union[ImportQuote, _Mapping]] = ..., counts: _Optional[_Union[ImportCounts, _Mapping]] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., started_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., canceled_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ImportItemError(_message.Message):
    __slots__ = ("code", "message")
    CODE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    code: str
    message: str
    def __init__(self, code: _Optional[str] = ..., message: _Optional[str] = ...) -> None: ...

class ImportItemWarning(_message.Message):
    __slots__ = ("code", "message")
    CODE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    code: str
    message: str
    def __init__(self, code: _Optional[str] = ..., message: _Optional[str] = ...) -> None: ...

class ImportItem(_message.Message):
    __slots__ = ("id", "import_id", "app_id", "status", "url", "external_id", "title", "description", "tags", "duration_seconds", "text_tracks", "video_id", "error", "duplicate_of_item_id", "warnings", "estimated_cost_eur", "cost_eur", "visibility", "created_at", "updated_at", "source_id", "source_file", "text_tracks_attached")
    ID_FIELD_NUMBER: _ClassVar[int]
    IMPORT_ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    URL_FIELD_NUMBER: _ClassVar[int]
    EXTERNAL_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACKS_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    ERROR_FIELD_NUMBER: _ClassVar[int]
    DUPLICATE_OF_ITEM_ID_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_EUR_FIELD_NUMBER: _ClassVar[int]
    COST_EUR_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    SOURCE_ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FILE_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACKS_ATTACHED_FIELD_NUMBER: _ClassVar[int]
    id: str
    import_id: str
    app_id: str
    status: ImportItemStatus
    url: str
    external_id: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    duration_seconds: float
    text_tracks: _containers.RepeatedCompositeFieldContainer[ImportTextTrackInput]
    video_id: str
    error: ImportItemError
    duplicate_of_item_id: str
    warnings: _containers.RepeatedCompositeFieldContainer[ImportItemWarning]
    estimated_cost_eur: float
    cost_eur: float
    visibility: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    source_id: str
    source_file: ImportSourceFile
    text_tracks_attached: int
    def __init__(self, id: _Optional[str] = ..., import_id: _Optional[str] = ..., app_id: _Optional[str] = ..., status: _Optional[_Union[ImportItemStatus, str]] = ..., url: _Optional[str] = ..., external_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., duration_seconds: _Optional[float] = ..., text_tracks: _Optional[_Iterable[_Union[ImportTextTrackInput, _Mapping]]] = ..., video_id: _Optional[str] = ..., error: _Optional[_Union[ImportItemError, _Mapping]] = ..., duplicate_of_item_id: _Optional[str] = ..., warnings: _Optional[_Iterable[_Union[ImportItemWarning, _Mapping]]] = ..., estimated_cost_eur: _Optional[float] = ..., cost_eur: _Optional[float] = ..., visibility: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., source_id: _Optional[str] = ..., source_file: _Optional[_Union[ImportSourceFile, _Mapping]] = ..., text_tracks_attached: _Optional[int] = ...) -> None: ...

class ImportSourceFile(_message.Message):
    __slots__ = ("quality", "is_original", "width", "height", "size_bytes")
    QUALITY_FIELD_NUMBER: _ClassVar[int]
    IS_ORIGINAL_FIELD_NUMBER: _ClassVar[int]
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    HEIGHT_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    quality: str
    is_original: bool
    width: int
    height: int
    size_bytes: int
    def __init__(self, quality: _Optional[str] = ..., is_original: bool = ..., width: _Optional[int] = ..., height: _Optional[int] = ..., size_bytes: _Optional[int] = ...) -> None: ...

class CreateImportRequest(_message.Message):
    __slots__ = ("app_id", "source", "defaults", "items", "max_spend_eur")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    DEFAULTS_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    MAX_SPEND_EUR_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    source: ImportSource
    defaults: ImportDefaults
    items: _containers.RepeatedCompositeFieldContainer[ImportItemInput]
    max_spend_eur: float
    def __init__(self, app_id: _Optional[str] = ..., source: _Optional[_Union[ImportSource, _Mapping]] = ..., defaults: _Optional[_Union[ImportDefaults, _Mapping]] = ..., items: _Optional[_Iterable[_Union[ImportItemInput, _Mapping]]] = ..., max_spend_eur: _Optional[float] = ...) -> None: ...

class CreateImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class AddImportItemsRequest(_message.Message):
    __slots__ = ("id", "app_id", "items")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    items: _containers.RepeatedCompositeFieldContainer[ImportItemInput]
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., items: _Optional[_Iterable[_Union[ImportItemInput, _Mapping]]] = ...) -> None: ...

class AddImportItemsResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class GetImportRequest(_message.Message):
    __slots__ = ("id", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class GetImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class ListImportsRequest(_message.Message):
    __slots__ = ("app_id", "status", "pagination")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    status: ImportStatus
    pagination: _common_pb2.PaginationRequest
    def __init__(self, app_id: _Optional[str] = ..., status: _Optional[_Union[ImportStatus, str]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationRequest, _Mapping]] = ...) -> None: ...

class ListImportsResponse(_message.Message):
    __slots__ = ("imports", "pagination")
    IMPORTS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    imports: _containers.RepeatedCompositeFieldContainer[Import]
    pagination: _common_pb2.PaginationResponse
    def __init__(self, imports: _Optional[_Iterable[_Union[Import, _Mapping]]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationResponse, _Mapping]] = ...) -> None: ...

class StartImportRequest(_message.Message):
    __slots__ = ("id", "app_id", "max_spend_eur")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    MAX_SPEND_EUR_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    max_spend_eur: float
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., max_spend_eur: _Optional[float] = ...) -> None: ...

class StartImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class UpdateImportRequest(_message.Message):
    __slots__ = ("id", "app_id", "max_spend_eur")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    MAX_SPEND_EUR_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    max_spend_eur: float
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., max_spend_eur: _Optional[float] = ...) -> None: ...

class UpdateImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class PauseImportRequest(_message.Message):
    __slots__ = ("id", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class PauseImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class ResumeImportRequest(_message.Message):
    __slots__ = ("id", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class ResumeImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class CancelImportRequest(_message.Message):
    __slots__ = ("id", "app_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class CancelImportResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class ListImportItemsRequest(_message.Message):
    __slots__ = ("id", "app_id", "status", "pagination")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    status: ImportItemStatus
    pagination: _common_pb2.PaginationRequest
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., status: _Optional[_Union[ImportItemStatus, str]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationRequest, _Mapping]] = ...) -> None: ...

class ListImportItemsResponse(_message.Message):
    __slots__ = ("items", "pagination")
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[ImportItem]
    pagination: _common_pb2.PaginationResponse
    def __init__(self, items: _Optional[_Iterable[_Union[ImportItem, _Mapping]]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationResponse, _Mapping]] = ...) -> None: ...

class PreviewImportRequest(_message.Message):
    __slots__ = ("app_id", "source", "defaults")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    DEFAULTS_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    source: ImportSource
    defaults: ImportDefaults
    def __init__(self, app_id: _Optional[str] = ..., source: _Optional[_Union[ImportSource, _Mapping]] = ..., defaults: _Optional[_Union[ImportDefaults, _Mapping]] = ...) -> None: ...

class PreviewImportResponse(_message.Message):
    __slots__ = ("preview",)
    PREVIEW_FIELD_NUMBER: _ClassVar[int]
    preview: ImportPreview
    def __init__(self, preview: _Optional[_Union[ImportPreview, _Mapping]] = ...) -> None: ...

class ImportPreview(_message.Message):
    __slots__ = ("account", "missing_scopes", "warnings", "folders", "videos", "counts", "quote")
    ACCOUNT_FIELD_NUMBER: _ClassVar[int]
    MISSING_SCOPES_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    FOLDERS_FIELD_NUMBER: _ClassVar[int]
    VIDEOS_FIELD_NUMBER: _ClassVar[int]
    COUNTS_FIELD_NUMBER: _ClassVar[int]
    QUOTE_FIELD_NUMBER: _ClassVar[int]
    account: ImportSourceAccount
    missing_scopes: _containers.RepeatedScalarFieldContainer[str]
    warnings: _containers.RepeatedScalarFieldContainer[str]
    folders: _containers.RepeatedCompositeFieldContainer[ImportPreviewFolder]
    videos: _containers.RepeatedCompositeFieldContainer[ImportPreviewVideo]
    counts: ImportPreviewCounts
    quote: ImportQuote
    def __init__(self, account: _Optional[_Union[ImportSourceAccount, _Mapping]] = ..., missing_scopes: _Optional[_Iterable[str]] = ..., warnings: _Optional[_Iterable[str]] = ..., folders: _Optional[_Iterable[_Union[ImportPreviewFolder, _Mapping]]] = ..., videos: _Optional[_Iterable[_Union[ImportPreviewVideo, _Mapping]]] = ..., counts: _Optional[_Union[ImportPreviewCounts, _Mapping]] = ..., quote: _Optional[_Union[ImportQuote, _Mapping]] = ...) -> None: ...

class ImportSourceAccount(_message.Message):
    __slots__ = ("id", "name", "plan")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    PLAN_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    plan: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., plan: _Optional[str] = ...) -> None: ...

class ImportPreviewFolder(_message.Message):
    __slots__ = ("id", "name", "parent_id", "video_count")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    PARENT_ID_FIELD_NUMBER: _ClassVar[int]
    VIDEO_COUNT_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    parent_id: str
    video_count: int
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., parent_id: _Optional[str] = ..., video_count: _Optional[int] = ...) -> None: ...

class ImportPreviewVideo(_message.Message):
    __slots__ = ("source_id", "link", "title", "duration_seconds", "folder_id", "view_privacy", "embed_privacy", "visibility", "importable", "reason", "reason_message", "source_file", "thumbnail_url")
    SOURCE_ID_FIELD_NUMBER: _ClassVar[int]
    LINK_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    FOLDER_ID_FIELD_NUMBER: _ClassVar[int]
    VIEW_PRIVACY_FIELD_NUMBER: _ClassVar[int]
    EMBED_PRIVACY_FIELD_NUMBER: _ClassVar[int]
    VISIBILITY_FIELD_NUMBER: _ClassVar[int]
    IMPORTABLE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    REASON_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FILE_FIELD_NUMBER: _ClassVar[int]
    THUMBNAIL_URL_FIELD_NUMBER: _ClassVar[int]
    source_id: str
    link: str
    title: str
    duration_seconds: int
    folder_id: str
    view_privacy: str
    embed_privacy: str
    visibility: str
    importable: bool
    reason: ImportSourceSkipReason
    reason_message: str
    source_file: ImportSourceFile
    thumbnail_url: str
    def __init__(self, source_id: _Optional[str] = ..., link: _Optional[str] = ..., title: _Optional[str] = ..., duration_seconds: _Optional[int] = ..., folder_id: _Optional[str] = ..., view_privacy: _Optional[str] = ..., embed_privacy: _Optional[str] = ..., visibility: _Optional[str] = ..., importable: bool = ..., reason: _Optional[_Union[ImportSourceSkipReason, str]] = ..., reason_message: _Optional[str] = ..., source_file: _Optional[_Union[ImportSourceFile, _Mapping]] = ..., thumbnail_url: _Optional[str] = ...) -> None: ...

class ImportPreviewCounts(_message.Message):
    __slots__ = ("videos", "importable", "total_duration_seconds", "importable_duration_seconds", "not_importable")
    class NotImportableEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    VIDEOS_FIELD_NUMBER: _ClassVar[int]
    IMPORTABLE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    IMPORTABLE_DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    NOT_IMPORTABLE_FIELD_NUMBER: _ClassVar[int]
    videos: int
    importable: int
    total_duration_seconds: int
    importable_duration_seconds: int
    not_importable: _containers.ScalarMap[str, int]
    def __init__(self, videos: _Optional[int] = ..., importable: _Optional[int] = ..., total_duration_seconds: _Optional[int] = ..., importable_duration_seconds: _Optional[int] = ..., not_importable: _Optional[_Mapping[str, int]] = ...) -> None: ...

class UpdateImportSourceCredentialsRequest(_message.Message):
    __slots__ = ("id", "app_id", "vimeo")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    VIMEO_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    vimeo: VimeoImportSource
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., vimeo: _Optional[_Union[VimeoImportSource, _Mapping]] = ...) -> None: ...

class UpdateImportSourceCredentialsResponse(_message.Message):
    __slots__ = ()
    IMPORT_FIELD_NUMBER: _ClassVar[int]
    def __init__(self, **kwargs) -> None: ...

class ExportImportMappingRequest(_message.Message):
    __slots__ = ("id", "app_id", "format")
    ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    id: str
    app_id: str
    format: ImportMappingFormat
    def __init__(self, id: _Optional[str] = ..., app_id: _Optional[str] = ..., format: _Optional[_Union[ImportMappingFormat, str]] = ...) -> None: ...

class ExportImportMappingResponse(_message.Message):
    __slots__ = ("content_type", "filename", "content")
    CONTENT_TYPE_FIELD_NUMBER: _ClassVar[int]
    FILENAME_FIELD_NUMBER: _ClassVar[int]
    CONTENT_FIELD_NUMBER: _ClassVar[int]
    content_type: str
    filename: str
    content: bytes
    def __init__(self, content_type: _Optional[str] = ..., filename: _Optional[str] = ..., content: _Optional[bytes] = ...) -> None: ...
