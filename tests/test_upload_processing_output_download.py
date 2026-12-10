"""Upload without processing, output download links and video expiry.

Pins ``processing`` as a lowercase enum and ``expires_at`` / ``clear_expires_at``
as snake_case on the wire, the ``uploaded`` video status, and
``jobs.get_output_download_url`` with its four refusal codes.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import pytest

from tests._wire import Recorder, client, error
from transcodely import PreconditionError, types
from transcodely._codec.json_codec import deserialize, serialize
from transcodely.resources._helpers import fill_from_dict
from transcodely.v1 import job_pb2, video_pb2

_JOBS = "/transcodely.v1.JobService/"

_UPLOAD_REQUESTS: list[tuple[Any, dict[str, Any]]] = [
    (video_pb2.CreateUploadRequest, {"filename": "clip.mp4"}),
    (video_pb2.CreateMultipartUploadRequest, {"filename": "big.mp4"}),
]


@pytest.mark.parametrize(("cls", "base"), _UPLOAD_REQUESTS)
@pytest.mark.parametrize("value", ["none", types.UploadProcessing.Value("UPLOAD_PROCESSING_NONE")])
def test_processing_serializes_as_lowercase_enum(
    cls: Any, base: dict[str, Any], value: Any
) -> None:
    req = fill_from_dict(cls(), {**base, "processing": value})
    assert req.processing == video_pb2.UPLOAD_PROCESSING_NONE
    obj = json.loads(serialize(req).decode())
    assert obj["processing"] == "none"


@pytest.mark.parametrize(
    ("cls", "base"),
    [*_UPLOAD_REQUESTS, (video_pb2.CreateFromUrlRequest, {"url": "https://example.com/a.mp4"})],
)
@pytest.mark.parametrize(
    "value",
    ["2027-01-01T00:00:00Z", datetime(2027, 1, 1, tzinfo=timezone.utc), datetime(2027, 1, 1)],
)
def test_expires_at_serializes_snake_case(cls: Any, base: dict[str, Any], value: Any) -> None:
    req = fill_from_dict(cls(), {**base, "expires_at": value})
    obj = json.loads(serialize(req).decode())
    assert obj["expires_at"] == "2027-01-01T00:00:00Z"
    assert "expiresAt" not in obj


def test_update_clear_expires_at_on_the_wire() -> None:
    rec = Recorder({"Update": {"video": {"id": "vid_a1b2c3d4e5f6g7", "status": "ready"}}})
    client(rec).videos.update(id="vid_a1b2c3d4e5f6g7", clear_expires_at=True)
    body = rec.body()
    assert body["clear_expires_at"] is True
    assert "expires_at" not in body


def test_uploaded_status_and_expiry_decode() -> None:
    payload = b'{"video":{"id":"vid_abc","status":"uploaded","expires_at":"2027-01-01T00:00:00Z"}}'
    resp = deserialize(payload, video_pb2.GetVideoResponse())
    assert resp.video.status == "uploaded"
    got = resp.video.expires_at.ToDatetime(tzinfo=timezone.utc)
    assert got == datetime(2027, 1, 1, tzinfo=timezone.utc)
    assert types.VideoStatus.Name(7) == "VIDEO_STATUS_UPLOADED"


def test_get_output_download_url_returns_the_whole_response() -> None:
    rec = Recorder(
        {
            "GetOutputDownloadUrl": {
                "download_url": "https://files.example/out.mp4?sig=abc",
                "expires_at": "2026-12-10T13:00:00Z",
                "size_bytes": "2048",
                "content_type": "video/mp4",
                "filename": "out.mp4",
            }
        }
    )
    res = client(rec).jobs.get_output_download_url("job_a1b2c3d4e5f6", "out_a1b2c3d4e5f6g7")
    assert rec.path() == _JOBS + "GetOutputDownloadUrl"
    assert rec.body() == {"job_id": "job_a1b2c3d4e5f6", "output_id": "out_a1b2c3d4e5f6g7"}
    assert "idempotency-key" not in rec.requests[0].headers
    assert isinstance(res, job_pb2.GetOutputDownloadUrlResponse)
    assert isinstance(res, types.GetOutputDownloadUrlResponse)
    assert res.download_url.startswith("https://")
    assert res.expires_at.ToDatetime(tzinfo=timezone.utc) == datetime(
        2026, 12, 10, 13, 0, tzinfo=timezone.utc
    )
    assert res.size_bytes == 2048
    assert res.content_type == "video/mp4"
    assert res.filename == "out.mp4"


@pytest.mark.parametrize(
    "code",
    ["output_not_completed", "output_not_single_file", "output_not_managed", "output_deleted"],
)
def test_get_output_download_url_refusals_are_preconditions(code: str) -> None:
    rec = Recorder(
        {"GetOutputDownloadUrl": error(400, "failed_precondition", "cannot download", code)}
    )
    with pytest.raises(PreconditionError) as info:
        client(rec).jobs.get_output_download_url("job_a1b2c3d4e5f6", "out_a1b2c3d4e5f6g7")
    assert info.value.code == code
