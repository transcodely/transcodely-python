"""Membership resource."""

from __future__ import annotations

from typing import Any, cast

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import membership_pb2
from ._helpers import (
    assign_pagination,
    fill_from_dict,
    first_page_offset,
    kwargs_options,
    resolve_enum,
)

_SERVICE = "transcodely.v1.MembershipService"


class Memberships:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def list(
        self,
        *,
        status: int | str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[membership_pb2.MembershipWithUser]:
        """List memberships, optionally filtered by ``status``.

        ``status`` accepts the simplified lowercase string (``"active"``,
        ``"invited"``, ``"suspended"``) or the raw ``MembershipStatus`` int.
        ``offset`` skips rows on the first page only; pass a saved
        ``next_cursor`` as ``cursor`` to resume a walk.
        """
        status_value = (
            resolve_enum(status, membership_pb2.MembershipStatus.DESCRIPTOR)
            if status is not None
            else None
        )

        def fetch(page_cursor: str | None) -> PageContents[membership_pb2.MembershipWithUser]:
            req = membership_pb2.ListMembershipsRequest()
            if status_value is not None:
                # resolve_enum returns a plain int; the field is typed as the enum.
                req.status = cast("membership_pb2.MembershipStatus", status_value)
            assign_pagination(
                req.pagination,
                limit=limit,
                cursor=page_cursor,
                offset=first_page_offset(offset, page_cursor, cursor),
            )
            res = self._t.unary(
                _SERVICE, "List", req, membership_pb2.ListMembershipsResponse(), opts
            )
            return PageContents(
                items=list(res.memberships), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def get(self, id: str, opts: CallOptions | None = None) -> membership_pb2.MembershipWithUser:
        req = membership_pb2.GetMembershipRequest(id=id)
        return self._t.unary(
            _SERVICE, "Get", req, membership_pb2.GetMembershipResponse(), opts
        ).membership

    def update_role(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> membership_pb2.Membership:
        req = fill_from_dict(membership_pb2.UpdateMembershipRoleRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "UpdateRole",
            req,
            membership_pb2.UpdateMembershipRoleResponse(),
            kwargs_options(opts),
        ).membership

    def remove(self, id: str, opts: CallOptions | None = None) -> None:
        req = membership_pb2.RemoveMembershipRequest(id=id)
        self._t.unary(_SERVICE, "Remove", req, membership_pb2.RemoveMembershipResponse(), opts)
