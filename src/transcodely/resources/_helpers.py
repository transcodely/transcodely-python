"""Internal helpers shared by resource modules."""

from __future__ import annotations

import sys
import warnings
from collections.abc import Iterator, Mapping
from datetime import datetime
from types import FrameType
from typing import Any

from google.protobuf import json_format, timestamp_pb2
from google.protobuf.descriptor import Descriptor, EnumDescriptor
from google.protobuf.message import Message

from .._codec.json_codec import expand_enum_value, simplify_enum_value, transform_enums_in_dict
from .._transport.transport import CallOptions

_PACKAGE = __name__.split(".")[0]


def fill_from_dict(msg: Message, data: Mapping[str, Any]) -> Message:
    """Populate the request ``msg`` from a plain dict, accepting simplified-enum strings.

    The codec's enum-expand pass lets callers pass ``{"codec": "h264"}`` while
    the proto stores ``VIDEO_CODEC_H264`` (an int after parse). At any depth, a
    ``datetime`` (e.g. ``expires_at=``) is sent as an RFC 3339 timestamp (a
    naive one is taken as UTC) and a generated message works like its dict.

    A field name or enum word the request does not have cannot be sent, so it
    is left out with a ``UserWarning`` naming it.
    """
    payload = _json_value(data)
    transform_enums_in_dict(payload, msg.DESCRIPTOR, mode="expand")
    for problem in _dropped(payload, msg.DESCRIPTOR, ""):
        warn_caller(f"{msg.DESCRIPTOR.name}: {problem}; it was ignored")
    json_format.ParseDict(payload, msg, ignore_unknown_fields=True)
    return msg


def decode_dict(msg: Message, data: Mapping[str, Any]) -> Message:
    """Populate ``msg`` from data the API sent.

    Unlike :func:`fill_from_dict` this is silent about fields and enum words it
    does not know: the API may have added them after this SDK was released.
    """
    payload = _json_value(data)
    transform_enums_in_dict(payload, msg.DESCRIPTOR, mode="expand")
    json_format.ParseDict(payload, msg, ignore_unknown_fields=True)
    return msg


def kwargs_options(opts: Any) -> CallOptions | None:
    """``opts=`` of a method whose other arguments are request fields.

    These methods once took any keyword and dropped the ones they did not know,
    ``opts`` included, so something other than a :class:`CallOptions` keeps
    being ignored there, with a warning.
    """
    if opts is None or isinstance(opts, CallOptions):
        return opts
    warn_caller(f"opts must be a CallOptions, got {type(opts).__name__}; it was ignored")
    return None


def warn_caller(message: str) -> None:
    """Emit a ``UserWarning`` pointing at the first frame outside this package."""
    level = 1
    frame: FrameType | None = sys._getframe()
    while frame is not None and frame.f_globals.get("__name__", "").split(".")[0] == _PACKAGE:
        frame = frame.f_back
        level += 1
    warnings.warn(message, UserWarning, stacklevel=level)


def _json_value(value: Any) -> Any:
    """A JSON-ready copy of ``value``; the caller's own dicts are never modified."""
    if isinstance(value, datetime):
        return _timestamp_json(value)
    if isinstance(value, Message):
        return json_format.MessageToDict(value, preserving_proto_field_name=True)
    if isinstance(value, Mapping):
        return {k: _json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(v) for v in value]
    return value


def _dropped(data: Any, desc: Descriptor, path: str) -> Iterator[str]:
    """Describe each part of ``data`` that ``ParseDict`` would silently leave out.

    ``data`` has been through the enum-expand pass. Only field names and enum
    words are quoted, never another value (it may be a credential).
    """
    # Well-known types (Timestamp, Struct, ...) have their own JSON forms.
    if not isinstance(data, dict) or desc.full_name.startswith("google.protobuf."):
        return
    fields = {name: f for f in desc.fields for name in (f.name, f.json_name)}
    for key, value in data.items():
        field = fields.get(key)
        where = f"{path}{key}"
        if field is None:
            yield f"unknown field {where!r}"
            continue
        kind = field
        items: list[tuple[str, Any]] = [(where, value)]
        if field.message_type and field.message_type.GetOptions().map_entry:
            kind = field.message_type.fields_by_name["value"]
            items = (
                [(f"{where}[{k!r}]", v) for k, v in value.items()]
                if isinstance(value, dict)
                else []
            )
        elif isinstance(value, list):
            items = [(f"{where}[{i}]", v) for i, v in enumerate(value)]
        for item_path, item in items:
            if kind.message_type:
                yield from _dropped(item, kind.message_type, f"{item_path}.")
            elif kind.enum_type and isinstance(item, str) and not _is_enum(item, kind.enum_type):
                yield (
                    f"unknown value {item!r} for {item_path!r} "
                    f"(expected one of: {_enum_words(kind.enum_type)})"
                )


def _is_enum(value: str, enum_desc: EnumDescriptor) -> bool:
    if value in enum_desc.values_by_name:
        return True
    try:
        int(value)  # protobuf JSON also accepts an enum's number as a string
    except ValueError:
        return False
    return True


def _enum_words(enum_desc: EnumDescriptor) -> str:
    return ", ".join(
        simplify_enum_value(v.name, enum_desc) for v in enum_desc.values if v.number != 0
    )


def _timestamp_json(value: datetime) -> str:
    ts = timestamp_pb2.Timestamp()
    ts.FromDatetime(value)
    return str(ts.ToJsonString())


def resolve_enum(value: int | str, enum_desc: EnumDescriptor) -> int:
    """Resolve an enum value from either the raw proto int or a string.

    Strings may be the simplified lowercase wire form (``"standard"``,
    ``"processing"``) or the canonical proto name (``"JOB_PRIORITY_STANDARD"``) —
    both resolve to the same int via the codec's inbound ``expand`` rule. Ints
    pass through unchanged (proto3 enums are open, so an unknown int is the
    caller's responsibility). Used for scalar enum kwargs that are set on a
    request directly rather than through :func:`fill_from_dict`.
    """
    if isinstance(value, bool):  # bool is an int subclass — reject it explicitly.
        raise TypeError(f"{enum_desc.name} value must be an int or str, got bool: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        name = expand_enum_value(value, enum_desc)
        entry = enum_desc.values_by_name.get(name)
        if entry is None:
            raise ValueError(
                f"unknown {enum_desc.name} value {value!r}; "
                f"expected one of: {_enum_words(enum_desc)}"
            )
        return int(entry.number)
    raise TypeError(f"{enum_desc.name} value must be an int or str, got {type(value).__name__}")


def assign_pagination(
    req_pagination: Any,
    *,
    limit: int | None = None,
    cursor: str | None = None,
    offset: int | None = None,
) -> None:
    """Fill a ``PaginationRequest``. ``cursor`` is passed through unchanged:
    the API's cursors are opaque. Callers pass ``offset`` for the first page
    only (see :func:`first_page_offset`); the API ignores it next to a cursor."""
    if limit is not None:
        req_pagination.limit = limit
    if cursor:
        req_pagination.cursor = cursor
    if offset is not None:
        req_pagination.offset = offset


def first_page_offset(
    offset: int | None, page_cursor: str | None, start_cursor: str | None
) -> int | None:
    """``offset`` for the request of the walk's first page, ``None`` after it.

    An offset positions where a list starts; later pages follow the cursor the
    API returned, so repeating the offset there would be ignored at best.
    """
    return offset if (page_cursor or None) == (start_cursor or None) else None
