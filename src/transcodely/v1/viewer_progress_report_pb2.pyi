from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ProgressExportStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PROGRESS_EXPORT_STATUS_UNSPECIFIED: _ClassVar[ProgressExportStatus]
    PROGRESS_EXPORT_STATUS_PENDING: _ClassVar[ProgressExportStatus]
    PROGRESS_EXPORT_STATUS_READY: _ClassVar[ProgressExportStatus]
    PROGRESS_EXPORT_STATUS_FAILED: _ClassVar[ProgressExportStatus]
    PROGRESS_EXPORT_STATUS_EXPIRED: _ClassVar[ProgressExportStatus]
PROGRESS_EXPORT_STATUS_UNSPECIFIED: ProgressExportStatus
PROGRESS_EXPORT_STATUS_PENDING: ProgressExportStatus
PROGRESS_EXPORT_STATUS_READY: ProgressExportStatus
PROGRESS_EXPORT_STATUS_FAILED: ProgressExportStatus
PROGRESS_EXPORT_STATUS_EXPIRED: ProgressExportStatus

class SummarizeViewerProgressRequest(_message.Message):
    __slots__ = ("tag", "video_ids", "app_id")
    TAG_FIELD_NUMBER: _ClassVar[int]
    VIDEO_IDS_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    tag: str
    video_ids: _containers.RepeatedScalarFieldContainer[str]
    app_id: str
    def __init__(self, tag: _Optional[str] = ..., video_ids: _Optional[_Iterable[str]] = ..., app_id: _Optional[str] = ...) -> None: ...

class SummarizeViewerProgressResponse(_message.Message):
    __slots__ = ("summary",)
    SUMMARY_FIELD_NUMBER: _ClassVar[int]
    summary: ViewerProgressSummary
    def __init__(self, summary: _Optional[_Union[ViewerProgressSummary, _Mapping]] = ...) -> None: ...

class ViewerProgressSummary(_message.Message):
    __slots__ = ("object", "video_count", "viewer_count", "videos", "viewers_completed_all")
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    VIDEO_COUNT_FIELD_NUMBER: _ClassVar[int]
    VIEWER_COUNT_FIELD_NUMBER: _ClassVar[int]
    VIDEOS_FIELD_NUMBER: _ClassVar[int]
    VIEWERS_COMPLETED_ALL_FIELD_NUMBER: _ClassVar[int]
    object: str
    video_count: int
    viewer_count: int
    videos: _containers.RepeatedCompositeFieldContainer[VideoProgressSummary]
    viewers_completed_all: int
    def __init__(self, object: _Optional[str] = ..., video_count: _Optional[int] = ..., viewer_count: _Optional[int] = ..., videos: _Optional[_Iterable[_Union[VideoProgressSummary, _Mapping]]] = ..., viewers_completed_all: _Optional[int] = ...) -> None: ...

class VideoProgressSummary(_message.Message):
    __slots__ = ("video_id", "title", "viewers", "completed", "average_percent_played")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    VIEWERS_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_PERCENT_PLAYED_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    title: str
    viewers: int
    completed: int
    average_percent_played: float
    def __init__(self, video_id: _Optional[str] = ..., title: _Optional[str] = ..., viewers: _Optional[int] = ..., completed: _Optional[int] = ..., average_percent_played: _Optional[float] = ...) -> None: ...

class ProgressExport(_message.Message):
    __slots__ = ("id", "object", "app_id", "status", "video_id", "tag", "updated_after", "row_count", "download_url", "download_url_expires_at", "expires_at", "failure_code", "failure_message", "created_at", "completed_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TAG_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    ROW_COUNT_FIELD_NUMBER: _ClassVar[int]
    DOWNLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    DOWNLOAD_URL_EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_CODE_FIELD_NUMBER: _ClassVar[int]
    FAILURE_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    object: str
    app_id: str
    status: ProgressExportStatus
    video_id: str
    tag: str
    updated_after: _timestamp_pb2.Timestamp
    row_count: int
    download_url: str
    download_url_expires_at: _timestamp_pb2.Timestamp
    expires_at: _timestamp_pb2.Timestamp
    failure_code: str
    failure_message: str
    created_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., object: _Optional[str] = ..., app_id: _Optional[str] = ..., status: _Optional[_Union[ProgressExportStatus, str]] = ..., video_id: _Optional[str] = ..., tag: _Optional[str] = ..., updated_after: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., row_count: _Optional[int] = ..., download_url: _Optional[str] = ..., download_url_expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., failure_code: _Optional[str] = ..., failure_message: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CreateProgressExportRequest(_message.Message):
    __slots__ = ("video_id", "tag", "updated_after", "app_id")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TAG_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    tag: str
    updated_after: _timestamp_pb2.Timestamp
    app_id: str
    def __init__(self, video_id: _Optional[str] = ..., tag: _Optional[str] = ..., updated_after: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., app_id: _Optional[str] = ...) -> None: ...

class CreateProgressExportResponse(_message.Message):
    __slots__ = ("export",)
    EXPORT_FIELD_NUMBER: _ClassVar[int]
    export: ProgressExport
    def __init__(self, export: _Optional[_Union[ProgressExport, _Mapping]] = ...) -> None: ...

class GetProgressExportRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class GetProgressExportResponse(_message.Message):
    __slots__ = ("export",)
    EXPORT_FIELD_NUMBER: _ClassVar[int]
    export: ProgressExport
    def __init__(self, export: _Optional[_Union[ProgressExport, _Mapping]] = ...) -> None: ...
