"""Video library surface: list filters and order, source download links,
app-wide playback series, jobs of a video, and the smaller additive fields
(rendition quality tier, CORS clear flag, billing checkout availability).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pytest

from tests._wire import Recorder, client, error
from transcodely import NotFoundError, PreconditionError, types
from transcodely.v1 import app_pb2, billing_pb2, video_pb2

_VIDEOS = "/transcodely.v1.VideoService/"

_VIDEO: dict[str, Any] = {
    "id": "vid_a1b2c3d4e5f6g7",
    "app_id": "app_k1l2m3n4o5",
    "status": "ready",
    "title": "Course Intro",
}


# ---- videos.list -------------------------------------------------------------


def test_list_sends_query_tags_visibility_and_order_as_wire_values() -> None:
    rec = Recorder({"List": {"videos": [_VIDEO]}})
    page = client(rec).videos.list(
        query="intro",
        tags=["course-101", "INTRO-2"],
        visibility="private",
        order_by="title_asc",
    )
    assert [v.id for v in page] == ["vid_a1b2c3d4e5f6g7"]
    assert rec.path() == _VIDEOS + "List"
    assert rec.body() == {
        "page_size": 20,
        "query": "intro",
        "tags": ["course-101", "INTRO-2"],
        "visibility": "private",
        "order_by": "title_asc",
    }


def test_list_order_by_accepts_the_enum_value() -> None:
    rec = Recorder({"List": {"videos": []}})
    list(client(rec).videos.list(order_by=video_pb2.VIDEO_LIST_ORDER_SIZE_DESC))
    assert rec.body()["order_by"] == "size_desc"


def test_list_rejects_an_unknown_order_before_sending() -> None:
    rec = Recorder({"List": {"videos": []}})
    with pytest.raises(ValueError):
        client(rec).videos.list(order_by="loudest_first")
    assert rec.requests == []


def test_list_without_filters_sends_none_of_them() -> None:
    rec = Recorder({"List": {"videos": []}})
    list(client(rec).videos.list())
    body = rec.body()
    for key in ("query", "tags", "visibility"):
        assert key not in body
    assert body.get("order_by") in (None, "unspecified")


def test_list_keeps_filters_and_order_on_every_page() -> None:
    second = {**_VIDEO, "id": "vid_second0000000"}
    rec = Recorder(
        {
            "List": [
                {"videos": [_VIDEO], "next_page_token": "tok_2"},
                {"videos": [second]},
            ]
        }
    )
    page = client(rec).videos.list(
        page_size=1, query="intro", tags=["a"], visibility="public", order_by="duration_desc"
    )
    ids = [v.id for v in page.auto_paging_iter()]
    assert ids == ["vid_a1b2c3d4e5f6g7", "vid_second0000000"]
    first, nxt = rec.body(0), rec.body(1)
    assert "page_token" not in first
    assert nxt.pop("page_token") == "tok_2"
    assert nxt == first


def test_rendition_quality_tier_is_decoded() -> None:
    video = {
        **_VIDEO,
        "renditions": [
            {"id": "ren_a", "quality_tier": "premium", "height": 1080},
            {"id": "ren_b", "height": 720},
        ],
    }
    rec = Recorder({"Get": {"video": video}})
    v = client(rec).videos.get("vid_a1b2c3d4e5f6g7")
    assert v.renditions[0].quality_tier == "premium"
    assert not v.renditions[1].HasField("quality_tier")


def test_video_list_order_is_re_exported() -> None:
    assert types.VideoListOrder is video_pb2.VideoListOrder
    for name in (
        "GetSourceDownloadUrlRequest",
        "GetSourceDownloadUrlResponse",
        "GetPlaybackSeriesRequest",
        "GetPlaybackSeriesResponse",
        "VideoListOrder",
    ):
        assert name in types.__all__, name
        assert getattr(types, name) is getattr(video_pb2, name), name


# ---- videos.get_source_download_url -----------------------------------------


def test_get_source_download_url_returns_the_whole_response() -> None:
    rec = Recorder(
        {
            "GetSourceDownloadUrl": {
                "download_url": "https://files.example/source.mp4?sig=abc",
                "expires_at": "2026-12-04T13:00:00Z",
                "size_bytes": "73400320",
                "content_type": "video/mp4",
            }
        }
    )
    res = client(rec).videos.get_source_download_url("vid_a1b2c3d4e5f6g7")
    assert rec.path() == _VIDEOS + "GetSourceDownloadUrl"
    assert rec.body() == {"video_id": "vid_a1b2c3d4e5f6g7"}
    assert "idempotency-key" not in rec.requests[0].headers
    assert isinstance(res, video_pb2.GetSourceDownloadUrlResponse)
    assert res.download_url.startswith("https://")
    assert res.expires_at.ToDatetime(tzinfo=timezone.utc) == datetime(
        2026, 12, 4, 13, 0, tzinfo=timezone.utc
    )
    assert res.size_bytes == 73400320
    assert res.content_type == "video/mp4"


def test_get_source_download_url_without_stored_source_is_a_precondition() -> None:
    rec = Recorder(
        {
            "GetSourceDownloadUrl": error(
                400, "failed_precondition", "the source was deleted by retention"
            )
        }
    )
    with pytest.raises(PreconditionError):
        client(rec).videos.get_source_download_url("vid_a1b2c3d4e5f6g7")


def test_get_source_download_url_of_another_app_is_not_found() -> None:
    rec = Recorder({"GetSourceDownloadUrl": error(404, "not_found", "video not found")})
    with pytest.raises(NotFoundError):
        client(rec).videos.get_source_download_url("vid_other00000000")


# ---- videos.get_playback_series ---------------------------------------------


def test_get_playback_series_sends_the_window_and_returns_the_series() -> None:
    rec = Recorder(
        {
            "GetPlaybackSeries": {
                "daily": [
                    {"date": "2026-11-01", "plays": 0},
                    {"date": "2026-11-02", "plays": 12, "unique_viewers": 5},
                ],
                "totals": {"plays": 12, "unique_viewers": 5},
                "start_date": "2026-11-01",
                "end_date": "2026-11-02",
            }
        }
    )
    res = client(rec).videos.get_playback_series(
        app_id="app_k1l2m3n4o5", start_date="2026-11-01", end_date="2026-11-02"
    )
    assert rec.path() == _VIDEOS + "GetPlaybackSeries"
    assert rec.body() == {
        "app_id": "app_k1l2m3n4o5",
        "start_date": "2026-11-01",
        "end_date": "2026-11-02",
    }
    assert isinstance(res, video_pb2.GetPlaybackSeriesResponse)
    assert [d.date for d in res.daily] == ["2026-11-01", "2026-11-02"]
    assert res.daily[1].plays == 12
    assert res.totals.unique_viewers == 5
    assert (res.start_date, res.end_date) == ("2026-11-01", "2026-11-02")


def test_get_playback_series_defaults_send_an_empty_request() -> None:
    rec = Recorder({"GetPlaybackSeries": {"start_date": "2026-11-05", "end_date": "2026-12-04"}})
    res = client(rec).videos.get_playback_series()
    assert rec.body() == {}
    assert res.end_date == "2026-12-04"


# ---- jobs.list(input_video_id=...) ------------------------------------------


def test_jobs_list_filters_by_input_video() -> None:
    rec = Recorder({"List": {"jobs": [{"id": "job_a1b2c3d4e5f6"}], "pagination": {}}})
    page = client(rec).jobs.list(input_video_id="vid_a1b2c3d4e5f6g7", status="completed")
    assert [j.id for j in page] == ["job_a1b2c3d4e5f6"]
    assert rec.path() == "/transcodely.v1.JobService/List"
    body = rec.body()
    assert body["input_video_id"] == "vid_a1b2c3d4e5f6g7"
    assert body["status"] == "completed"


def test_jobs_list_omits_input_video_by_default() -> None:
    rec = Recorder({"List": {"jobs": [], "pagination": {}}})
    list(client(rec).jobs.list())
    assert "input_video_id" not in rec.body()


# ---- apps.update_hosting_config(clear_cors_allowed_origins=True) ------------


def test_update_hosting_config_sends_the_cors_clear_flag() -> None:
    rec = Recorder({"UpdateHostingConfig": {"app": {"id": "app_k1l2m3n4o5"}}})
    res = client(rec).apps.update_hosting_config(
        id="app_k1l2m3n4o5", clear_cors_allowed_origins=True
    )
    assert rec.path() == "/transcodely.v1.AppService/UpdateHostingConfig"
    body = rec.body()
    assert body["id"] == "app_k1l2m3n4o5"
    assert body["clear_cors_allowed_origins"] is True
    assert body.get("clear_allowed_embed_domains") in (None, False)
    assert "hosting_config" not in body
    assert isinstance(res, app_pb2.UpdateHostingConfigResponse)


# ---- billing.retrieve_profile().checkout_available ---------------------------


@pytest.mark.parametrize("available", [True, False])
def test_billing_profile_reports_checkout_available(available: bool) -> None:
    rec = Recorder({"GetBillingProfile": {"profile": {"checkout_available": available}}})
    profile = client(rec).billing.retrieve_profile()
    assert isinstance(profile, billing_pb2.BillingProfile)
    assert profile.checkout_available is available
