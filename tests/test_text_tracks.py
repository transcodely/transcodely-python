"""Tests for the uploaded caption file surface on ``client.videos``.

``create_text_track``, ``complete_text_track_upload`` and ``delete_text_track``
wrap the three VideoService RPCs of the same names. Checked at the wire: the
request path, the snake_case body (including the ``source`` oneof), the
lowercase ``status`` on the returned track, and which part of each response the
method returns.
"""

from __future__ import annotations

import json
from typing import Any

import httpx

from transcodely import Transcodely, types
from transcodely.v1 import video_pb2, video_text_track_pb2

_SVC = "/transcodely.v1.VideoService/"

_TRACK = {
    "id": "trk_a1b2c3d4e5f6g7",
    "language": "eng",
    "kind": "subtitles",
    "label": "English",
    "format": "vtt",
    "auto_generated": False,
    "in_manifest": False,
    "uploaded": True,
}


def _without_zero_values(value: Any) -> Any:
    # The codec prints fields without presence ("app_id": ""); drop them.
    if isinstance(value, dict):
        return {k: _without_zero_values(v) for k, v in value.items() if v not in ("", [])}
    return value


def _call(rpc_answer: dict[str, Any]) -> tuple[Transcodely, list[httpx.Request]]:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=rpc_answer)

    client = Transcodely(
        api_key="ak_test",
        base_url="https://example.invalid",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    return client, seen


def _body(req: httpx.Request) -> dict[str, Any]:
    out: dict[str, Any] = _without_zero_values(json.loads(req.content))
    return out


def test_create_text_track_by_url_returns_the_ready_track() -> None:
    client, seen = _call({"text_track": {**_TRACK, "status": "ready"}})
    res = client.videos.create_text_track(
        video_id="vid_a1b2c3d4e5f6g7",
        language="en",
        label="English",
        source={"url": "https://cdn.example.com/captions.en.vtt"},
    )

    assert seen[0].url.path == _SVC + "CreateTextTrack"
    assert _body(seen[0]) == {
        "video_id": "vid_a1b2c3d4e5f6g7",
        "language": "en",
        "label": "English",
        "replace": False,
        "source": {"url": "https://cdn.example.com/captions.en.vtt"},
    }
    assert seen[0].headers.get("idempotency-key")
    # The whole response comes back: upload_url rides on it for source.upload.
    assert isinstance(res, video_pb2.CreateTextTrackResponse)
    assert res.text_track.status == video_text_track_pb2.VIDEO_TEXT_TRACK_STATUS_READY
    assert res.text_track.uploaded is True
    assert not res.HasField("upload_url")


def test_create_text_track_for_upload_surfaces_the_upload_url() -> None:
    client, seen = _call(
        {
            "text_track": {**_TRACK, "status": "processing"},
            "upload_url": "https://storage.example.com/put?sig=abc",
            "upload_url_expires_at": "2026-11-28T11:00:00Z",
        }
    )
    res = client.videos.create_text_track(
        video_id="vid_a1b2c3d4e5f6g7",
        language="pt-BR",
        kind="captions",
        replace=True,
        source={"upload": {"size_bytes": 20480}},
    )

    assert _body(seen[0]) == {
        "video_id": "vid_a1b2c3d4e5f6g7",
        "language": "pt-BR",
        "kind": "captions",
        "replace": True,
        # int64 travels as a JSON string, as protojson requires.
        "source": {"upload": {"size_bytes": "20480"}},
    }
    assert res.text_track.status == video_text_track_pb2.VIDEO_TEXT_TRACK_STATUS_PROCESSING
    assert res.upload_url == "https://storage.example.com/put?sig=abc"
    assert res.HasField("upload_url_expires_at")


def test_complete_text_track_upload_returns_the_track() -> None:
    client, seen = _call({"text_track": {**_TRACK, "status": "ready"}})
    track = client.videos.complete_text_track_upload(
        video_id="vid_a1b2c3d4e5f6g7", text_track_id="trk_a1b2c3d4e5f6g7"
    )

    assert seen[0].url.path == _SVC + "CompleteTextTrackUpload"
    assert _body(seen[0]) == {
        "video_id": "vid_a1b2c3d4e5f6g7",
        "text_track_id": "trk_a1b2c3d4e5f6g7",
    }
    assert isinstance(track, video_pb2.VideoTextTrack)
    assert track.id == "trk_a1b2c3d4e5f6g7"
    assert track.status == video_text_track_pb2.VIDEO_TEXT_TRACK_STATUS_READY


def test_failed_track_carries_its_failure_message() -> None:
    client, _ = _call(
        {
            "text_track": {
                **_TRACK,
                "status": "failed",
                "failure_message": "Cue 12 ends before it starts (line 48).",
            }
        }
    )
    track = client.videos.complete_text_track_upload(
        video_id="vid_a1b2c3d4e5f6g7", text_track_id="trk_a1b2c3d4e5f6g7"
    )
    assert track.status == video_text_track_pb2.VIDEO_TEXT_TRACK_STATUS_FAILED
    assert track.failure_message == "Cue 12 ends before it starts (line 48)."


def test_delete_text_track_returns_the_video() -> None:
    client, seen = _call({"video": {"id": "vid_a1b2c3d4e5f6g7", "text_tracks": []}})
    video = client.videos.delete_text_track(
        video_id="vid_a1b2c3d4e5f6g7",
        text_track_id="trk_a1b2c3d4e5f6g7",
        app_id="app_k1l2m3n4o5",
    )

    assert seen[0].url.path == _SVC + "DeleteTextTrack"
    assert _body(seen[0]) == {
        "video_id": "vid_a1b2c3d4e5f6g7",
        "text_track_id": "trk_a1b2c3d4e5f6g7",
        "app_id": "app_k1l2m3n4o5",
    }
    assert seen[0].headers.get("idempotency-key")
    assert isinstance(video, video_pb2.Video)
    assert video.id == "vid_a1b2c3d4e5f6g7"


def test_text_track_types_are_re_exported() -> None:
    desc = video_text_track_pb2.DESCRIPTOR
    names = list(desc.message_types_by_name) + list(desc.enum_types_by_name)
    assert set(names) == {
        "VideoTextTrackStatus",
        "TextTrackSource",
        "TextTrackUploadSource",
        "CreateTextTrackRequest",
        "CompleteTextTrackUploadRequest",
        "DeleteTextTrackRequest",
    }
    for name in names:
        assert name in types.__all__, name
        assert getattr(types, name) is getattr(video_text_track_pb2, name), name
    for name in (
        "CreateTextTrackResponse",
        "CompleteTextTrackUploadResponse",
        "DeleteTextTrackResponse",
    ):
        assert name in types.__all__, name
        assert getattr(types, name) is getattr(video_pb2, name), name

    import transcodely

    assert transcodely.VideoTextTrackStatus is video_text_track_pb2.VideoTextTrackStatus
