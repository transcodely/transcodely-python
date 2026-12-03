"""``CallOptions``: the public per-call options (#97)."""

from __future__ import annotations

import httpx

import transcodely
from tests._wire import Recorder, client


def test_call_options_is_exported_from_the_package() -> None:
    from transcodely import CallOptions

    assert "CallOptions" in transcodely.__all__
    # The same class the resources accept, not a copy.
    from transcodely._transport.transport import CallOptions as Internal

    assert CallOptions is Internal


def test_idempotency_key_is_sent_as_the_header_and_reused_on_retry() -> None:
    from transcodely import CallOptions

    rec = Recorder(
        {
            "Cancel": [
                httpx.Response(503, json={"code": "unavailable", "message": "try again"}),
                {"job": {"id": "job_a1b2c3d4e5f6"}},
            ]
        }
    )
    client(rec, max_retries=1).jobs.cancel(
        "job_a1b2c3d4e5f6", opts=CallOptions(idempotency_key="cancel-job-a1b2")
    )
    keys = [r.headers.get("idempotency-key") for r in rec.requests]
    assert keys == ["cancel-job-a1b2", "cancel-job-a1b2"]


def test_headers_timeout_and_api_version_apply_to_one_call_only() -> None:
    from transcodely import CallOptions

    rec = Recorder({"Get": {"job": {"id": "job_a1b2c3d4e5f6"}}})
    c = client(rec)
    c.jobs.get(
        "job_a1b2c3d4e5f6",
        opts=CallOptions(timeout=5.0, api_version="2026-01-01", headers={"x-trace": "abc"}),
    )
    c.jobs.get("job_a1b2c3d4e5f6")
    first, second = rec.requests
    assert first.headers["transcodely-version"] == "2026-01-01"
    assert first.headers["x-trace"] == "abc"
    assert first.extensions["timeout"]["read"] == 5.0
    assert second.headers["transcodely-version"] == transcodely.Transcodely.API_VERSION
    assert "x-trace" not in second.headers


def test_reads_never_carry_an_idempotency_key() -> None:
    from transcodely import CallOptions

    rec = Recorder({"Get": {"job": {"id": "job_a1b2c3d4e5f6"}}})
    client(rec).jobs.get("job_a1b2c3d4e5f6", opts=CallOptions(idempotency_key="ignored"))
    assert "idempotency-key" not in rec.requests[0].headers
