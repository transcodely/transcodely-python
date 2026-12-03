"""Every paginated list method, driven over the fake HTTP transport.

The API's list cursors are opaque: the iterator must hand the server's token
back byte for byte, stop when the token is empty, and never loop when a server
hands the same token out twice. A list that validates ``page_size >= 1``
(``ListVideosRequest``) must never send 0.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import pytest

from tests._wire import Recorder, client
from transcodely import Transcodely, TranscodelyError
from transcodely.pagination import Page

# Opaque tokens with every character a base64url / base64 cursor can carry, so a
# re-encoding, strip or unquote anywhere on the way back would show.
TOKEN_1 = "eyJrIjoiam9iXzEiLCJ0IjoxNzMzfQ-_+/=="
TOKEN_2 = "c2Vjb25kIHBhZ2U~.%2F_-=="


@dataclass(frozen=True)
class ListCase:
    name: str
    rpc: str
    items_field: str
    #: "pagination" → request pagination.cursor / response pagination.next_cursor;
    #: "page_token" → request page_token / response next_page_token.
    style: str
    call: Callable[..., Page[Any]]


def _cases() -> list[ListCase]:
    return [
        ListCase("apps.list", "List", "apps", "pagination",
                 lambda c, **kw: c.apps.list(org_id="org_a1b2c3d4e5", **kw)),
        ListCase("api_keys.list", "List", "api_keys", "pagination",
                 lambda c, **kw: c.api_keys.list(**kw)),
        ListCase("billing.list_invoices", "ListInvoices", "invoices", "pagination",
                 lambda c, **kw: c.billing.list_invoices(**kw)),
        ListCase("events.list", "ListEvents", "events", "pagination",
                 lambda c, **kw: c.events.list(**kw)),
        ListCase("imports.list", "List", "imports", "pagination",
                 lambda c, **kw: c.imports.list(**kw)),
        ListCase("imports.list_items", "ListItems", "items", "pagination",
                 lambda c, **kw: c.imports.list_items("imp_a1b2c3d4e5f6", **kw)),
        ListCase("ingest_rules.list", "List", "rules", "pagination",
                 lambda c, **kw: c.ingest_rules.list(**kw)),
        ListCase("ingest_rules.list_events", "ListEvents", "events", "pagination",
                 lambda c, **kw: c.ingest_rules.list_events(**kw)),
        ListCase("jobs.list", "List", "jobs", "pagination",
                 lambda c, **kw: c.jobs.list(**kw)),
        ListCase("memberships.list", "List", "memberships", "pagination",
                 lambda c, **kw: c.memberships.list(**kw)),
        ListCase("organizations.list", "List", "organizations", "pagination",
                 lambda c, **kw: c.organizations.list(**kw)),
        ListCase("origins.list", "List", "origins", "pagination",
                 lambda c, **kw: c.origins.list(**kw)),
        ListCase("presets.list", "List", "presets", "pagination",
                 lambda c, **kw: c.presets.list(**kw)),
        ListCase("users.list", "List", "users", "pagination",
                 lambda c, **kw: c.users.list(**kw)),
        ListCase("videos.list", "List", "videos", "page_token",
                 lambda c, **kw: c.videos.list(**kw)),
        ListCase("videos.list_viewer_progress", "ListViewerProgress", "progress", "page_token",
                 lambda c, **kw: c.videos.list_viewer_progress(viewer_id="user_1", **kw)),
        ListCase("webhook_endpoints.list", "ListWebhookEndpoints", "endpoints", "pagination",
                 lambda c, **kw: c.webhook_endpoints.list(**kw)),
        ListCase("webhook_endpoints.list_deliveries", "ListWebhookDeliveries", "deliveries",
                 "pagination",
                 lambda c, **kw: c.webhook_endpoints.list_deliveries(
                     endpoint_id="whe_a1b2c3d4e5f6", **kw)),
    ]  # fmt: skip


CASES = _cases()


def _page(case: ListCase, n_items: int, token: str | None) -> dict[str, Any]:
    body: dict[str, Any] = {case.items_field: [{} for _ in range(n_items)]}
    if case.style == "pagination":
        body["pagination"] = {"next_cursor": token or ""}
    elif token is not None:
        body["next_page_token"] = token
    return body


def _sent_cursor(case: ListCase, body: dict[str, Any]) -> str | None:
    if case.style == "pagination":
        return (body.get("pagination") or {}).get("cursor") or None
    return body.get("page_token") or None


def _sent_bodies(rec: Recorder) -> list[dict[str, Any]]:
    import json

    return [json.loads(r.content) if r.content else {} for r in rec.requests]


@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_iterator_passes_the_token_back_unchanged_and_stops_on_empty(case: ListCase) -> None:
    rec = Recorder(
        {case.rpc: [_page(case, 2, TOKEN_1), _page(case, 1, TOKEN_2), _page(case, 1, None)]}
    )
    items = list(case.call(client(rec)).auto_paging_iter())

    assert len(items) == 4
    assert len(rec.requests) == 3
    sent = [_sent_cursor(case, b) for b in _sent_bodies(rec)]
    assert sent == [None, TOKEN_1, TOKEN_2]


@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_iterator_never_loops_on_a_repeated_token(case: ListCase) -> None:
    # A server that keeps answering the same token would otherwise be walked forever.
    rec = Recorder({case.rpc: lambda _body: _page(case, 1, TOKEN_1)})
    with pytest.raises(TranscodelyError, match="cursor"):
        for i, _ in enumerate(case.call(client(rec)).auto_paging_iter()):
            assert i < 10, "auto_paging_iter kept fetching the same page"
    assert len(rec.requests) == 2


@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_iterator_never_loops_on_a_token_cycle(case: ListCase) -> None:
    answers = [_page(case, 1, TOKEN_1), _page(case, 1, TOKEN_2)]
    rec = Recorder({case.rpc: lambda _body: answers[(len(rec.requests) - 1) % 2]})
    with pytest.raises(TranscodelyError, match="cursor"):
        for i, _ in enumerate(case.call(client(rec)).auto_paging_iter()):
            assert i < 10, "auto_paging_iter kept cycling"
    assert len(rec.requests) == 3


@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_a_starting_cursor_seeds_the_first_request(case: ListCase) -> None:
    rec = Recorder({case.rpc: [_page(case, 1, TOKEN_2), _page(case, 1, None)]})
    items = list(case.call(client(rec), cursor=TOKEN_1).auto_paging_iter())
    assert len(items) == 2
    assert [_sent_cursor(case, b) for b in _sent_bodies(rec)] == [TOKEN_1, TOKEN_2]


@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_filters_are_resent_on_every_page(case: ListCase) -> None:
    # The API binds a cursor to the filters it was minted for; every page must
    # repeat the first page's request apart from the cursor.
    rec = Recorder({case.rpc: [_page(case, 1, TOKEN_1), _page(case, 1, None)]})
    list(case.call(client(rec)).auto_paging_iter())
    first, second = (_without_position(b) for b in _sent_bodies(rec))
    assert first == second


def _without_position(body: dict[str, Any]) -> Any:
    """The request minus its cursor/offset and the zero values the codec prints."""
    body = dict(body)
    body.pop("page_token", None)
    if isinstance(body.get("pagination"), dict):
        body["pagination"] = {
            k: v for k, v in body["pagination"].items() if k not in ("cursor", "offset")
        }
    return _drop_zero(body)


def _drop_zero(value: Any) -> Any:
    if isinstance(value, dict):
        out = {k: _drop_zero(v) for k, v in value.items()}
        return {k: v for k, v in out.items() if v not in ("", 0, [], {}, None)}
    return value


def test_playback_signing_keys_list_is_one_request() -> None:
    rec = Recorder({"List": {"keys": [{}, {}]}})
    assert len(list(client(rec).playback_signing_keys.list().auto_paging_iter())) == 2
    assert len(rec.requests) == 1


# ---------------------------------------------------------------------------
# page_size defaults (ListVideosRequest.page_size validates gte: 1)
# ---------------------------------------------------------------------------


def test_videos_list_without_arguments_sends_page_size_20() -> None:
    rec = Recorder({"List": {"videos": []}})
    list(client(rec).videos.list())
    assert _sent_bodies(rec)[0]["page_size"] == 20


def test_videos_list_keeps_an_explicit_page_size() -> None:
    rec = Recorder({"List": {"videos": []}})
    list(client(rec).videos.list(page_size=5))
    assert _sent_bodies(rec)[0]["page_size"] == 5


def test_videos_list_sends_app_id_and_status() -> None:
    rec = Recorder({"List": {"videos": []}})
    list(client(rec).videos.list(app_id="app_a1b2c3d4e5", status="ready"))
    body = _sent_bodies(rec)[0]
    assert body["app_id"] == "app_a1b2c3d4e5"
    assert body["status"] == "ready"


# ---------------------------------------------------------------------------
# Filters the request messages carry
# ---------------------------------------------------------------------------


def _first_body(call: Callable[[Transcodely], Page[Any]], rpc: str, field: str) -> dict[str, Any]:
    rec = Recorder({rpc: {field: []}})
    list(call(client(rec)))
    return rec.body(0)


def test_jobs_list_sends_every_filter() -> None:
    after = datetime(2026, 12, 1, tzinfo=timezone.utc)
    before = datetime(2026, 12, 4, 12, 30, tzinfo=timezone.utc)
    body = _first_body(
        lambda c: c.jobs.list(
            statuses=["failed", "canceled"],
            metadata={"batch": "2026-12"},
            app_id="app_a1b2c3d4e5",
            created_after=after,
            created_before=before,
            limit=50,
        ),
        "List",
        "jobs",
    )
    assert body["statuses"] == ["failed", "canceled"]
    assert body["metadata"] == {"batch": "2026-12"}
    assert body["app_id"] == "app_a1b2c3d4e5"
    assert body["created_after"] == "2026-12-01T00:00:00Z"
    assert body["created_before"] == "2026-12-04T12:30:00Z"
    assert body["pagination"]["limit"] == 50


def test_jobs_list_offset_is_sent_only_without_a_cursor() -> None:
    rec = Recorder({"List": [{"jobs": [{}], "pagination": {"next_cursor": TOKEN_1}}, {"jobs": []}]})
    list(client(rec).jobs.list(offset=40).auto_paging_iter())
    first, second = _sent_bodies(rec)
    assert first["pagination"].get("offset") == 40
    assert not first["pagination"].get("cursor")
    assert not second["pagination"].get("offset")
    assert second["pagination"]["cursor"] == TOKEN_1


def test_jobs_list_accepts_a_bare_job_id_as_cursor() -> None:
    body = _first_body(lambda c: c.jobs.list(cursor="job_a1b2c3d4e5f6"), "List", "jobs")
    assert body["pagination"]["cursor"] == "job_a1b2c3d4e5f6"


def test_api_keys_list_sends_filters() -> None:
    body = _first_body(
        lambda c: c.api_keys.list(include_revoked=True, app_id="app_a1b2c3d4e5"),
        "List",
        "api_keys",
    )
    assert body["include_revoked"] is True
    assert body["app_id"] == "app_a1b2c3d4e5"


def test_organizations_list_sends_include_inactive() -> None:
    body = _first_body(
        lambda c: c.organizations.list(include_inactive=True), "List", "organizations"
    )
    assert body["include_inactive"] is True


def test_origins_list_sends_filters() -> None:
    body = _first_body(
        lambda c: c.origins.list(
            provider="s3",
            status="active",
            permission="read",
            include_archived=True,
            app_id="app_a1b2c3d4e5",
        ),
        "List",
        "origins",
    )
    assert body["provider"] == "s3"
    assert body["status"] == "active"
    assert body["permission"] == "read"
    assert body["include_archived"] is True
    assert body["app_id"] == "app_a1b2c3d4e5"


def test_presets_list_sends_filters() -> None:
    body = _first_body(
        lambda c: c.presets.list(
            include_system=False,
            content_type="film",
            quality_tier="premium",
            video_codec="h265",
            delivery_format="hls",
            app_id="app_a1b2c3d4e5",
        ),
        "List",
        "presets",
    )
    assert body["include_system"] is False
    assert body["content_type"] == "film"
    assert body["quality_tier"] == "premium"
    assert body["video_codec"] == "h265"
    assert body["delivery_format"] == "hls"
    assert body["app_id"] == "app_a1b2c3d4e5"


def test_events_list_sends_object_id() -> None:
    body = _first_body(
        lambda c: c.events.list(object_id="job_a1b2c3d4e5f6"), "ListEvents", "events"
    )
    assert body["object_id"] == "job_a1b2c3d4e5f6"


def test_webhook_endpoints_list_sends_include_health() -> None:
    body = _first_body(
        lambda c: c.webhook_endpoints.list(include_health=True), "ListWebhookEndpoints", "endpoints"
    )
    assert body["include_health"] is True
