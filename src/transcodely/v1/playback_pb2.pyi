from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class PlaybackSigningKey(_message.Message):
    __slots__ = ("id", "object", "app_id", "name", "secret_hint", "status", "created_at", "expires_at", "last_rotated_at", "rotated_from")
    ID_FIELD_NUMBER: _ClassVar[int]
    OBJECT_FIELD_NUMBER: _ClassVar[int]
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    SECRET_HINT_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    LAST_ROTATED_AT_FIELD_NUMBER: _ClassVar[int]
    ROTATED_FROM_FIELD_NUMBER: _ClassVar[int]
    id: str
    object: str
    app_id: str
    name: str
    secret_hint: str
    status: str
    created_at: _timestamp_pb2.Timestamp
    expires_at: _timestamp_pb2.Timestamp
    last_rotated_at: _timestamp_pb2.Timestamp
    rotated_from: str
    def __init__(self, id: _Optional[str] = ..., object: _Optional[str] = ..., app_id: _Optional[str] = ..., name: _Optional[str] = ..., secret_hint: _Optional[str] = ..., status: _Optional[str] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., last_rotated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., rotated_from: _Optional[str] = ...) -> None: ...

class CreatePlaybackSigningKeyRequest(_message.Message):
    __slots__ = ("app_id", "name")
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    name: str
    def __init__(self, app_id: _Optional[str] = ..., name: _Optional[str] = ...) -> None: ...

class CreatePlaybackSigningKeyResponse(_message.Message):
    __slots__ = ("key", "secret")
    KEY_FIELD_NUMBER: _ClassVar[int]
    SECRET_FIELD_NUMBER: _ClassVar[int]
    key: PlaybackSigningKey
    secret: str
    def __init__(self, key: _Optional[_Union[PlaybackSigningKey, _Mapping]] = ..., secret: _Optional[str] = ...) -> None: ...

class ListPlaybackSigningKeysRequest(_message.Message):
    __slots__ = ("app_id",)
    APP_ID_FIELD_NUMBER: _ClassVar[int]
    app_id: str
    def __init__(self, app_id: _Optional[str] = ...) -> None: ...

class ListPlaybackSigningKeysResponse(_message.Message):
    __slots__ = ("keys",)
    KEYS_FIELD_NUMBER: _ClassVar[int]
    keys: _containers.RepeatedCompositeFieldContainer[PlaybackSigningKey]
    def __init__(self, keys: _Optional[_Iterable[_Union[PlaybackSigningKey, _Mapping]]] = ...) -> None: ...

class RotatePlaybackSigningKeyRequest(_message.Message):
    __slots__ = ("id", "expire_previous_in", "name")
    ID_FIELD_NUMBER: _ClassVar[int]
    EXPIRE_PREVIOUS_IN_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    expire_previous_in: int
    name: str
    def __init__(self, id: _Optional[str] = ..., expire_previous_in: _Optional[int] = ..., name: _Optional[str] = ...) -> None: ...

class RotatePlaybackSigningKeyResponse(_message.Message):
    __slots__ = ("key", "secret", "previous")
    KEY_FIELD_NUMBER: _ClassVar[int]
    SECRET_FIELD_NUMBER: _ClassVar[int]
    PREVIOUS_FIELD_NUMBER: _ClassVar[int]
    key: PlaybackSigningKey
    secret: str
    previous: PlaybackSigningKey
    def __init__(self, key: _Optional[_Union[PlaybackSigningKey, _Mapping]] = ..., secret: _Optional[str] = ..., previous: _Optional[_Union[PlaybackSigningKey, _Mapping]] = ...) -> None: ...

class DeletePlaybackSigningKeyRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class DeletePlaybackSigningKeyResponse(_message.Message):
    __slots__ = ("key",)
    KEY_FIELD_NUMBER: _ClassVar[int]
    key: PlaybackSigningKey
    def __init__(self, key: _Optional[_Union[PlaybackSigningKey, _Mapping]] = ...) -> None: ...

class CreatePlaybackTokenRequest(_message.Message):
    __slots__ = ("video_id", "viewer_id", "expires_in", "overlay_text", "max_resolution", "complete_at")
    VIDEO_ID_FIELD_NUMBER: _ClassVar[int]
    VIEWER_ID_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_IN_FIELD_NUMBER: _ClassVar[int]
    OVERLAY_TEXT_FIELD_NUMBER: _ClassVar[int]
    MAX_RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    COMPLETE_AT_FIELD_NUMBER: _ClassVar[int]
    video_id: str
    viewer_id: str
    expires_in: int
    overlay_text: str
    max_resolution: str
    complete_at: float
    def __init__(self, video_id: _Optional[str] = ..., viewer_id: _Optional[str] = ..., expires_in: _Optional[int] = ..., overlay_text: _Optional[str] = ..., max_resolution: _Optional[str] = ..., complete_at: _Optional[float] = ...) -> None: ...

class CreatePlaybackTokenResponse(_message.Message):
    __slots__ = ("token", "expires_at", "player_url")
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    PLAYER_URL_FIELD_NUMBER: _ClassVar[int]
    token: str
    expires_at: _timestamp_pb2.Timestamp
    player_url: str
    def __init__(self, token: _Optional[str] = ..., expires_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., player_url: _Optional[str] = ...) -> None: ...
