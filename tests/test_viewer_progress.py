"""Viewer progress on ``client.videos``: get, list, delete, summary, export.

Plus the ``video.viewer.completed`` webhook payload and the retry behaviour of
``progress_export_rate_limited``.
"""

from __future__ import annotations

import inspect
from datetime import datetime, timezone
from typing import Any

import pytest
from google.protobuf.descriptor_pool import Default as default_pool

from tests._wire import Recorder, client, error
from transcodely import (
    NotFoundError,
    RateLimitError,
    ViewerProgress,
    construct_event,
    types,
)
from transcodely._transport import transport as transport_mod
from transcodely.resources.videos import Videos
from transcodely.v1 import viewer_progress_pb2, viewer_progress_report_pb2
from transcodely.webhooks.types import decoder_for_type

_SVC = "/transcodely.v1.VideoService/"

_PROGRESS: dict[str, Any] = {
    "id": "vpg_a1b2c3d4e5f6g7",
    "object": "viewer_progress",
    "app_id": "app_k1l2m3n4o5",
    "video_id": "vid_a1b2c3d4e5f6g7",
    "viewer_id": "user_8841",
    "position_seconds": 412.5,
    "played_seconds": 540,
    "duration_seconds": 613.0,
    "percent_played": 0.88,
    "complete_threshold": 0.9,
    "completed": False,
    "created_at": "2026-11-28T10:00:00Z",
    "updated_at": "2026-11-28T10:05:00Z",
}

_EXPORT: dict[str, Any] = {
    "id": "pex_a1b2c3d4e5f6g7",
    "object": "progress_export",
    "app_id": "app_k1l2m3n4o5",
    "status": "pending",
    "tag": "course-101",
    "created_at": "2026-11-28T10:00:00Z",
}


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(transport_mod.time, "sleep", lambda _s: None)


def test_get_viewer_progress_returns_the_record_with_played_fields() -> None:
    rec = Recorder({"GetViewerProgress": {"progress": _PROGRESS}})
    p = client(rec).videos.get_viewer_progress(video_id="vid_a1b2c3d4e5f6g7", viewer_id="user_8841")

    assert rec.path() == _SVC + "GetViewerProgress"
    assert rec.body() == {"video_id": "vid_a1b2c3d4e5f6g7", "viewer_id": "user_8841"}
    assert isinstance(p, ViewerProgress)
    assert p.played_seconds == 540
    assert p.percent_played == pytest.approx(0.88)
    assert p.complete_threshold == pytest.approx(0.9)
    assert p.completed is False
    assert not p.HasField("completed_at")


def test_get_viewer_progress_not_found_carries_the_code() -> None:
    rec = Recorder(
        {
            "GetViewerProgress": error(
                404, "not_found", "nothing recorded", "viewer_progress_not_found"
            )
        }
    )
    with pytest.raises(NotFoundError) as info:
        client(rec).videos.get_viewer_progress(video_id="vid_a1b2c3d4e5f6g7", viewer_id="u")
    assert info.value.code == "viewer_progress_not_found"


def test_list_viewer_progress_sends_filters_and_auto_pages() -> None:
    second = {**_PROGRESS, "id": "vpg_second00000000"}
    rec = Recorder(
        {
            "ListViewerProgress": [
                {"progress": [_PROGRESS], "next_page_token": "tok_2"},
                {"progress": [second]},
            ]
        }
    )
    page = client(rec).videos.list_viewer_progress(
        tag="course-101",
        completed=False,
        updated_after=datetime(2026, 11, 1, tzinfo=timezone.utc),
        page_size=1,
        app_id="app_k1l2m3n4o5",
    )
    ids = [p.id for p in page.auto_paging_iter()]

    assert ids == ["vpg_a1b2c3d4e5f6g7", "vpg_second00000000"]
    assert len(rec.requests) == 2
    first = rec.body(0)
    assert first == {
        "tag": "course-101",
        "completed": False,
        "updated_after": "2026-11-01T00:00:00Z",
        "page_size": 1,
        "app_id": "app_k1l2m3n4o5",
    }
    assert rec.body(1)["page_token"] == "tok_2"
    assert "page_token" not in first


def test_list_viewer_progress_by_viewer() -> None:
    rec = Recorder({"ListViewerProgress": {"progress": [_PROGRESS]}})
    page = client(rec).videos.list_viewer_progress(viewer_id="user_8841")
    assert [p.viewer_id for p in page] == ["user_8841"]
    assert rec.body() == {"viewer_id": "user_8841"}
    assert page.next_cursor is None


def test_delete_viewer_data_returns_the_count_and_is_keyed() -> None:
    rec = Recorder({"DeleteViewerData": {"deleted_count": 7}})
    res = client(rec).videos.delete_viewer_data(viewer_id="user_8841")
    assert rec.path() == _SVC + "DeleteViewerData"
    assert rec.body() == {"viewer_id": "user_8841"}
    assert rec.requests[0].headers.get("idempotency-key")
    assert isinstance(res, viewer_progress_pb2.DeleteViewerDataResponse)
    assert res.deleted_count == 7


def test_summarize_viewer_progress_returns_the_summary() -> None:
    rec = Recorder(
        {
            "SummarizeViewerProgress": {
                "summary": {
                    "object": "viewer_progress_summary",
                    "video_count": 2,
                    "viewer_count": 3,
                    "viewers_completed_all": 1,
                    "videos": [
                        {
                            "video_id": "vid_a",
                            "title": "Intro",
                            "viewers": 3,
                            "completed": 2,
                            "average_percent_played": 0.75,
                        },
                        {"video_id": "vid_b", "viewers": 0, "completed": 0},
                    ],
                }
            }
        }
    )
    s = client(rec).videos.summarize_viewer_progress(video_ids=["vid_a", "vid_b"])
    assert rec.path() == _SVC + "SummarizeViewerProgress"
    assert rec.body() == {"video_ids": ["vid_a", "vid_b"]}
    assert "idempotency-key" not in rec.requests[0].headers
    assert isinstance(s, viewer_progress_report_pb2.ViewerProgressSummary)
    assert s.viewers_completed_all == 1
    assert s.videos[0].average_percent_played == pytest.approx(0.75)
    assert not s.videos[1].HasField("average_percent_played")


def test_create_progress_export_returns_the_pending_export() -> None:
    rec = Recorder({"CreateProgressExport": {"export": _EXPORT}})
    ex = client(rec).videos.create_progress_export(
        tag="course-101", updated_after="2026-11-01T00:00:00Z"
    )
    assert rec.path() == _SVC + "CreateProgressExport"
    assert rec.body() == {"tag": "course-101", "updated_after": "2026-11-01T00:00:00Z"}
    assert rec.requests[0].headers.get("idempotency-key")
    assert ex.status == viewer_progress_report_pb2.PROGRESS_EXPORT_STATUS_PENDING
    assert ex.id == "pex_a1b2c3d4e5f6g7"


def test_get_progress_export_returns_the_ready_export() -> None:
    ready = {
        **_EXPORT,
        "status": "ready",
        "row_count": 42,
        "download_url": "https://files.example/x.csv?sig=abc",
    }
    rec = Recorder({"GetProgressExport": {"export": ready}})
    ex = client(rec).videos.get_progress_export("pex_a1b2c3d4e5f6g7")
    assert rec.body() == {"id": "pex_a1b2c3d4e5f6g7"}
    assert ex.status == viewer_progress_report_pb2.PROGRESS_EXPORT_STATUS_READY
    assert ex.row_count == 42
    assert ex.download_url.startswith("https://")


def test_progress_export_rate_limited_is_retried_as_a_rate_limit() -> None:
    # The API answers it with HTTP 429 (resource_exhausted). Its code contains
    # "rate_limit", so the train-1 retry rule treats it as a rate limit and
    # retries it with the same Idempotency-Key, then surfaces RateLimitError.
    refusal = error(
        429, "resource_exhausted", "at most 5 progress exports", "progress_export_rate_limited"
    )
    rec = Recorder({"CreateProgressExport": [refusal, refusal, refusal, refusal]})
    with pytest.raises(RateLimitError) as info:
        client(rec, max_retries=3).videos.create_progress_export(video_id="vid_a1b2c3d4e5f6g7")
    assert info.value.code == "progress_export_rate_limited"
    assert len(rec.requests) == 4
    keys = {r.headers.get("idempotency-key") for r in rec.requests}
    assert len(keys) == 1 and None not in keys


def test_progress_export_not_found_carries_the_code() -> None:
    rec = Recorder(
        {"GetProgressExport": error(404, "not_found", "no export", "progress_export_not_found")}
    )
    with pytest.raises(NotFoundError) as info:
        client(rec).videos.get_progress_export("pex_missing")
    assert info.value.code == "progress_export_not_found"


# ---- Facade -------------------------------------------------------------------


def test_videos_facade_covers_every_rpc() -> None:
    svc = default_pool().FindServiceByName("transcodely.v1.VideoService")
    expected = {
        "".join("_" + c.lower() if c.isupper() and i else c.lower() for i, c in enumerate(m.name))
        for m in svc.methods
    }
    actual = {n for n in vars(Videos) if not n.startswith("_")}
    missing = expected - actual
    assert missing == set()
    for name in (
        "create_playback_token",
        "get_viewer_progress",
        "list_viewer_progress",
        "delete_viewer_data",
        "summarize_viewer_progress",
        "create_progress_export",
        "get_progress_export",
    ):
        assert name in actual, name


def test_get_progress_export_takes_id_and_opts() -> None:
    params = list(inspect.signature(Videos.get_progress_export).parameters)
    assert params == ["self", "id", "opts"]


def test_no_public_name_says_watched() -> None:
    import transcodely
    from transcodely.resources import videos

    for name in dir(Videos) + list(types.__all__) + list(transcodely.__all__):
        assert "watched" not in name.lower(), name
    assert "watched" not in (inspect.getsource(videos)).lower()


@pytest.mark.parametrize("module", [viewer_progress_pb2, viewer_progress_report_pb2])
def test_every_viewer_progress_type_is_re_exported(module: Any) -> None:
    desc = module.DESCRIPTOR
    names = list(desc.message_types_by_name) + list(desc.enum_types_by_name)
    assert names
    for name in names:
        assert name in types.__all__, name
        assert getattr(types, name) is getattr(module, name), name


# ---- Webhook ------------------------------------------------------------------


def test_viewer_completed_event_decodes_the_viewer_progress() -> None:
    decode = decoder_for_type("video.viewer.completed")
    assert decode is not None
    done = {**_PROGRESS, "completed": True, "completed_at": "2026-12-01T10:12:44Z"}
    p = decode(done)
    assert isinstance(p, ViewerProgress)
    assert p.completed is True
    assert p.played_seconds == 540
    assert p.HasField("completed_at")


def test_viewer_completed_event_through_construct_event() -> None:
    import hashlib
    import hmac
    import json
    import time

    body = json.dumps(
        {
            "id": "evt_a1b2c3d4e5f6g7h8",
            "object": "event",
            "api_version": "2026-05-23",
            "created": "2026-12-01T10:12:45Z",
            "type": "video.viewer.completed",
            "data": {**_PROGRESS, "completed": True, "percent_played": 0.902},
            "pending_webhooks": 1,
            "request": {"id": None, "idempotency_key": None},
        }
    ).encode()
    secret = "whsec_test"
    ts = int(time.time())
    sig = hmac.new(secret.encode(), f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    event = construct_event(body, f"t={ts},v1={sig}", secret)
    assert event.type == "video.viewer.completed"
    assert isinstance(event.data, ViewerProgress)
    assert event.data.viewer_id == "user_8841"
    assert event.data.percent_played == pytest.approx(0.902)
