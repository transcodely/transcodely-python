from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ViewerProgress(_message.Message):
    __slots__ = ("id", "object", "app_id", "video_id", "viewer_id", "position_seconds", "played_seconds", "duration_seconds", "percent_played", "completed", "completed_at", "created_at", "updated_at", "complete_threshold")
    ID_FIELD_NUMBER: _ClassVar[int]
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    VIEWER_ID_FIELD_NUMBER: _ClassVar[int]
    POSITION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    PLAYED_SECONDS_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    PERCENT_PLAYED_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETE_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    id: str
    object: str
    app_id: str
    video_id: str
    viewer_id: str
    position_seconds: float
    played_seconds: float
    duration_seconds: float
    percent_played: float
    completed: bool
    completed_at: _timestamp_pb2.Timestamp
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    complete_threshold: float
    def __init__(self, id: _Optional[str] = ..., object: _Optional[str] = ..., app_id: _Optional[str] = ..., video_id: _Optional[str] = ..., viewer_id: _Optional[str] = ..., position_seconds: _Optional[float] = ..., played_seconds: _Optional[float] = ..., duration_seconds: _Optional[float] = ..., percent_played: _Optional[float] = ..., completed: bool = ..., completed_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., complete_threshold: _Optional[float] = ...) -> None: ...

class GetViewerProgressRequest(_message.Message):
    __slots__ = ("video_id", "viewer_id")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    VIEWER_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    viewer_id: str
    def __init__(self, video_id: _Optional[str] = ..., viewer_id: _Optional[str] = ...) -> None: ...

class GetViewerProgressResponse(_message.Message):
    __slots__ = ("progress",)
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    progress: ViewerProgress
    def __init__(self, progress: _Optional[_Union[ViewerProgress, _Mapping]] = ...) -> None: ...

class ListViewerProgressRequest(_message.Message):
    __slots__ = ("viewer_id", "page_size", "page_token", "app_id", "video_id", "tag", "completed", "updated_after")
    VIEWER_ID_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TAG_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    viewer_id: str
    page_size: int
    page_token: str
    app_id: str
    video_id: str
    tag: str
    completed: bool
    updated_after: _timestamp_pb2.Timestamp
    def __init__(self, viewer_id: _Optional[str] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., app_id: _Optional[str] = ..., video_id: _Optional[str] = ..., tag: _Optional[str] = ..., completed: bool = ..., updated_after: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ListViewerProgressResponse(_message.Message):
    __slots__ = ("progress", "next_page_token")
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    progress: _containers.RepeatedCompositeFieldContainer[ViewerProgress]
    next_page_token: str
    def __init__(self, progress: _Optional[_Iterable[_Union[ViewerProgress, _Mapping]]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class DeleteViewerDataRequest(_message.Message):
    __slots__ = ("viewer_id", "app_id")
    VIEWER_ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    viewer_id: str
    app_id: str
    def __init__(self, viewer_id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class DeleteViewerDataResponse(_message.Message):
    __slots__ = ("deleted_count",)
    DELETED_COUNT_FIELD_NUMBER: _ClassVar[int]
    deleted_count: int
    def __init__(self, deleted_count: _Optional[int] = ...) -> None: ...
