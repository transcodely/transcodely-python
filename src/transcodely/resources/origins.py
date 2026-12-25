"""Origin resource — input/output storage destinations."""

from __future__ import annotations

from typing import Any, cast

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import origin_pb2
from ._helpers import (
    assign_pagination,
    fill_from_dict,
    first_page_offset,
    kwargs_options,
    resolve_enum,
)

_SERVICE = "transcodely.v1.OriginService"


class Origins:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(self, *, opts: CallOptions | None = None, **kwargs: Any) -> origin_pb2.Origin:
        req = fill_from_dict(origin_pb2.CreateOriginRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Create", req, origin_pb2.CreateOriginResponse(), kwargs_options(opts)
        ).origin

    def get(self, id: str, opts: CallOptions | None = None) -> origin_pb2.Origin:
        req = origin_pb2.GetOriginRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, origin_pb2.GetOriginResponse(), opts).origin

    def list(
        self,
        *,
        provider: int | str | None = None,
        status: int | str | None = None,
        permission: int | str | None = None,
        include_archived: bool | None = None,
        app_id: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[origin_pb2.Origin]:
        """Origins, newest first.

        ``provider`` (``"s3"``, ``"gcs"``, ``"r2"``, ...), ``status`` and
        ``permission`` (``"read"`` / ``"write"``) accept the simplified string
        or the generated constant. ``include_archived=True`` adds archived
        origins. ``app_id`` is optional for an API-key caller (the key's own
        app is used). ``offset`` skips rows on the first page only; pass a
        saved ``next_cursor`` as ``cursor`` to resume a walk.
        """
        provider_value = (
            None
            if provider is None
            else resolve_enum(provider, origin_pb2.OriginProvider.DESCRIPTOR)
        )
        status_value = (
            None if status is None else resolve_enum(status, origin_pb2.OriginStatus.DESCRIPTOR)
        )
        permission_value = (
            None
            if permission is None
            else resolve_enum(permission, origin_pb2.OriginPermission.DESCRIPTOR)
        )

        def fetch(page_cursor: str | None) -> PageContents[origin_pb2.Origin]:
            req = origin_pb2.ListOriginsRequest()
            # resolve_enum returns a plain int; the fields are typed as the enums.
            if provider_value is not None:
                req.provider = cast("origin_pb2.OriginProvider", provider_value)
            if status_value is not None:
                req.status = cast("origin_pb2.OriginStatus", status_value)
            if permission_value is not None:
                req.permission = cast("origin_pb2.OriginPermission", permission_value)
            if include_archived is not None:
                req.include_archived = include_archived
            if app_id is not None:
                req.app_id = app_id
            assign_pagination(
                req.pagination,
                limit=limit,
                cursor=page_cursor,
                offset=first_page_offset(offset, page_cursor, cursor),
            )
            res = self._t.unary(_SERVICE, "List", req, origin_pb2.ListOriginsResponse(), opts)
            return PageContents(
                items=list(res.origins), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def update(self, *, opts: CallOptions | None = None, **kwargs: Any) -> origin_pb2.Origin:
        req = fill_from_dict(origin_pb2.UpdateOriginRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Update", req, origin_pb2.UpdateOriginResponse(), kwargs_options(opts)
        ).origin

    def validate(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> origin_pb2.ValidateOriginResponse:
        req = fill_from_dict(origin_pb2.ValidateOriginRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Validate", req, origin_pb2.ValidateOriginResponse(), kwargs_options(opts)
        )

    def archive(self, id: str, opts: CallOptions | None = None) -> origin_pb2.Origin:
        req = origin_pb2.ArchiveOriginRequest(id=id)
        return self._t.unary(
            _SERVICE, "Archive", req, origin_pb2.ArchiveOriginResponse(), opts
        ).origin
