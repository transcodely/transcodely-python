"""``put_file`` when every byte is stored but the completion call keeps failing."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from tests.test_uploads import VIDEO, FakeHosting, make_client
from transcodely import (
    APIConnectionError,
    APIError,
    RateLimitError,
    TranscodelyError,
    UploadError,
    UploadIncompleteError,
)
from transcodely.resources import uploads as uploads_mod
from transcodely.resources.uploads import MIN_PART_SIZE

PARTS = [{"part_number": 1, "etag": "etag-1"}, {"part_number": 2, "etag": "etag-2"}]


class Hosting(FakeHosting):
    """Fails the first ``failures`` completion calls, single or multipart."""

    def __init__(self, failures: int, failure: httpx.Response | None) -> None:
        super().__init__()
        self.failures = failures
        self.failure = failure

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        if method.startswith("Complete") and self.failures > 0:
            self.failures -= 1
            self.rpcs.append((method, json.loads(request.content)))
            if self.failure is None:
                raise httpx.ReadError("reset", request=request)
            return self.failure
        return super().__call__(request)

    def count(self, prefix: str) -> int:
        return sum(m.startswith(prefix) for m in self.methods())


def _refusal(status: int, code: str) -> httpx.Response:
    return httpx.Response(
        status,
        headers={"error-code": "upload_verification_failed", "x-request-id": "req_1"},
        json={"code": code, "message": "retry shortly"},
    )


@pytest.fixture(autouse=True)
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    slept: list[float] = []

    def backoff(_stop: Any, seconds: float) -> bool:
        slept.append(seconds)
        return False

    monkeypatch.setattr(uploads_mod, "_backoff", backoff)
    return slept


def _put(fake: Hosting, size: int, **kwargs: Any) -> Any:
    return make_client(fake).uploads.put_file(
        b"\0" * size, filename="x.mp4", part_size=MIN_PART_SIZE, **kwargs
    )


@pytest.mark.parametrize("size", [10, MIN_PART_SIZE + 1])
def test_a_temporary_failure_is_retried_until_it_completes(size: int, waits: list[float]) -> None:
    fake = Hosting(3, _refusal(503, "unavailable"))
    assert _put(fake, size).id == VIDEO["id"]
    assert fake.count("Complete") == 4
    assert fake.count("Abort") == 0
    assert len(waits) == 3


@pytest.mark.parametrize(
    ("failure", "kind"),
    [
        (_refusal(503, "unavailable"), APIError),
        (None, APIConnectionError),
        (httpx.Response(429, json={"code": "resource_exhausted"}), RateLimitError),
    ],
)
def test_a_finished_upload_is_kept_and_can_be_completed_later(
    failure: httpx.Response | None, kind: type[TranscodelyError]
) -> None:
    fake = Hosting(3, failure)
    c = make_client(fake)
    with pytest.raises(UploadIncompleteError) as info:
        c.uploads.put_file(
            b"\0" * (MIN_PART_SIZE + 1), filename="x.mp4", part_size=MIN_PART_SIZE, max_retries=2
        )
    err = info.value
    assert fake.count("Complete") == 3
    assert fake.count("Abort") == 0
    assert (err.video_id, err.upload_id, err.parts) == (VIDEO["id"], "mpu_1", PARTS)
    # Still the class (and details) the completion call failed with.
    assert isinstance(err, kind)
    assert isinstance(err, UploadError)
    assert type(err.__cause__) is kind
    assert err.http_status == err.__cause__.http_status  # type: ignore[union-attr]

    done = c.videos.complete_multipart_upload(
        id=err.video_id, upload_id=err.upload_id, parts=err.parts
    )
    assert done.video.status == "processing"


def test_the_error_details_are_copied() -> None:
    with pytest.raises(UploadIncompleteError) as info:
        _put(Hosting(1, _refusal(503, "unavailable")), 10, max_retries=0)
    err = info.value
    assert err.code == "upload_verification_failed"
    assert err.request_id == "req_1"
    assert (err.video_id, err.upload_id, err.parts) == (VIDEO["id"], None, [])


def test_a_refusal_is_not_retried_and_still_aborts() -> None:
    fake = Hosting(1, _refusal(400, "failed_precondition"))
    with pytest.raises(TranscodelyError) as info:
        _put(fake, MIN_PART_SIZE + 1)
    assert not isinstance(info.value, UploadError)
    assert fake.count("Complete") == 1
    assert fake.methods()[-1] == "AbortMultipartUpload"


def test_a_rate_limit_waits_as_long_as_it_asks(waits: list[float]) -> None:
    limited = httpx.Response(
        429, headers={"retry-after": "20"}, json={"code": "resource_exhausted"}
    )
    _put(Hosting(1, limited), 10)
    assert waits == [20.0]
