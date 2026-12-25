"""Preset resource."""

from __future__ import annotations

from typing import Any

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import preset_pb2
from ._helpers import (
    assign_pagination,
    fill_from_dict,
    first_page_offset,
    kwargs_options,
    resolve_enum,
)

_SERVICE = "transcodely.v1.PresetService"


class Presets:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(self, *, opts: CallOptions | None = None, **kwargs: Any) -> preset_pb2.Preset:
        req = fill_from_dict(preset_pb2.CreatePresetRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Create", req, preset_pb2.CreatePresetResponse(), kwargs_options(opts)
        ).preset

    def get(self, id: str, opts: CallOptions | None = None) -> preset_pb2.Preset:
        req = preset_pb2.GetPresetRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, preset_pb2.GetPresetResponse(), opts).preset

    def get_by_slug(self, slug: str, opts: CallOptions | None = None) -> preset_pb2.Preset:
        req = preset_pb2.GetPresetBySlugRequest(slug=slug)
        return self._t.unary(
            _SERVICE, "GetBySlug", req, preset_pb2.GetPresetBySlugResponse(), opts
        ).preset

    def list(
        self,
        *,
        include_system: bool | None = None,
        content_type: int | str | None = None,
        quality_tier: int | str | None = None,
        video_codec: int | str | None = None,
        delivery_format: int | str | None = None,
        app_id: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[preset_pb2.Preset]:
        """Presets: system presets first (unless ``include_system=False``), then by name.

        ``content_type`` (``"film"``, ``"animation"``, ...), ``quality_tier``
        (``"economy"``, ``"standard"``, ``"premium"``), ``video_codec``
        (``"h264"``, ...) and ``delivery_format`` (``"hls"``, ...) accept the
        simplified string or the generated constant. ``app_id`` narrows custom
        presets to one app. ``offset`` skips rows on the first page only; pass a
        saved ``next_cursor`` as ``cursor`` to resume a walk.
        """
        fields = preset_pb2.ListPresetsRequest.DESCRIPTOR.fields_by_name
        given = {
            "content_type": content_type,
            "quality_tier": quality_tier,
            "video_codec": video_codec,
            "delivery_format": delivery_format,
        }
        enum_values = {
            field: resolve_enum(value, fields[field].enum_type)
            for field, value in given.items()
            if value is not None
        }

        def fetch(page_cursor: str | None) -> PageContents[preset_pb2.Preset]:
            req = preset_pb2.ListPresetsRequest()
            if include_system is not None:
                req.include_system = include_system
            for field, value in enum_values.items():
                setattr(req, field, value)
            if app_id is not None:
                req.app_id = app_id
            assign_pagination(
                req.pagination,
                limit=limit,
                cursor=page_cursor,
                offset=first_page_offset(offset, page_cursor, cursor),
            )
            res = self._t.unary(_SERVICE, "List", req, preset_pb2.ListPresetsResponse(), opts)
            return PageContents(
                items=list(res.presets), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def update(self, *, opts: CallOptions | None = None, **kwargs: Any) -> preset_pb2.Preset:
        req = fill_from_dict(preset_pb2.UpdatePresetRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Update", req, preset_pb2.UpdatePresetResponse(), kwargs_options(opts)
        ).preset

    def duplicate(self, *, opts: CallOptions | None = None, **kwargs: Any) -> preset_pb2.Preset:
        req = fill_from_dict(preset_pb2.DuplicatePresetRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Duplicate", req, preset_pb2.DuplicatePresetResponse(), kwargs_options(opts)
        ).preset

    def archive(self, id: str, opts: CallOptions | None = None) -> preset_pb2.Preset:
        req = preset_pb2.ArchivePresetRequest(id=id)
        return self._t.unary(
            _SERVICE, "Archive", req, preset_pb2.ArchivePresetResponse(), opts
        ).preset
