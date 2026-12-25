"""API key resource."""

from __future__ import annotations

from typing import Any

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import api_key_pb2
from ._helpers import assign_pagination, fill_from_dict, first_page_offset, kwargs_options

_SERVICE = "transcodely.v1.APIKeyService"


class ApiKeys:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> api_key_pb2.CreateAPIKeyResponse:
        """Create a new key. The full secret is only present on this response — store it safely.

        Keys are created from the dashboard (a user session): a call
        authenticated with an API key is refused with
        :class:`~transcodely.PermissionError`, so a leaked key cannot mint more.
        """
        req = fill_from_dict(api_key_pb2.CreateAPIKeyRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Create", req, api_key_pb2.CreateAPIKeyResponse(), kwargs_options(opts)
        )

    def get(self, id: str, opts: CallOptions | None = None) -> api_key_pb2.APIKey:
        req = api_key_pb2.GetAPIKeyRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, api_key_pb2.GetAPIKeyResponse(), opts).api_key

    def list(
        self,
        *,
        include_revoked: bool | None = None,
        app_id: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[api_key_pb2.APIKey]:
        """API keys, newest first.

        ``include_revoked=True`` adds revoked keys. ``app_id`` is optional for
        an API-key caller (the key's own app is used). ``offset`` skips rows on
        the first page only; pass a saved ``next_cursor`` as ``cursor`` to
        resume a walk.
        """

        def fetch(page_cursor: str | None) -> PageContents[api_key_pb2.APIKey]:
            req = api_key_pb2.ListAPIKeysRequest()
            if include_revoked is not None:
                req.include_revoked = include_revoked
            if app_id is not None:
                req.app_id = app_id
            assign_pagination(
                req.pagination,
                limit=limit,
                cursor=page_cursor,
                offset=first_page_offset(offset, page_cursor, cursor),
            )
            res = self._t.unary(_SERVICE, "List", req, api_key_pb2.ListAPIKeysResponse(), opts)
            return PageContents(
                items=list(res.api_keys), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def revoke(self, id: str, opts: CallOptions | None = None) -> api_key_pb2.APIKey:
        """Revoke a key; it stops authenticating immediately.

        A call authenticated with an API key may revoke only that same key
        (to retire a leaked or rotated key); revoking any other key is refused
        with :class:`~transcodely.PermissionError`.
        """
        req = api_key_pb2.RevokeAPIKeyRequest(id=id)
        return self._t.unary(
            _SERVICE, "Revoke", req, api_key_pb2.RevokeAPIKeyResponse(), opts
        ).api_key
