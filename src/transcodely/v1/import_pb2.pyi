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
IMPORT_ITEM_STATUS_UNSPECIFIED: ImportItemStatus
IMPORT_ITEM_STATUS_PENDING: ImportItemStatus
IMPORT_ITEM_STATUS_RUNNING: ImportItemStatus
IMPORT_ITEM_STATUS_SUCCEEDED: ImportItemStatus
IMPORT_ITEM_STATUS_FAILED: ImportItemStatus
IMPORT_ITEM_STATUS_SKIPPED: ImportItemStatus
IMPORT_ITEM_STATUS_CANCELED: ImportItemStatus
IMPORT_SOURCE_TYPE_UNSPECIFIED: ImportSourceType
IMPORT_SOURCE_TYPE_URLS: ImportSourceType

class ImportSource(_message.Message):
    __slots__ = ("type",)
    TYPE_FIELD_NUMBER: _ClassVar[int]
    type: ImportSourceType
    def __init__(self, type: _Optional[_Union[ImportSourceType, str]] = ...) -> None: ...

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
    __slots__ = ("id", "import_id", "app_id", "status", "url", "external_id", "title", "description", "tags", "duration_seconds", "text_tracks", "video_id", "error", "duplicate_of_item_id", "warnings", "estimated_cost_eur", "cost_eur", "visibility", "created_at", "updated_at")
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
    def __init__(self, id: _Optional[str] = ..., import_id: _Optional[str] = ..., app_id: _Optional[str] = ..., status: _Optional[_Union[ImportItemStatus, str]] = ..., url: _Optional[str] = ..., external_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., duration_seconds: _Optional[float] = ..., text_tracks: _Optional[_Iterable[_Union[ImportTextTrackInput, _Mapping]]] = ..., video_id: _Optional[str] = ..., error: _Optional[_Union[ImportItemError, _Mapping]] = ..., duplicate_of_item_id: _Optional[str] = ..., warnings: _Optional[_Iterable[_Union[ImportItemWarning, _Mapping]]] = ..., estimated_cost_eur: _Optional[float] = ..., cost_eur: _Optional[float] = ..., visibility: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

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
