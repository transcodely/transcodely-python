"""Organization resource."""

from __future__ import annotations

from typing import Any

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import organization_pb2
from ._helpers import assign_pagination, fill_from_dict, first_page_offset, kwargs_options

_SERVICE = "transcodely.v1.OrganizationService"


class Organizations:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def check_slug(
        self, slug: str, opts: CallOptions | None = None
    ) -> organization_pb2.CheckSlugResponse:
        req = organization_pb2.CheckSlugRequest(slug=slug)
        return self._t.unary(_SERVICE, "CheckSlug", req, organization_pb2.CheckSlugResponse(), opts)

    def create(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> organization_pb2.Organization:
        req = fill_from_dict(organization_pb2.CreateOrganizationRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "Create",
            req,
            organization_pb2.CreateOrganizationResponse(),
            kwargs_options(opts),
        ).organization

    def get(
        self, id_or_slug: str, opts: CallOptions | None = None
    ) -> organization_pb2.Organization:
        """Look up by ID (``org_*``) or slug."""
        req = organization_pb2.GetOrganizationRequest(id_or_slug=id_or_slug)
        return self._t.unary(
            _SERVICE,
            "Get",
            req,
            organization_pb2.GetOrganizationResponse(),
            opts,
        ).organization

    def update(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> organization_pb2.Organization:
        req = fill_from_dict(organization_pb2.UpdateOrganizationRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "Update",
            req,
            organization_pb2.UpdateOrganizationResponse(),
            kwargs_options(opts),
        ).organization

    def list(
        self,
        *,
        include_inactive: bool | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[organization_pb2.Organization]:
        """Organizations, newest first.

        ``include_inactive=True`` adds suspended and deleted organizations.
        ``offset`` skips rows on the first page only; pass a saved
        ``next_cursor`` as ``cursor`` to resume a walk.
        """

        def fetch(page_cursor: str | None) -> PageContents[organization_pb2.Organization]:
            req = organization_pb2.ListOrganizationsRequest()
            if include_inactive is not None:
                req.include_inactive = include_inactive
            assign_pagination(
                req.pagination,
                limit=limit,
                cursor=page_cursor,
                offset=first_page_offset(offset, page_cursor, cursor),
            )
            res = self._t.unary(
                _SERVICE, "List", req, organization_pb2.ListOrganizationsResponse(), opts
            )
            return PageContents(
                items=list(res.organizations),
                next_cursor=res.pagination.next_cursor or None,
            )

        return Page(fetch, start_cursor=cursor)
