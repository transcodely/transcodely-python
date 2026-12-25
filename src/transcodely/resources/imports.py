"""Import resource — bring a whole video library in with one request.

An import is a list of source URLs, each of which becomes a hosted video
through the same path as ``videos.create_from_url``: the same URL checks, the
same admission, the same hosted ABR ladder, the same pricing.

The lifecycle is:

1. ``create`` (status ``"draft"``) with up to 1,000 items, and ``add_items``
   to append more, up to 10,000 per import. Nothing is fetched or encoded yet;
   every import carries a ``quote`` (item count, known source minutes,
   estimated encode cost and estimated monthly storage cost).
2. ``start`` with a spend cap (``max_spend_eur``, status ``"running"``). Items
   are dispatched in submission order at a bounded rate.
3. If the next item would take the import over its cap, the import pauses
   (``"paused"``, ``pause_reason`` ``"spend_cap_reached"``). Raising the cap
   with ``update`` resumes it.
4. When every item has finished, the import is ``"completed"`` and the
   ``import.completed`` webhook fires once.

Re-running an import is safe: an item whose ``external_id`` is already held by
a pending, running or succeeded item of the same app is recorded as
``"skipped"`` and creates no video.

Every response carries the import in a field named ``import``, a Python
keyword; the methods here return the :class:`~transcodely.types.Import`
itself, so you never have to reach for it.
"""

from __future__ import annotations

from typing import Any, cast

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import import_pb2
from ._helpers import assign_pagination, fill_from_dict, kwargs_options, resolve_enum

_SERVICE = "transcodely.v1.ImportService"


def _import_of(res: Any) -> import_pb2.Import:
    # The response field is named ``import`` (a keyword), so read it by name.
    return cast("import_pb2.Import", getattr(res, "import"))


class Imports:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(self, *, opts: CallOptions | None = None, **kwargs: Any) -> import_pb2.Import:
        """Create an import in ``"draft"`` with its first batch of items (1 to 1,000).

        Pass ``source`` (``{"type": "urls"}``) and ``items`` (dicts with ``url``
        and optional ``external_id``, ``title``, ``description``, ``tags``,
        ``duration_seconds``, ``visibility``, ``text_tracks``), plus optional
        ``defaults`` (``visibility``, ``preset``, ``auto_captions``,
        ``auto_translations``, ``tags``), ``max_spend_eur`` and ``app_id``.
        Nothing is fetched or encoded until :meth:`start`; the returned import
        carries the ``quote``.

        Every item URL is checked up front: a URL that is not http(s), or that
        points at a private or internal address, fails the whole request with
        ``invalid_argument`` (code ``invalid_input_url``), naming the item.
        """
        req = fill_from_dict(import_pb2.CreateImportRequest(), kwargs)
        return _import_of(
            self._t.unary(
                _SERVICE, "Create", req, import_pb2.CreateImportResponse(), kwargs_options(opts)
            )
        )

    def add_items(self, *, opts: CallOptions | None = None, **kwargs: Any) -> import_pb2.Import:
        """Append items (1 to 1,000 per call) to a ``"draft"`` import.

        Pass ``id`` (the ``imp_...`` import) and ``items``, plus optional
        ``app_id``. Up to 10,000 items per import. Returns the import with its
        recomputed quote. Refused with failed_precondition (code
        ``import_invalid_state``) once the import has been started or canceled.
        """
        req = fill_from_dict(import_pb2.AddImportItemsRequest(), kwargs)
        return _import_of(
            self._t.unary(
                _SERVICE, "AddItems", req, import_pb2.AddImportItemsResponse(), kwargs_options(opts)
            )
        )

    def get(self, id: str, opts: CallOptions | None = None) -> import_pb2.Import:
        """Fetch an import by ID (``imp_*``), with its quote, spend and item counts."""
        req = import_pb2.GetImportRequest(id=id)
        return _import_of(self._t.unary(_SERVICE, "Get", req, import_pb2.GetImportResponse(), opts))

    def list(
        self,
        *,
        status: int | str | None = None,
        app_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[import_pb2.Import]:
        """Imports in scope, newest first.

        ``status`` accepts the simplified wire string (``"paused"``) as well as
        the generated constant.
        """
        resolved_status = (
            None if status is None else resolve_enum(status, import_pb2.ImportStatus.DESCRIPTOR)
        )

        def fetch(cursor: str | None) -> PageContents[import_pb2.Import]:
            req = import_pb2.ListImportsRequest()
            if app_id is not None:
                req.app_id = app_id
            if resolved_status is not None:
                # resolve_enum returns a plain int; the field is typed as the enum.
                req.status = cast("import_pb2.ImportStatus", resolved_status)
            assign_pagination(req.pagination, limit=limit, cursor=cursor)
            res = self._t.unary(_SERVICE, "List", req, import_pb2.ListImportsResponse(), opts)
            return PageContents(
                items=list(res.imports), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def start(
        self,
        id: str,
        *,
        max_spend_eur: float | None = None,
        opts: CallOptions | None = None,
    ) -> import_pb2.Import:
        """Start a ``"draft"`` import.

        A spend cap is required: pass ``max_spend_eur`` here, or set it at
        :meth:`create` or with :meth:`update`. Enables managed hosting on the
        app if it is not enabled yet, exactly as ``videos.create_from_url``
        does, and refuses with the same errors when it cannot. Refused with
        invalid_argument when the import has no pending items.
        """
        req = import_pb2.StartImportRequest(id=id)
        if max_spend_eur is not None:
            req.max_spend_eur = max_spend_eur
        return _import_of(
            self._t.unary(_SERVICE, "Start", req, import_pb2.StartImportResponse(), opts)
        )

    def update(self, *, opts: CallOptions | None = None, **kwargs: Any) -> import_pb2.Import:
        """Change an import's spend cap.

        Pass ``id`` and ``max_spend_eur``, plus optional ``app_id``. Allowed
        while the import is ``"draft"``, ``"running"`` or ``"paused"``. When the
        import is paused with ``pause_reason`` ``"spend_cap_reached"``, setting
        a cap resumes it; it pauses again if the new cap still leaves no room
        for the next item.
        """
        req = fill_from_dict(import_pb2.UpdateImportRequest(), kwargs)
        return _import_of(
            self._t.unary(
                _SERVICE, "Update", req, import_pb2.UpdateImportResponse(), kwargs_options(opts)
            )
        )

    def pause(self, id: str, opts: CallOptions | None = None) -> import_pb2.Import:
        """Pause a ``"running"`` import (``pause_reason`` ``"manual"``).

        Items already dispatched keep encoding; no new items are dispatched.
        """
        req = import_pb2.PauseImportRequest(id=id)
        return _import_of(
            self._t.unary(_SERVICE, "Pause", req, import_pb2.PauseImportResponse(), opts)
        )

    def resume(self, id: str, opts: CallOptions | None = None) -> import_pb2.Import:
        """Resume a ``"paused"`` import, whatever paused it.

        If the cause is still there (the cap is still too low, the app spend
        limit is still reached), the import pauses again with the same reason
        on the next dispatch.
        """
        req = import_pb2.ResumeImportRequest(id=id)
        return _import_of(
            self._t.unary(_SERVICE, "Resume", req, import_pb2.ResumeImportResponse(), opts)
        )

    def cancel(self, id: str, opts: CallOptions | None = None) -> import_pb2.Import:
        """Cancel a ``"draft"``, ``"running"`` or ``"paused"`` import.

        Items not yet dispatched become ``"canceled"``. Videos already being
        encoded finish, and their cost is still added to ``spent_eur``. Refused
        with failed_precondition (code ``import_invalid_state``) for a completed
        or already canceled import.
        """
        req = import_pb2.CancelImportRequest(id=id)
        return _import_of(
            self._t.unary(_SERVICE, "Cancel", req, import_pb2.CancelImportResponse(), opts)
        )

    # ---- Source libraries (Vimeo): not available yet ------------------------

    def preview(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> import_pb2.ImportPreview:
        """Preview an import of a source library. **Not available yet.**

        Vimeo import is not available yet: the API refuses every request with
        a ``vimeo`` source with :class:`~transcodely.InvalidRequestError` (code
        ``parameter_unsupported``, "Vimeo import is not available yet.") before
        anything is stored or Vimeo is called, and a ``urls`` source has
        nothing to preview. The method exists so the SDK covers the API.

        Pass ``source`` (``{"type": "vimeo", "vimeo": {"access_token": ...,
        "folder_ids": [...]}}``), plus optional ``defaults`` and ``app_id``.
        Would return the :class:`~transcodely.types.ImportPreview`. The access
        token is write-only: never returned, never put in an error by this SDK.
        """
        req = fill_from_dict(import_pb2.PreviewImportRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Preview", req, import_pb2.PreviewImportResponse(), kwargs_options(opts)
        ).preview

    def update_source_credentials(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> import_pb2.Import:
        """Replace an import's source credential. **Not available yet.**

        Vimeo import is not available yet; the API refuses this with
        :class:`~transcodely.InvalidRequestError` (code
        ``parameter_unsupported``). Pass ``id`` and ``vimeo``
        (``{"access_token": ...}``), plus optional ``app_id``. Would return the
        import, ``"running"`` again if it was paused for its credential.
        """
        req = fill_from_dict(import_pb2.UpdateImportSourceCredentialsRequest(), kwargs)
        return _import_of(
            self._t.unary(
                _SERVICE,
                "UpdateSourceCredentials",
                req,
                import_pb2.UpdateImportSourceCredentialsResponse(),
                kwargs_options(opts),
            )
        )

    def export_mapping(
        self,
        id: str,
        *,
        format: int | str | None = None,
        opts: CallOptions | None = None,
    ) -> import_pb2.ExportImportMappingResponse:
        """Download an import's mapping of source videos to created videos.

        One row per item: source id and URL, Transcodely video id, player URL
        and embed code, status. Built for swapping embeds after a
        source-library (Vimeo) import, which is **not available yet**; the call
        itself is not gated. ``format`` is ``"csv"`` (the default) or
        ``"json"``. Returns the
        whole response: ``.content`` (the file's bytes), ``.content_type`` and
        ``.filename``.
        """
        req = import_pb2.ExportImportMappingRequest(id=id)
        if format is not None:
            req.format = cast(
                "import_pb2.ImportMappingFormat",
                resolve_enum(format, import_pb2.ImportMappingFormat.DESCRIPTOR),
            )
        return self._t.unary(
            _SERVICE, "ExportMapping", req, import_pb2.ExportImportMappingResponse(), opts
        )

    def list_items(
        self,
        id: str,
        *,
        status: int | str | None = None,
        app_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[import_pb2.ImportItem]:
        """An import's items in submission order, optionally filtered by status.

        Each item carries the video it created (``video_id``); failed items
        carry the standard error code and message in ``error``. ``status``
        accepts the simplified wire string (``"failed"``) as well as the
        generated constant.
        """
        resolved_status = (
            None if status is None else resolve_enum(status, import_pb2.ImportItemStatus.DESCRIPTOR)
        )

        def fetch(cursor: str | None) -> PageContents[import_pb2.ImportItem]:
            req = import_pb2.ListImportItemsRequest(id=id)
            if app_id is not None:
                req.app_id = app_id
            if resolved_status is not None:
                req.status = cast("import_pb2.ImportItemStatus", resolved_status)
            assign_pagination(req.pagination, limit=limit, cursor=cursor)
            res = self._t.unary(
                _SERVICE, "ListItems", req, import_pb2.ListImportItemsResponse(), opts
            )
            return PageContents(
                items=list(res.items), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)
