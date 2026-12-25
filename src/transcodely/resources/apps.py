"""App resource."""

from __future__ import annotations

from typing import Any

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import app_pb2
from ._helpers import assign_pagination, fill_from_dict, kwargs_options

_SERVICE = "transcodely.v1.AppService"


class Apps:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(self, *, opts: CallOptions | None = None, **kwargs: Any) -> app_pb2.App:
        req = fill_from_dict(app_pb2.CreateAppRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Create", req, app_pb2.CreateAppResponse(), kwargs_options(opts)
        ).app

    def get(self, id: str, opts: CallOptions | None = None) -> app_pb2.App:
        req = app_pb2.GetAppRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, app_pb2.GetAppResponse(), opts).app

    def get_effective_limits(
        self, id: str, opts: CallOptions | None = None
    ) -> app_pb2.AppEffectiveLimits | None:
        """What a new job or video on this app may ask for right now.

        The job-shape limits of the app's plan, or the free tier's while its
        organization has no usable payment method or an unpaid invoice:
        ``max_output_duration_seconds`` (absent: no limit),
        ``allowed_quality_tiers`` (empty: every tier) and ``free_tier``. While
        ``free_tier`` is true, a hosted video longer than the limit is
        processed up to that length and carries ``Video.truncation``; a
        ``jobs.create`` job that long is refused with
        ``output_duration_limit_exceeded``.

        Calls the same ``AppService.Get`` as :meth:`get` (which returns only
        the app). Returns ``None`` when the API could not read the limits.
        """
        req = app_pb2.GetAppRequest(id=id)
        res = self._t.unary(_SERVICE, "Get", req, app_pb2.GetAppResponse(), opts)
        return res.effective_limits if res.HasField("effective_limits") else None

    def update(self, *, opts: CallOptions | None = None, **kwargs: Any) -> app_pb2.App:
        req = fill_from_dict(app_pb2.UpdateAppRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Update", req, app_pb2.UpdateAppResponse(), kwargs_options(opts)
        ).app

    def list(
        self,
        *,
        org_id: str | None = None,
        limit: int | None = None,
        include_archived: bool | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[app_pb2.App]:
        """List apps in an organization.

        ``org_id`` (the parent organization, e.g. ``"org_a1b2c3d4e5"``) is required
        by the API. Pass ``include_archived=True`` to include archived apps.
        """

        def fetch(cursor: str | None) -> PageContents[app_pb2.App]:
            req = app_pb2.ListAppsRequest()
            if org_id is not None:
                req.org_id = org_id
            if include_archived is not None:
                req.include_archived = include_archived
            assign_pagination(req.pagination, limit=limit, cursor=cursor)
            res = self._t.unary(_SERVICE, "List", req, app_pb2.ListAppsResponse(), opts)
            return PageContents(
                items=list(res.apps), next_cursor=res.pagination.next_cursor or None
            )

        return Page(fetch, start_cursor=cursor)

    def archive(self, id: str, opts: CallOptions | None = None) -> app_pb2.App:
        req = app_pb2.ArchiveAppRequest(id=id)
        return self._t.unary(_SERVICE, "Archive", req, app_pb2.ArchiveAppResponse(), opts).app

    def enable_hosting(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> app_pb2.EnableHostingResponse:
        req = fill_from_dict(app_pb2.EnableHostingRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "EnableHosting", req, app_pb2.EnableHostingResponse(), kwargs_options(opts)
        )

    def update_hosting_config(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> app_pb2.UpdateHostingConfigResponse:
        """Merge changes into an app's hosting configuration.

        Pass ``id`` and ``hosting_config`` (a dict of the fields to change).
        ``hosting_config["allowed_embed_domains"]`` lists the sites allowed to
        embed the app's hosted player (up to 20 hostnames, optionally ``*.``
        for subdomains or ``:port``); a non-empty list replaces the stored one
        and an empty list leaves it unchanged. Pass
        ``clear_allowed_embed_domains=True`` (with no ``hosting_config``, so no
        other setting is sent) to empty it, so any site may embed the player
        again. Likewise ``clear_cors_allowed_origins=True`` empties
        ``cors_allowed_origins``, leaving only the system defaults (the
        player's own origin) allowed to fetch from the CDN; it is refused
        together with a non-empty ``hosting_config["cors_allowed_origins"]``.
        """
        req = fill_from_dict(app_pb2.UpdateHostingConfigRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "UpdateHostingConfig",
            req,
            app_pb2.UpdateHostingConfigResponse(),
            kwargs_options(opts),
        )

    def update_spend_limit(
        self,
        app_id: str,
        monthly_spend_limit_eur: float | None = None,
        opts: CallOptions | None = None,
    ) -> app_pb2.App:
        """Set or clear an app's monthly transcoding spend cap.

        Pass ``monthly_spend_limit_eur`` (must be > 0) to set the cap, or leave it
        ``None`` to clear the cap and return the app to unlimited. ``set_spend_limit``
        and ``clear_spend_limit`` are the ergonomic shorthands.
        """
        req = app_pb2.UpdateSpendLimitRequest(app_id=app_id)
        if monthly_spend_limit_eur is not None:
            # Setting the optional field marks presence; leaving it unset omits it
            # from the request, which the server reads as "clear the cap".
            req.monthly_spend_limit_eur = monthly_spend_limit_eur
        return self._t.unary(
            _SERVICE, "UpdateSpendLimit", req, app_pb2.UpdateSpendLimitResponse(), opts
        ).app

    def set_spend_limit(
        self, app_id: str, monthly_spend_limit_eur: float, opts: CallOptions | None = None
    ) -> app_pb2.App:
        """Set the app's monthly transcoding spend cap in EUR (must be > 0).

        Once recorded spend for the current billing period reaches the cap, new
        jobs are rejected with the ``limit_exceeded`` error code; in-flight jobs
        are never stopped. Use :meth:`clear_spend_limit` to return to unlimited.
        """
        return self.update_spend_limit(app_id, monthly_spend_limit_eur, opts)

    def clear_spend_limit(self, app_id: str, opts: CallOptions | None = None) -> app_pb2.App:
        """Clear the app's monthly spend cap, returning it to unlimited (the default)."""
        return self.update_spend_limit(app_id, None, opts)

    def get_spend(self, app_id: str, opts: CallOptions | None = None) -> app_pb2.GetSpendResponse:
        """Get the app's current-period transcoding spend against its limit.

        Returns the billing-period bounds, EUR spent so far, the cap (if set), and
        whether the 80% warning and 100% breach events have fired this period.
        """
        req = app_pb2.GetSpendRequest(app_id=app_id)
        return self._t.unary(_SERVICE, "GetSpend", req, app_pb2.GetSpendResponse(), opts)

    def get_pricing(
        self, app_id: str | None = None, opts: CallOptions | None = None
    ) -> app_pb2.GetPricingResponse:
        """Get the prices an app pays.

        Returns every chargeable item with its effective EUR rate, whether the
        account has a custom rate for it (``custom``), and the public list price.
        Leave ``app_id`` as ``None`` to price the API key's own app (dashboard
        callers: the organization's first active app). Prices are fixed when a job is
        created, so a price change applies to jobs created after it.
        """
        req = app_pb2.GetPricingRequest()
        if app_id is not None:
            req.app_id = app_id
        return self._t.unary(_SERVICE, "GetPricing", req, app_pb2.GetPricingResponse(), opts)
