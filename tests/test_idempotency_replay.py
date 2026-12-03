"""Idempotent replay: what the API answers a retried write, and what the SDK makes of it.

A retry with the same Idempotency-Key, body and API key gets the first response
back with ``Idempotent-Replayed: true``. A response that carried a secret or a
signed URL is not kept: the retry is answered ``already_exists`` with
``idempotent-replay: 1`` and the created resource ids as metadata (``video-id``,
``upload-id``), which Connect sends as response headers on a unary call.
"""

from __future__ import annotations

import httpx
import pytest

from tests._wire import Recorder, client
from transcodely import (
    ConflictError,
    IdempotentReplayError,
    Transcodely,
    UploadAlreadyCreatedError,
    UploadError,
)
from transcodely.resources import uploads as uploads_mod

VIDEO_ID = "vid_a1b2c3d4e5f6g7"


def _replay_refusal(**refs: str) -> httpx.Response:
    headers = {"x-request-id": "req_replay000000000", "idempotent-replay": "1"}
    headers.update(refs)
    return httpx.Response(
        409,
        headers=headers,
        json={"code": "already_exists", "message": "Idempotency-Key replay: re-fetch the resource"},
    )


# ---------------------------------------------------------------------------
# Replayed responses
# ---------------------------------------------------------------------------


def test_a_replayed_response_is_reported_on_the_client() -> None:
    replayed = httpx.Response(
        200, headers={"idempotent-replayed": "true"}, json={"job": {"id": "job_a1b2c3d4e5f6"}}
    )
    fresh = httpx.Response(200, json={"job": {"id": "job_a1b2c3d4e5f6"}})
    c = client(Recorder({"Cancel": [replayed, fresh]}))

    c.jobs.cancel("job_a1b2c3d4e5f6")
    assert c.last_idempotent_replayed is True
    c.jobs.cancel("job_a1b2c3d4e5f6")
    assert c.last_idempotent_replayed is False


def test_a_retry_after_a_lost_response_sends_the_same_key_and_takes_the_replay() -> None:
    calls = {"n": 0}

    def handler(body: dict[str, object]) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(503, json={"code": "unavailable", "message": "lost"})
        return httpx.Response(
            200, headers={"idempotent-replayed": "true"}, json={"job": {"id": "job_a1b2c3d4e5f6"}}
        )

    rec = Recorder({"Cancel": handler})
    c = client(rec, max_retries=1)
    job = c.jobs.cancel("job_a1b2c3d4e5f6")
    assert job.id == "job_a1b2c3d4e5f6"
    keys = {r.headers["idempotency-key"] for r in rec.requests}
    assert len(rec.requests) == 2 and len(keys) == 1
    assert c.last_idempotent_replayed is True


# ---------------------------------------------------------------------------
# already_exists with resource ids
# ---------------------------------------------------------------------------


def test_an_unstored_replay_raises_a_typed_conflict_with_the_resource_ids() -> None:
    rec = Recorder({"CreateUpload": _replay_refusal(**{"video-id": VIDEO_ID})})
    with pytest.raises(IdempotentReplayError) as info:
        client(rec).videos.create_upload(filename="a.mp4", content_type="video/mp4", size_bytes=3)
    err = info.value
    assert isinstance(err, ConflictError)
    assert err.resource_ids == {"video_id": VIDEO_ID}
    assert err.request_id == "req_replay000000000"
    assert err.http_status == 409


def test_a_replay_refusal_without_ids_has_empty_resource_ids() -> None:
    rec = Recorder({"CreateUpload": _replay_refusal()})
    with pytest.raises(IdempotentReplayError) as info:
        client(rec).videos.create_upload(filename="a.mp4", content_type="video/mp4", size_bytes=3)
    assert info.value.resource_ids == {}


def test_a_plain_conflict_is_not_a_replay() -> None:
    rec = Recorder(
        {
            "CreateUpload": httpx.Response(
                409, json={"code": "already_exists", "message": "slug taken"}
            )
        }
    )
    with pytest.raises(ConflictError) as info:
        client(rec).videos.create_upload(filename="a.mp4", content_type="video/mp4", size_bytes=3)
    assert not isinstance(info.value, IdempotentReplayError)


# ---------------------------------------------------------------------------
# uploads.put_file: its own create was retried and the first one had landed
# ---------------------------------------------------------------------------


class _LostCreate:
    """API + storage double: the first create's response is lost (connection
    reset after the server committed it); the retry is answered already_exists."""

    def __init__(self, create_rpc: str, refs: dict[str, str]) -> None:
        self.create_rpc = create_rpc
        self.refs = refs
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.host == "storage.invalid":
            raise AssertionError("no bytes may be sent without an upload URL")
        method = request.url.path.rsplit("/", 1)[-1]
        if method == self.create_rpc:
            if sum(1 for r in self.requests if r.url.path.endswith(self.create_rpc)) == 1:
                raise httpx.ReadError("connection reset", request=request)
            return _replay_refusal(**self.refs)
        if method == "AbortMultipartUpload":
            return httpx.Response(200, json={})
        raise AssertionError(f"unexpected RPC {method}")

    def methods(self) -> list[str]:
        return [r.url.path.rsplit("/", 1)[-1] for r in self.requests]


def _upload_client(fake: _LostCreate) -> Transcodely:
    return Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=1,
        http_client=httpx.Client(transport=httpx.MockTransport(fake)),
    )


@pytest.fixture(autouse=True)
def _no_transport_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    from transcodely._transport import transport

    monkeypatch.setattr(transport, "_sleep_backoff", lambda attempt, exc: None)


def test_put_file_single_raises_the_created_video_id_instead_of_orphaning_it() -> None:
    fake = _LostCreate("CreateUpload", {"video-id": VIDEO_ID})
    with pytest.raises(UploadAlreadyCreatedError) as info:
        _upload_client(fake).uploads.put_file(b"abc", filename="x.mp4")
    err = info.value
    assert isinstance(err, UploadError)
    assert err.video_id == VIDEO_ID
    assert err.upload_id is None
    assert VIDEO_ID in str(err)
    assert isinstance(err.__cause__, IdempotentReplayError)
    # Both attempts carried one key, so the API could recognise the retry.
    keys = {r.headers["idempotency-key"] for r in fake.requests}
    assert len(keys) == 1
    assert fake.methods() == ["CreateUpload", "CreateUpload"]


def test_put_file_multipart_raises_both_ids_and_aborts_the_upload() -> None:
    size = uploads_mod.MIN_PART_SIZE * 2
    fake = _LostCreate(
        "CreateMultipartUpload", {"video-id": VIDEO_ID, "upload-id": "mpu_created_first"}
    )
    with pytest.raises(UploadAlreadyCreatedError) as info:
        _upload_client(fake).uploads.put_file(
            b"\0" * size, filename="x.mp4", part_size=uploads_mod.MIN_PART_SIZE
        )
    err = info.value
    assert err.video_id == VIDEO_ID
    assert err.upload_id == "mpu_created_first"
    assert fake.methods() == [
        "CreateMultipartUpload",
        "CreateMultipartUpload",
        "AbortMultipartUpload",
    ]
    import json

    abort = json.loads(fake.requests[-1].content)
    assert abort == {"id": VIDEO_ID, "upload_id": "mpu_created_first"}


# ---------------------------------------------------------------------------
# Which response headers count as resource ids
# ---------------------------------------------------------------------------


def _mapped(headers: dict[str, str]) -> object:
    from transcodely._transport.error_mapping import map_http_error

    return map_http_error(
        status=409,
        body={"code": "already_exists", "message": "replay"},
        # Encoded as latin-1, as a non-ASCII header value arrives off the wire.
        headers=httpx.Headers([(k.encode(), v.encode("latin-1")) for k, v in headers.items()]),
    )


def test_resource_ids_keep_storage_upload_ids_verbatim() -> None:
    upload_id = "2~AbC-dEf_GhI.jkl+MNO/pqr=="
    err = _mapped({"idempotent-replay": "1", "video-id": VIDEO_ID, "upload-id": upload_id})
    assert isinstance(err, IdempotentReplayError)
    assert err.resource_ids == {"video_id": VIDEO_ID, "upload_id": upload_id}


def test_resource_ids_skip_infrastructure_headers() -> None:
    err = _mapped(
        {
            "idempotent-replay": "1",
            "video-id": VIDEO_ID,
            "x-request-id": "req_a1b2c3d4e5f6g7h8",
            "cf-request-id": "07a1b2c3d4000000",
            "cf-ray-id": "8a1b2c3d4e5f6a7b",
            "fly-request-id": "01HXYZ",
            "fly-edge-id": "fra",
            "x-cloud-trace-id": "abc",
            "request-id": "abc",
            "trace-id": "abc",
            "upstream-trace-id": "abc",
            "edge-ray-id": "abc",
        }
    )
    assert isinstance(err, IdempotentReplayError)
    assert err.resource_ids == {"video_id": VIDEO_ID}


def test_resource_ids_skip_values_that_are_not_ids() -> None:
    err = _mapped(
        {
            "idempotent-replay": "1",
            "video-id": VIDEO_ID,
            "key-id": "has a space",
            "endpoint-id": "x" * 257,
            "app-id": "café",
        }
    )
    assert isinstance(err, IdempotentReplayError)
    assert err.resource_ids == {"video_id": VIDEO_ID}


def test_resource_ids_need_the_replay_marker() -> None:
    from transcodely._transport.error_mapping import _replayed_resource_ids

    assert _replayed_resource_ids(httpx.Headers({"video-id": VIDEO_ID})) == {}
    assert not isinstance(_mapped({"video-id": VIDEO_ID}), IdempotentReplayError)
