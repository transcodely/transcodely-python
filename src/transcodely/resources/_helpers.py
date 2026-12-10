"""Internal helpers shared by resource modules."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from google.protobuf import json_format, timestamp_pb2
from google.protobuf.descriptor import EnumDescriptor
from google.protobuf.message import Message

from .._codec.json_codec import expand_enum_value, simplify_enum_value, transform_enums_in_dict


def fill_from_dict(msg: Message, data: Mapping[str, Any]) -> Message:
    """Populate ``msg`` from a plain dict, accepting simplified-enum strings.

    The codec's enum-expand pass lets callers pass ``{"codec": "h264"}`` while
    the proto stores ``VIDEO_CODEC_H264`` (an int after parse). A top-level
    ``datetime`` (e.g. ``expires_at=``) is sent as an RFC 3339 timestamp; a
    naive one is taken as UTC.
    """
    payload = {k: _timestamp_json(v) if isinstance(v, datetime) else v for k, v in data.items()}
    transform_enums_in_dict(payload, msg.DESCRIPTOR, mode="expand")
    json_format.ParseDict(payload, msg, ignore_unknown_fields=True)
    return msg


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
            allowed = ", ".join(
                simplify_enum_value(v.name, enum_desc) for v in enum_desc.values if v.number != 0
            )
            raise ValueError(
                f"unknown {enum_desc.name} value {value!r}; expected one of: {allowed}"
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
