"""``videos.get_multipart_upload``: read an open upload to resume it."""

from __future__ import annotations

import json

import pytest

from tests._wire import Recorder, client, error
from transcodely import NotFoundError
from transcodely.types import GetMultipartUploadResponse, UploadedPart

VIDEO_ID = "vid_a1b2c3d4e5f6g7"


def test_returns_the_parts_the_bucket_holds_and_sends_only_the_id() -> None:
    rec = Recorder(
        {
            "GetMultipartUpload": {
                "upload_id": "mpu_1",
                "total_parts": 3,
                "size_bytes": "20971520",
                "uploaded_parts": [{"part_number": 1, "etag": '"abc"', "size_bytes": "8388608"}],
            }
        }
    )
    upload = client(rec).videos.get_multipart_upload(id=VIDEO_ID)
    assert isinstance(upload, GetMultipartUploadResponse)
    assert (upload.upload_id, upload.total_parts, upload.size_bytes) == ("mpu_1", 3, 20971520)
    # The quotes belong to the ETag: completion needs it unchanged.
    assert list(upload.uploaded_parts) == [
        UploadedPart(part_number=1, etag='"abc"', size_bytes=8388608)
    ]
    assert rec.path() == "/transcodely.v1.VideoService/GetMultipartUpload"
    # An unset upload_id is left out: the API refuses an empty one.
    assert json.loads(rec.requests[0].content) == {"id": VIDEO_ID}
    assert "idempotency-key" not in rec.requests[0].headers


def test_an_upload_that_is_not_open_raises_not_found() -> None:
    rec = Recorder(
        {
            "GetMultipartUpload": error(
                404, "not_found", "no open upload", "multipart_upload_not_found"
            )
        }
    )
    with pytest.raises(NotFoundError):
        client(rec).videos.get_multipart_upload(id=VIDEO_ID, upload_id="mpu_1")
    assert rec.body()["upload_id"] == "mpu_1"
