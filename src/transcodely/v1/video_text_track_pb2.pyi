from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class VideoTextTrackStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_TEXT_TRACK_STATUS_UNSPECIFIED: _ClassVar[VideoTextTrackStatus]
    VIDEO_TEXT_TRACK_STATUS_PROCESSING: _ClassVar[VideoTextTrackStatus]
    VIDEO_TEXT_TRACK_STATUS_READY: _ClassVar[VideoTextTrackStatus]
    VIDEO_TEXT_TRACK_STATUS_FAILED: _ClassVar[VideoTextTrackStatus]
VIDEO_TEXT_TRACK_STATUS_UNSPECIFIED: VideoTextTrackStatus
VIDEO_TEXT_TRACK_STATUS_PROCESSING: VideoTextTrackStatus
VIDEO_TEXT_TRACK_STATUS_READY: VideoTextTrackStatus
VIDEO_TEXT_TRACK_STATUS_FAILED: VideoTextTrackStatus

class TextTrackSource(_message.Message):
    __slots__ = ("url", "upload")
    URL_FIELD_NUMBER: _ClassVar[int]
    UPLOAD_FIELD_NUMBER: _ClassVar[int]
    url: str
    upload: TextTrackUploadSource
    def __init__(self, url: _Optional[str] = ..., upload: _Optional[_Union[TextTrackUploadSource, _Mapping]] = ...) -> None: ...

class TextTrackUploadSource(_message.Message):
    __slots__ = ("size_bytes",)
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    size_bytes: int
    def __init__(self, size_bytes: _Optional[int] = ...) -> None: ...

class CreateTextTrackRequest(_message.Message):
    __slots__ = ("video_id", "language", "kind", "label", "replace", "source", "app_id")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    REPLACE_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    language: str
    kind: str
    label: str
    replace: bool
    source: TextTrackSource
    app_id: str
    def __init__(self, video_id: _Optional[str] = ..., language: _Optional[str] = ..., kind: _Optional[str] = ..., label: _Optional[str] = ..., replace: bool = ..., source: _Optional[_Union[TextTrackSource, _Mapping]] = ..., app_id: _Optional[str] = ...) -> None: ...

class CompleteTextTrackUploadRequest(_message.Message):
    __slots__ = ("video_id", "text_track_id", "app_id")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACK_ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    text_track_id: str
    app_id: str
    def __init__(self, video_id: _Optional[str] = ..., text_track_id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...

class DeleteTextTrackRequest(_message.Message):
    __slots__ = ("video_id", "text_track_id", "app_id")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    TEXT_TRACK_ID_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    text_track_id: str
    app_id: str
    def __init__(self, video_id: _Optional[str] = ..., text_track_id: _Optional[str] = ..., app_id: _Optional[str] = ...) -> None: ...
