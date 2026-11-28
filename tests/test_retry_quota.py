"""Which HTTP 429 answers the transport retries on its own.

The API answers two different things with 429 (Connect ``resource_exhausted``),
told apart by the ``error-code`` response header:

- **Rate limits** clear by waiting, so the SDK retries them with backoff: no
  code at all, the generic ``resource_exhausted`` fallback, and every code that
  names a rate limit (``watch_rate_limited``, ``webhook_test_rate_limit``,
  ``rate_limit_error``, ``target_rate_limited``).
- **Quota refusals** do not clear by waiting (a spend cap, a full queue, a used
  free trial), so retrying only repeats the refusal and, for a create, hammers
  the admission path. ``limit_exceeded``, ``queue_limit_exceeded``,
  ``free_trial_unavailable_today`` and any other code the SDK does not know are
  surfaced at once, after exactly one request.
"""

from __future__ import annotations

import httpx
import pytest

from transcodely._transport import transport as transport_mod
from transcodely._transport.transport import Transport
from transcodely.errors import RateLimitError
from transcodely.v1 import job_pb2


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(transport_mod.time, "sleep", lambda _s: None)


def _run(error_code: str | None) -> tuple[list[httpx.Request], BaseException | None]:
    """Answer the first request with a 429 carrying ``error_code``, then 200."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            headers = {"x-request-id": "req_429"}
            if error_code is not None:
                headers["error-code"] = error_code
            return httpx.Response(
                429,
                headers=headers,
                json={"code": "resource_exhausted", "message": "refused"},
            )
        return httpx.Response(200, json={"job": {"id": "job_a1b2c3d4e5f6"}})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    t = Transport("ak_test", base_url="https://example.invalid", http_client=client, max_retries=3)
    err: BaseException | None = None
    try:
        t.unary(
            "transcodely.v1.JobService",
            "Create",
            job_pb2.CreateJobRequest(),
            job_pb2.CreateJobResponse(),
        )
    except Exception as exc:  # noqa: BLE001 — the test inspects whatever surfaced
        err = exc
    return requests, err


@pytest.mark.parametrize(
    "code",
    [
        "limit_exceeded",
        "queue_limit_exceeded",
        "free_trial_unavailable_today",
        # A quota code this SDK has never heard of defaults to not retried.
        "some_future_quota_exceeded",
    ],
)
def test_quota_refusal_429_is_not_retried(code: str) -> None:
    requests, err = _run(code)

    assert len(requests) == 1, f"{code}: sent {len(requests)} requests"
    assert isinstance(err, RateLimitError)
    assert err.http_status == 429
    assert err.request_id == "req_429"
    # The body carries no ErrorDetails, so the code comes from the header.
    assert err.code == code


@pytest.mark.parametrize(
    "code",
    [
        None,
        "",
        "resource_exhausted",
        "watch_rate_limited",
        "webhook_test_rate_limit",
        "rate_limit_error",
        "target_rate_limited",
    ],
)
def test_rate_limit_429_is_still_retried(code: str | None) -> None:
    requests, err = _run(code)

    assert err is None, f"{code!r}: {err!r}"
    assert len(requests) == 2
