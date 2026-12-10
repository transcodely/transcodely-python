"""Tests for ``client.uploads.put_file``.

Everything runs against an in-process httpx mock that plays both the API
(Connect JSON at ``/transcodely.v1.VideoService/<RPC>``) and the storage
endpoint (presigned PUTs to ``https://storage.invalid/...``). No network.
"""

from __future__ import annotations

import io
import itertools
import json
import threading
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import pytest

from tests._wire import without_zero_values
from transcodely import Transcodely, UploadError, UploadProgress
from transcodely.resources import uploads as uploads_mod
from transcodely.resources.uploads import (
    DEFAULT_PART_SIZE,
    MAX_PARTS,
    MIN_PART_SIZE,
    calculate_part_size,
    calculate_total_parts,
    content_type_for_filename,
)

MIB = 1024 * 1024
STORAGE = "https://storage.invalid"
VIDEO = {"id": "vid_a1b2c3d4e5f6g7", "app_id": "app_k1l2m3n4o5", "status": "uploading"}

PutAnswer = Callable[[httpx.Request, int], httpx.Response]


def ok_put(request: httpx.Request, attempt: int) -> httpx.Response:
    part = request.url.params.get("part", "0")
    return httpx.Response(200, headers={"etag": f'"etag-{part}"'})


class FakeHosting:
    """Plays the API and the storage endpoint, recording what it was sent."""

    def __init__(
        self,
        *,
        put: PutAnswer = ok_put,
        seed_urls: int = 50,
        complete: Callable[[dict[str, Any]], httpx.Response] | None = None,
    ) -> None:
        self.put_answer = put
        self.seed_urls = seed_urls
        self.complete = complete
        self.rpcs: list[tuple[str, dict[str, Any]]] = []
        self.puts: list[httpx.Request] = []
        self.put_attempts: dict[str, int] = {}
        self.url_generation = 0
        self.log: list[str] = []
        self._lock = threading.Lock()

    def part_url(self, n: int) -> str:
        return f"{STORAGE}/up?part={n}&gen={self.url_generation}"

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.host == "storage.invalid":
            assert request.method == "PUT"
            key = request.url.params.get("part", "0")
            with self._lock:
                self.puts.append(request)
                attempt = self.put_attempts.get(key, 0)
                self.put_attempts[key] = attempt + 1
            # Answered outside the lock so a slow part does not block the others.
            res = self.put_answer(request, attempt)
            with self._lock:
                self.log.append(f"put {key} -> {res.status_code}")
            return res
        with self._lock:
            method = request.url.path.rsplit("/", 1)[-1]
            body = json.loads(request.content) if request.content else {}
            self.rpcs.append((method, body))
            self.log.append(method)
            if method == "CreateUpload":
                return httpx.Response(
                    200, json={"video": VIDEO, "upload_url": f"{STORAGE}/single?part=1"}
                )
            if method == "CompleteUpload":
                return httpx.Response(200, json={"video": {**VIDEO, "status": "processing"}})
            if method == "CreateMultipartUpload":
                total = body["total_parts"]
                seeded = [
                    {"part_number": n, "upload_url": self.part_url(n)}
                    for n in range(1, min(total, self.seed_urls) + 1)
                ]
                return httpx.Response(
                    200, json={"video": VIDEO, "upload_id": "mpu_1", "parts": seeded}
                )
            if method == "GetUploadPartUrls":
                self.url_generation += 1
                return httpx.Response(
                    200,
                    json={
                        "parts": [
                            {"part_number": n, "upload_url": self.part_url(n)}
                            for n in body["part_numbers"]
                        ]
                    },
                )
            if method == "CompleteMultipartUpload":
                if self.complete is not None:
                    return self.complete(body)
                return httpx.Response(200, json={"video": {**VIDEO, "status": "processing"}})
            if method == "AbortMultipartUpload":
                return httpx.Response(200, json={})
            raise AssertionError(f"unexpected RPC {method}")

    def methods(self) -> list[str]:
        return [m for m, _ in self.rpcs]

    def body(self, method: str) -> dict[str, Any]:
        return next(b for m, b in self.rpcs if m == method)


def make_client(fake: FakeHosting) -> Transcodely:
    return Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(fake)),
    )


def storage_headers(fake: FakeHosting) -> list[httpx.Headers]:
    return [r.headers for r in fake.puts]


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    slept: list[float] = []

    def record(stop: threading.Event, seconds: float) -> bool:
        slept.append(seconds)
        return stop.is_set()

    monkeypatch.setattr(uploads_mod, "_backoff", record)
    return slept


def payload(size: int) -> bytes:
    return bytes(i % 251 for i in range(size))


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


class TestPartMath:
    def test_default_part_size(self) -> None:
        assert calculate_part_size(100 * MIB) == DEFAULT_PART_SIZE

    def test_clamps_up_to_minimum(self) -> None:
        assert calculate_part_size(100 * MIB, 1024) == MIN_PART_SIZE

    def test_raises_to_stay_within_part_ceiling(self) -> None:
        size = 5_000_000_000
        part = calculate_part_size(size, MIN_PART_SIZE)
        assert calculate_total_parts(size, part) <= MAX_PARTS

    def test_total_parts(self) -> None:
        assert calculate_total_parts(1, MIN_PART_SIZE) == 1
        assert calculate_total_parts(MIN_PART_SIZE, MIN_PART_SIZE) == 1
        assert calculate_total_parts(MIN_PART_SIZE + 1, MIN_PART_SIZE) == 2

    def test_content_type(self) -> None:
        assert content_type_for_filename("talk.MP4") == "video/mp4"
        assert content_type_for_filename("clip.mov") == "video/quicktime"
        assert content_type_for_filename("noext") == "application/octet-stream"


# ---------------------------------------------------------------------------
# Single PUT
# ---------------------------------------------------------------------------


class TestSinglePut:
    def test_path_source(self, tmp_path: Path) -> None:
        f = tmp_path / "talk.mp4"
        data = payload(1000)
        f.write_bytes(data)
        fake = FakeHosting()
        events: list[UploadProgress] = []

        video = make_client(fake).uploads.put_file(
            f, app_id="app_k1l2m3n4o5", title="Talk", tags=["a"], on_progress=events.append
        )

        assert video.id == VIDEO["id"]
        assert video.status == "processing"
        assert fake.methods() == ["CreateUpload", "CompleteUpload"]
        create = fake.body("CreateUpload")
        assert create["filename"] == "talk.mp4"
        assert create["content_type"] == "video/mp4"
        assert int(create["size_bytes"]) == 1000
        assert create["app_id"] == "app_k1l2m3n4o5"
        assert create["title"] == "Talk"
        assert create["tags"] == ["a"]
        assert fake.body("CompleteUpload")["id"] == VIDEO["id"]
        assert len(fake.puts) == 1
        assert fake.puts[0].content == data
        assert fake.puts[0].headers["content-type"] == "video/mp4"
        assert [(e.uploaded_bytes, e.parts_completed, e.percent) for e in events] == [
            (0, 0, 0),
            (1000, 1, 100),
        ]

    def test_bytes_need_a_filename(self) -> None:
        with pytest.raises(UploadError, match="filename is required"):
            make_client(FakeHosting()).uploads.put_file(b"abc")

    def test_bytes_source(self) -> None:
        fake = FakeHosting()
        make_client(fake).uploads.put_file(b"abc", filename="x.webm", content_type="video/x-test")
        assert fake.puts[0].content == b"abc"
        assert fake.body("CreateUpload")["content_type"] == "video/x-test"

    def test_unset_options_are_not_sent(self) -> None:
        fake = FakeHosting()
        make_client(fake).uploads.put_file(b"abc", filename="x.mp4")
        create = without_zero_values(fake.body("CreateUpload"))
        for key in ("app_id", "title", "auto_captions", "source_pinned", "highlights"):
            assert key not in create

    def test_create_options_pass_through(self) -> None:
        fake = FakeHosting()
        make_client(fake).uploads.put_file(
            b"abc",
            filename="x.mp4",
            visibility="private",
            preset="pst_x9y8z7w6v5",
            hover_previews=True,
            auto_captions=True,
            auto_insights=True,
            highlights={"enabled": True},
            source_pinned=False,
        )
        create = fake.body("CreateUpload")
        assert create["visibility"] == "private"
        assert create["preset"] == "pst_x9y8z7w6v5"
        assert create["hover_previews"] is True
        assert create["auto_captions"] is True
        assert create["auto_insights"] is True
        assert create["highlights"]["enabled"] is True
        assert create["source_pinned"] is False

    def test_processing_and_expiry_pass_through(self) -> None:
        fake = FakeHosting()
        make_client(fake).uploads.put_file(
            b"abc",
            filename="x.mp4",
            processing="none",
            expires_at=datetime(2027, 1, 1, tzinfo=timezone.utc),
        )
        create = fake.body("CreateUpload")
        assert create["processing"] == "none"
        assert create["expires_at"] == "2027-01-01T00:00:00Z"

    def test_seekable_file_object_reads_from_current_position(self) -> None:
        buf = io.BytesIO(b"HEADERpayload")
        buf.seek(6)
        fake = FakeHosting()
        make_client(fake).uploads.put_file(buf, filename="x.mp4")
        assert fake.puts[0].content == b"payload"
        assert int(fake.body("CreateUpload")["size_bytes"]) == 7
        assert not buf.closed

    def test_unseekable_file_object_needs_size(self) -> None:
        class Pipe(io.RawIOBase):
            def readable(self) -> bool:
                return True

            def readinto(self, b: Any) -> int:
                return 0

        with pytest.raises(UploadError, match="size_bytes is required"):
            make_client(FakeHosting()).uploads.put_file(Pipe(), filename="x.mp4")

    def test_file_object_longer_than_declared_size(self) -> None:
        class Pipe(io.RawIOBase):
            def __init__(self, data: bytes) -> None:
                self._buf = io.BytesIO(data)

            def readable(self) -> bool:
                return True

            def seekable(self) -> bool:
                return False

            def readinto(self, b: Any) -> int:
                chunk = self._buf.read(len(b))
                b[: len(chunk)] = chunk
                return len(chunk)

        fake = FakeHosting()
        with pytest.raises(UploadError, match="changed while being uploaded"):
            make_client(fake).uploads.put_file(Pipe(b"abcdef"), filename="x.mp4", size_bytes=3)
        assert fake.rpcs == []

    def test_empty_file_refused(self) -> None:
        fake = FakeHosting()
        with pytest.raises(UploadError, match="empty file"):
            make_client(fake).uploads.put_file(b"", filename="x.mp4")
        assert fake.rpcs == []

    def test_filename_too_long(self) -> None:
        with pytest.raises(UploadError, match="at most 255"):
            make_client(FakeHosting()).uploads.put_file(b"a", filename="x" * 256 + ".mp4")

    def test_filename_length_counts_characters(self) -> None:
        # 255 astral characters: 255 to the API, 510 UTF-16 units, 1020 bytes.
        fake = FakeHosting()
        make_client(fake).uploads.put_file(b"a", filename="\U0001f3ac" * 255)
        assert fake.methods() == ["CreateUpload", "CompleteUpload"]

    def test_oversized_file_refused(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(uploads_mod, "MAX_UPLOAD_SIZE_BYTES", 3)
        fake = FakeHosting()
        with pytest.raises(UploadError, match="5 GB"):
            make_client(fake).uploads.put_file(b"abcd", filename="x.mp4")
        assert fake.rpcs == []

    def test_single_put_retries_5xx(self, no_sleep: list[float]) -> None:
        def flaky(request: httpx.Request, attempt: int) -> httpx.Response:
            if attempt < 2:
                return httpx.Response(503)
            return ok_put(request, attempt)

        fake = FakeHosting(put=flaky)
        video = make_client(fake).uploads.put_file(b"abc", filename="x.mp4", max_retries=2)
        assert video.status == "processing"
        assert len(fake.puts) == 3
        assert len(no_sleep) == 2
        assert all(0 < d <= 10 for d in no_sleep)

    def test_single_put_does_not_retry_403(self) -> None:
        fake = FakeHosting(put=lambda r, a: httpx.Response(403))
        with pytest.raises(UploadError, match="HTTP 403") as info:
            make_client(fake).uploads.put_file(b"abc", filename="x.mp4")
        assert info.value.http_status == 403
        assert len(fake.puts) == 1
        assert "CompleteUpload" not in fake.methods()

    def test_missing_etag_is_not_retried(self) -> None:
        fake = FakeHosting(put=lambda r, a: httpx.Response(200))
        with pytest.raises(UploadError, match="no ETag") as info:
            make_client(fake).uploads.put_file(b"abc", filename="x.mp4")
        assert info.value.http_status is None
        assert len(fake.puts) == 1

    def test_network_error_is_retried(self) -> None:
        def drop_first(request: httpx.Request, attempt: int) -> httpx.Response:
            if attempt == 0:
                raise httpx.ConnectError("connection reset", request=request)
            return ok_put(request, attempt)

        fake = FakeHosting(put=drop_first)
        make_client(fake).uploads.put_file(b"abc", filename="x.mp4")
        assert len(fake.puts) == 2

    def test_gives_up_after_max_retries(self) -> None:
        fake = FakeHosting(put=lambda r, a: httpx.Response(500))
        with pytest.raises(UploadError, match="part 1 failed to upload") as info:
            make_client(fake).uploads.put_file(b"abc", filename="x.mp4", max_retries=3)
        assert info.value.http_status == 500
        assert len(fake.puts) == 4


# ---------------------------------------------------------------------------
# Multipart
# ---------------------------------------------------------------------------


class TestMultipart:
    def test_processing_and_expiry_reach_the_multipart_create(self, tmp_path: Path) -> None:
        f = tmp_path / "big.mkv"
        f.write_bytes(payload(2 * MIN_PART_SIZE + 1))
        fake = FakeHosting()
        make_client(fake).uploads.put_file(
            f, part_size=MIN_PART_SIZE, processing="none", expires_at="2027-01-01T00:00:00Z"
        )
        create = fake.body("CreateMultipartUpload")
        assert create["processing"] == "none"
        assert create["expires_at"] == "2027-01-01T00:00:00Z"

    def test_parts_progress_and_complete(self, tmp_path: Path) -> None:
        size = 2 * MIN_PART_SIZE + 123
        data = payload(size)
        f = tmp_path / "big.mkv"
        f.write_bytes(data)
        fake = FakeHosting()
        events: list[UploadProgress] = []

        video = make_client(fake).uploads.put_file(
            f, part_size=MIN_PART_SIZE, concurrency=2, on_progress=events.append
        )

        assert video.status == "processing"
        create = fake.body("CreateMultipartUpload")
        assert create["total_parts"] == 3
        assert int(create["part_size_bytes"]) == MIN_PART_SIZE
        assert int(create["size_bytes"]) == size
        assert create["content_type"] == "video/x-matroska"

        by_part = {int(r.url.params["part"]): r.content for r in fake.puts}
        assert b"".join(by_part[n] for n in (1, 2, 3)) == data

        complete = fake.body("CompleteMultipartUpload")
        assert complete["upload_id"] == "mpu_1"
        assert complete["parts"] == [
            {"part_number": 1, "etag": "etag-1"},
            {"part_number": 2, "etag": "etag-2"},
            {"part_number": 3, "etag": "etag-3"},
        ]
        assert "AbortMultipartUpload" not in fake.methods()

        assert events[0] == UploadProgress(0, size, 0, 3, 0)
        assert events[-1] == UploadProgress(size, size, 3, 3, 100)
        assert [e.parts_completed for e in events] == [0, 1, 2, 3]
        assert all(a.uploaded_bytes < b.uploaded_bytes for a, b in itertools.pairwise(events))

    def test_part_retries_then_succeeds(self, no_sleep: list[float]) -> None:
        def part_two_flaky(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["part"] == "2" and attempt == 0:
                return httpx.Response(500)
            return ok_put(request, attempt)

        fake = FakeHosting(put=part_two_flaky)
        make_client(fake).uploads.put_file(
            payload(MIN_PART_SIZE + 1), filename="x.mp4", part_size=MIN_PART_SIZE
        )
        assert fake.put_attempts == {"1": 1, "2": 2}
        assert len(no_sleep) == 1
        assert "AbortMultipartUpload" not in fake.methods()

    def test_expired_url_is_resigned(self) -> None:
        def expire_gen0(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["gen"] == "0" and request.url.params["part"] == "1":
                return httpx.Response(403)
            return ok_put(request, attempt)

        fake = FakeHosting(put=expire_gen0)
        make_client(fake).uploads.put_file(
            payload(MIN_PART_SIZE + 1), filename="x.mp4", part_size=MIN_PART_SIZE, concurrency=1
        )
        assert fake.methods().count("GetUploadPartUrls") == 1
        refetch = fake.body("GetUploadPartUrls")
        assert refetch["id"] == VIDEO["id"]
        assert refetch["upload_id"] == "mpu_1"
        assert refetch["part_numbers"] == [1]
        part_one = [r.url.params["gen"] for r in fake.puts if r.url.params["part"] == "1"]
        assert part_one == ["0", "1"]

    def test_urls_not_seeded_are_fetched_in_one_batch(self) -> None:
        fake = FakeHosting(seed_urls=1)
        make_client(fake).uploads.put_file(
            payload(3 * MIN_PART_SIZE), filename="x.mp4", part_size=MIN_PART_SIZE, concurrency=1
        )
        assert fake.methods().count("GetUploadPartUrls") == 1
        assert fake.body("GetUploadPartUrls")["part_numbers"] == [2, 3]

    def test_failed_part_aborts_upload(self) -> None:
        def part_two_dead(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["part"] == "2":
                return httpx.Response(500)
            return ok_put(request, attempt)

        fake = FakeHosting(put=part_two_dead)
        with pytest.raises(UploadError, match="part 2 failed to upload"):
            make_client(fake).uploads.put_file(
                payload(3 * MIN_PART_SIZE),
                filename="x.mp4",
                part_size=MIN_PART_SIZE,
                concurrency=1,
                max_retries=1,
            )
        assert fake.put_attempts["2"] == 2
        # The lane stopped taking parts after the failure.
        assert "3" not in fake.put_attempts
        assert "CompleteMultipartUpload" not in fake.methods()
        abort = fake.body("AbortMultipartUpload")
        assert abort == {"id": VIDEO["id"], "upload_id": "mpu_1"}

    def test_refused_complete_aborts_upload(self) -> None:
        def refuse(body: dict[str, Any]) -> httpx.Response:
            return httpx.Response(
                400, json={"code": "failed_precondition", "message": "billing past due"}
            )

        fake = FakeHosting(complete=refuse)
        with pytest.raises(Exception, match="billing past due"):
            make_client(fake).uploads.put_file(
                payload(MIN_PART_SIZE + 1), filename="x.mp4", part_size=MIN_PART_SIZE
            )
        assert fake.methods()[-1] == "AbortMultipartUpload"

    def test_progress_callback_error_aborts_upload(self) -> None:
        calls = 0

        def boom(p: UploadProgress) -> None:
            nonlocal calls
            calls += 1
            if p.parts_completed == 1:
                raise RuntimeError("callback failed")

        fake = FakeHosting()
        with pytest.raises(RuntimeError, match="callback failed"):
            make_client(fake).uploads.put_file(
                payload(MIN_PART_SIZE + 1),
                filename="x.mp4",
                part_size=MIN_PART_SIZE,
                concurrency=1,
                on_progress=boom,
            )
        assert "AbortMultipartUpload" in fake.methods()

    def test_path_that_shrinks_is_refused(self, tmp_path: Path) -> None:
        f = tmp_path / "x.mp4"
        f.write_bytes(payload(2 * MIN_PART_SIZE))

        def shrink_after_first(request: httpx.Request, attempt: int) -> httpx.Response:
            f.write_bytes(payload(MIN_PART_SIZE + 10))
            return ok_put(request, attempt)

        fake = FakeHosting(put=shrink_after_first)
        with pytest.raises(UploadError, match="changed while being uploaded"):
            make_client(fake).uploads.put_file(f, part_size=MIN_PART_SIZE, concurrency=1)
        assert "AbortMultipartUpload" in fake.methods()

    def test_concurrency_is_capped_by_part_count(self) -> None:
        fake = FakeHosting()
        make_client(fake).uploads.put_file(
            payload(MIN_PART_SIZE + 1),
            filename="x.mp4",
            part_size=MIN_PART_SIZE,
            concurrency=16,
        )
        assert len(fake.puts) == 2


# ---------------------------------------------------------------------------
# Credentials never reach the storage host
# ---------------------------------------------------------------------------


class TestStorageIsolation:
    def _client(self, fake: FakeHosting, **kwargs: Any) -> Transcodely:
        return Transcodely(
            api_key="ak_test",
            base_url="https://api.invalid",
            max_retries=0,
            http_client=httpx.Client(transport=httpx.MockTransport(fake), **kwargs),
        )

    def test_default_headers_of_a_custom_client_stay_off_storage(self) -> None:
        fake = FakeHosting()
        c = self._client(fake, headers={"Authorization": "Bearer ak_leaked", "X-Custom": "secret"})
        c.uploads.put_file(payload(MIN_PART_SIZE + 1), filename="x.mp4", part_size=MIN_PART_SIZE)
        assert len(fake.puts) == 2
        for headers in storage_headers(fake):
            assert "authorization" not in headers
            assert "x-custom" not in headers

    def test_auth_of_a_custom_client_stays_off_storage(self) -> None:
        fake = FakeHosting()
        c = self._client(fake, auth=("user", "pass"))
        c.uploads.put_file(b"abc", filename="x.mp4")
        assert "authorization" not in storage_headers(fake)[0]

    def test_cookies_of_a_custom_client_stay_off_storage(self) -> None:
        fake = FakeHosting()
        c = self._client(fake, cookies={"session": "s3cret"})
        c.uploads.put_file(b"abc", filename="x.mp4")
        assert "cookie" not in storage_headers(fake)[0]


# ---------------------------------------------------------------------------
# Stopping: failures, Ctrl-C, and the order of the abort
# ---------------------------------------------------------------------------


def real_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(uploads_mod, "_backoff", lambda stop, seconds: stop.wait(seconds))


class TestStopping:
    def test_failure_cuts_another_lanes_backoff_short(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        real_backoff(monkeypatch)
        part_one_tried = threading.Event()

        def answer(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["part"] == "1":
                part_one_tried.set()
                return httpx.Response(500)  # retryable: lane 1 goes into a 30 s backoff
            part_one_tried.wait(5)
            time.sleep(0.1)
            return httpx.Response(400)  # not retryable: lane 2 fails the upload

        fake = FakeHosting(put=answer)
        started = time.monotonic()
        with pytest.raises(UploadError, match="part 2 failed to upload") as info:
            make_client(fake).uploads.put_file(
                payload(MIN_PART_SIZE + 1),
                filename="x.mp4",
                part_size=MIN_PART_SIZE,
                concurrency=2,
                max_retries=5,
                retry_base_delay=30,
            )
        assert time.monotonic() - started < 5
        # The root cause is reported, not the lane that stopped because of it.
        assert info.value.http_status == 400
        assert fake.put_attempts["1"] == 1
        assert fake.methods()[-1] == "AbortMultipartUpload"

    def test_ctrl_c_returns_promptly_and_aborts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        real_backoff(monkeypatch)
        part_one_tried = threading.Event()

        def interrupted_wait(futures: Any) -> Any:
            part_one_tried.wait(5)
            time.sleep(0.1)
            raise KeyboardInterrupt

        monkeypatch.setattr(uploads_mod, "wait_futures", interrupted_wait)

        def answer(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["part"] == "1":
                part_one_tried.set()
                return httpx.Response(503)
            return ok_put(request, attempt)

        fake = FakeHosting(put=answer)
        started = time.monotonic()
        with pytest.raises(KeyboardInterrupt):
            make_client(fake).uploads.put_file(
                payload(MIN_PART_SIZE + 1),
                filename="x.mp4",
                part_size=MIN_PART_SIZE,
                concurrency=2,
                max_retries=5,
                retry_base_delay=30,
            )
        assert time.monotonic() - started < 5
        assert fake.put_attempts["1"] == 1
        assert "CompleteMultipartUpload" not in fake.methods()
        assert fake.methods()[-1] == "AbortMultipartUpload"

    def test_abort_waits_for_a_slow_part_in_flight(self) -> None:
        part_two_failed = threading.Event()

        def answer(request: httpx.Request, attempt: int) -> httpx.Response:
            if request.url.params["part"] == "2":
                part_two_failed.set()
                return httpx.Response(400)
            # Part 1 is still uploading when part 2 fails, and lands later.
            part_two_failed.wait(5)
            time.sleep(0.3)
            return ok_put(request, attempt)

        fake = FakeHosting(put=answer)
        with pytest.raises(UploadError, match="part 2 failed to upload"):
            make_client(fake).uploads.put_file(
                payload(MIN_PART_SIZE + 1),
                filename="x.mp4",
                part_size=MIN_PART_SIZE,
                concurrency=2,
            )
        assert "put 1 -> 200" in fake.log
        assert fake.log.index("put 1 -> 200") < fake.log.index("AbortMultipartUpload")


# ---------------------------------------------------------------------------
# Argument validation
# ---------------------------------------------------------------------------


class TestArguments:
    @pytest.mark.parametrize(
        ("kwargs", "message"),
        [
            ({"max_retries": -1}, "max_retries"),
            ({"concurrency": 0}, "concurrency"),
            ({"retry_base_delay": -0.1}, "retry_base_delay"),
            ({"part_timeout": 0}, "part_timeout"),
            ({"part_size": 0}, "part_size"),
            ({"size_bytes": -1}, "size_bytes"),
        ],
    )
    def test_out_of_range_numbers_are_refused_up_front(
        self, kwargs: dict[str, Any], message: str
    ) -> None:
        fake = FakeHosting()
        with pytest.raises(ValueError, match=message):
            make_client(fake).uploads.put_file(b"abc", filename="x.mp4", **kwargs)
        assert fake.rpcs == []
        assert fake.puts == []

    def test_zero_retries_is_allowed(self) -> None:
        fake = FakeHosting(put=lambda r, a: httpx.Response(500))
        with pytest.raises(UploadError):
            make_client(fake).uploads.put_file(b"abc", filename="x.mp4", max_retries=0)
        assert len(fake.puts) == 1
