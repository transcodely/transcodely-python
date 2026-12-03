"""Request ids: every API response carries ``X-Request-Id: req_...``."""

from __future__ import annotations

import httpx
import pytest

from tests._wire import BASE, Recorder, client
from transcodely import APIConnectionError, NotFoundError, Transcodely


def _ok(request_id: str | None) -> httpx.Response:
    headers = {"x-request-id": request_id} if request_id else {}
    return httpx.Response(200, headers=headers, json={"job": {"id": "job_a1b2c3d4e5f6"}})


def test_last_request_id_comes_from_the_response_header() -> None:
    rec = Recorder({"Get": _ok("req_a1b2c3d4e5f6g7h8")})
    c = client(rec)
    c.jobs.get("job_a1b2c3d4e5f6")
    assert c.last_request_id == "req_a1b2c3d4e5f6g7h8"


def test_last_request_id_is_never_left_over_from_an_earlier_request() -> None:
    # A response without the header must not report the previous request's id.
    rec = Recorder({"Get": [_ok("req_first0000000000"), _ok(None)]})
    c = client(rec)
    c.jobs.get("job_a1b2c3d4e5f6")
    c.jobs.get("job_a1b2c3d4e5f6")
    assert c.last_request_id is None


def test_a_request_that_got_no_response_clears_last_request_id() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return _ok("req_first0000000000")
        raise httpx.ConnectError("connection refused", request=request)

    c = client(Recorder({"Get": handler}))
    c.jobs.get("job_a1b2c3d4e5f6")
    with pytest.raises(APIConnectionError) as info:
        c.jobs.get("job_a1b2c3d4e5f6")
    assert info.value.request_id is None
    assert c.last_request_id is None


def test_errors_carry_the_request_id_of_the_failed_response() -> None:
    rec = Recorder(
        {
            "Get": httpx.Response(
                404,
                headers={"x-request-id": "req_notfound00000000"},
                json={"code": "not_found", "message": "job not found"},
            )
        }
    )
    c = client(rec)
    with pytest.raises(NotFoundError) as info:
        c.jobs.get("job_a1b2c3d4e5f6")
    assert info.value.request_id == "req_notfound00000000"
    assert c.last_request_id == "req_notfound00000000"


def test_streams_record_the_request_id() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={
                "x-request-id": "req_stream000000000",
                "content-type": "application/connect+json",
            },
            content=b"\x02\x00\x00\x00\x00",
        )

    c = Transcodely(
        api_key="ak_test",
        base_url=BASE,
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    assert list(c.jobs.watch("job_a1b2c3d4e5f6", max_reconnects=0)) == []
    assert c.last_request_id == "req_stream000000000"
