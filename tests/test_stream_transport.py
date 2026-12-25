"""Server-streaming over the wire: end-of-stream errors, truncation, timeouts."""

from __future__ import annotations

import json
import struct
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from transcodely import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    CallOptions,
    ConflictError,
    InvalidRequestError,
    NotFoundError,
    PermissionError,
    PreconditionError,
    RateLimitError,
    Transcodely,
    TranscodelyError,
)

JOB = {"job": {"id": "job_a1b2c3d4e5f6", "status": "processing"}, "event": "snapshot"}
DONE = {"job": {"id": "job_a1b2c3d4e5f6", "status": "completed"}, "event": "completed"}


def _frame(payload: Any, flags: int = 0) -> bytes:
    raw = json.dumps(payload).encode()
    return struct.pack(">BI", flags, len(raw)) + raw


def _end(payload: Any = None) -> bytes:
    return _frame(payload if payload is not None else {}, flags=2)


def _client(handler: Callable[[httpx.Request], httpx.Response], **kwargs: Any) -> Transcodely:
    return Transcodely(
        api_key="ak_test",
        base_url="https://example.invalid",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
        **kwargs,
    )


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("transcodely.streaming.time.sleep", lambda _s: None)


@pytest.mark.parametrize(
    ("connect_code", "expected", "status"),
    [
        ("unauthenticated", AuthenticationError, 401),
        ("permission_denied", PermissionError, 403),
        ("not_found", NotFoundError, 404),
        ("already_exists", ConflictError, 409),
        ("failed_precondition", PreconditionError, 400),
        ("invalid_argument", InvalidRequestError, 400),
        ("resource_exhausted", RateLimitError, 429),
        ("internal", APIError, 500),
        ("unavailable", APIError, 503),
        ("some_future_code", APIError, 500),
    ],
)
def test_an_error_inside_the_stream_has_its_documented_class(
    connect_code: str, expected: type[TranscodelyError], status: int
) -> None:
    end = {
        "error": {"code": connect_code, "message": "no"},
        "metadata": {"error-code": ["the_code"]},
    }
    c = _client(
        lambda _r: httpx.Response(200, headers={"x-request-id": "req_1"}, content=_end(end))
    )
    with pytest.raises(TranscodelyError) as info:
        list(c.jobs.watch("job_a1b2c3d4e5f6", max_reconnects=0))
    err = info.value
    assert type(err) is expected
    assert err.http_status == status
    assert err.type == connect_code
    assert err.code == "the_code"
    assert err.request_id == "req_1"


def test_retry_after_and_quota_codes_are_read_from_the_end_frame() -> None:
    def refuse(code: str) -> Callable[[httpx.Request], httpx.Response]:
        end = {
            "error": {"code": "resource_exhausted", "message": "no"},
            "metadata": {"Error-Code": [code], "Retry-After": ["7"]},
        }
        return lambda _r: httpx.Response(200, content=_end(end))

    with pytest.raises(RateLimitError) as limited:
        list(_client(refuse("watch_rate_limited")).jobs.watch("job_1", max_reconnects=0))
    assert limited.value.retry_after_ms == 7000
    assert limited.value._rate_limited is True
    with pytest.raises(RateLimitError) as quota:
        list(_client(refuse("limit_exceeded")).jobs.watch("job_1"))
    assert quota.value._rate_limited is False


@pytest.mark.parametrize("metadata", [None, [], {"error-code": "plain"}, {"error-code": []}])
def test_odd_end_frame_metadata_never_hides_the_error(metadata: Any) -> None:
    end = {"error": {"code": "not_found", "message": "gone"}, "metadata": metadata}
    c = _client(lambda _r: httpx.Response(200, content=_end(end)))
    with pytest.raises(NotFoundError, match="gone"):
        list(c.jobs.watch("job_1"))


def test_a_stream_cut_without_an_end_frame_reconnects() -> None:
    bodies = [_frame(JOB), _frame(DONE) + _end()]
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, content=bodies[len(calls) - 1])

    events = list(_client(handler).jobs.watch("job_a1b2c3d4e5f6"))
    assert len(calls) == 2
    assert len(events) == 2


def test_a_stream_cut_without_an_end_frame_is_a_connection_error() -> None:
    c = _client(lambda _r: httpx.Response(200, content=_frame(JOB)))
    with pytest.raises(APIConnectionError, match="before the end-of-stream"):
        list(c.jobs.watch("job_a1b2c3d4e5f6", max_reconnects=0))


@pytest.mark.parametrize("resource", ["jobs", "videos"])
@pytest.mark.parametrize(
    ("client_timeout", "opts", "connect", "read"),
    [
        (30.0, None, 30.0, 30.0),
        (5.0, None, 5.0, 30.0),  # frames come seconds apart: never below 30 s of silence
        (90.0, None, 90.0, 90.0),
        (30.0, CallOptions(timeout=12.0), 12.0, 12.0),
        (None, None, None, None),  # the client was built without a timeout on purpose
    ],
)
def test_a_watch_has_a_read_timeout(
    resource: str,
    client_timeout: float | None,
    opts: CallOptions | None,
    connect: float | None,
    read: float | None,
) -> None:
    seen: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.extensions["timeout"])
        return httpx.Response(200, content=_end())

    c = _client(handler, timeout=client_timeout)
    list(getattr(c, resource).watch("id_1", opts=opts))
    assert seen[0]["connect"] == connect
    assert seen[0]["read"] == read


def test_a_silent_connection_reconnects() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) == 1:
            raise httpx.ReadTimeout("timed out", request=request)
        return httpx.Response(200, content=_frame(DONE) + _end())

    assert len(list(_client(handler).jobs.watch("job_a1b2c3d4e5f6"))) == 1
    assert len(calls) == 2
