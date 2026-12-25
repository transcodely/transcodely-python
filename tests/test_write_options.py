"""``opts=`` on keyword-only methods, and which writes carry an Idempotency-Key."""

from __future__ import annotations

import inspect
import re
from pathlib import Path
from typing import Any

import httpx
import pytest

import transcodely
from tests._wire import Recorder, client
from transcodely import CallOptions
from transcodely._transport import transport as transport_mod
from transcodely.v1 import job_pb2

KEY = "asset-12345"
JOB = {"job": {"id": "job_a1b2c3d4e5f6"}}
RESOURCES = Path(transcodely.__file__).parent / "resources"


def _resources() -> list[Any]:
    c = client(Recorder({}))
    names = [n for n, v in inspect.getmembers(type(c)) if isinstance(v, property)]
    return [r for r in (getattr(c, n) for n in names) if type(r).__module__.count("resources")]


def _methods() -> list[Any]:
    return [
        m
        for r in _resources()
        for n, m in inspect.getmembers(r, inspect.ismethod)
        if not n.startswith("_")
    ]


def test_every_keyword_method_takes_opts() -> None:
    keyword = [
        m
        for m in _methods()
        if any(p.kind is p.VAR_KEYWORD for p in inspect.signature(m).parameters.values())
    ]
    assert len(keyword) >= 40
    missing = [m.__qualname__ for m in keyword if "opts" not in inspect.signature(m).parameters]
    assert missing == []


def test_every_unary_call_passes_the_options_on() -> None:
    """No method may accept ``opts`` and then drop it."""
    dropped = []
    for path in sorted(RESOURCES.glob("*.py")):
        source = path.read_text()
        for m in re.finditer(r"_t\.unary\(", source):
            depth, i = 1, m.end()
            while depth:
                depth += {"(": 1, ")": -1}.get(source[i], 0)
                i += 1
            if "opts" not in source[m.end() : i]:
                dropped.append(f"{path.name}: {source[m.end() : i]}")
    assert dropped == []


def test_options_reach_the_request() -> None:
    rec = Recorder({"CreateFromUrl": {"video": {"id": "vid_a1b2c3d4e5f6g7"}}})
    client(rec).videos.create_from_url(
        url="https://example.com/a.mp4",
        opts=CallOptions(idempotency_key=KEY, timeout=7.0, headers={"x-trace": "abc"}),
    )
    request = rec.requests[0]
    assert request.headers["idempotency-key"] == KEY
    assert request.headers["x-trace"] == "abc"
    assert request.extensions["timeout"]["read"] == 7.0


def test_a_plain_dict_as_opts_keeps_being_ignored_but_warns() -> None:
    rec = Recorder({"Create": {"preset": {"id": "pst_a1b2c3d4e5"}}})
    with pytest.warns(UserWarning, match="CallOptions"):
        client(rec).presets.create(name="x", opts={"idempotency_key": KEY})
    assert rec.requests[0].headers["idempotency-key"] != KEY


@pytest.mark.parametrize(
    ("method", "call"),
    [
        ("ResendEvent", lambda c, o: c.events.resend("evt_1", opts=o)),
        (
            "SendTestWebhook",
            lambda c, o: c.webhook_endpoints.send_test("whe_1", "job.failed", opts=o),
        ),
        ("ReplayEvent", lambda c, o: c.ingest_rules.replay_event("sev_1", opts=o)),
        ("Remove", lambda c, o: c.memberships.remove("mem_1", opts=o)),
        ("Duplicate", lambda c, o: c.presets.duplicate(source_id="pst_1", opts=o)),
        ("GenerateInsights", lambda c, o: c.videos.generate_insights(id="vid_1", opts=o)),
        ("GenerateHighlights", lambda c, o: c.videos.generate_highlights(id="vid_1", opts=o)),
        ("TranslateCaptions", lambda c, o: c.videos.translate_captions(id="vid_1", opts=o)),
        ("RestyleCaptions", lambda c, o: c.videos.restyle_captions(id="vid_1", opts=o)),
        ("SettleOutstandingBalance", lambda c, o: c.billing.settle_outstanding_balance(opts=o)),
    ],
)
def test_writes_carry_a_key_and_reuse_it_on_a_retry(method: str, call: Any) -> None:
    lost = httpx.Response(503, json={"code": "unavailable", "message": "lost"})
    rec = Recorder({method: [lost, {}, {}]})
    c = client(rec, max_retries=1)
    call(c, None)
    first, second = (r.headers.get("idempotency-key") for r in rec.requests)
    assert first and first == second
    call(c, CallOptions(idempotency_key=KEY))
    assert rec.requests[2].headers["idempotency-key"] == KEY


@pytest.mark.parametrize(
    ("method", "call"),
    [
        ("CompleteUpload", lambda c, o: c.videos.complete_upload(id="vid_1", opts=o)),
        ("AbortMultipartUpload", lambda c, o: c.videos.abort_multipart_upload(id="v", opts=o)),
        ("SetDefaultCaptionStyle", lambda c, o: c.videos.set_default_caption_style(id="v", opts=o)),
        ("Validate", lambda c, o: c.origins.validate(id="ori_1", opts=o)),
        ("CreatePlaybackToken", lambda c, o: c.videos.create_playback_token(video_id="v", opts=o)),
    ],
)
def test_repeatable_writes_carry_only_the_callers_key(method: str, call: Any) -> None:
    rec = Recorder({method: {}})
    c = client(rec)
    call(c, None)
    assert "idempotency-key" not in rec.requests[0].headers
    call(c, CallOptions(idempotency_key=KEY))
    assert rec.requests[1].headers["idempotency-key"] == KEY


@pytest.mark.parametrize(
    "method",
    ["List", "ListItems", "GetBySlug", "Watch", "Check", "CheckSlug", "RetrieveEvent"]
    + ["Preview", "SummarizeViewerProgress", "ExportMapping", "Test"],
)
def test_reads_are_not_writes(method: str) -> None:
    assert not transport_mod._is_write(method)


@pytest.mark.parametrize("method", ["Listen", "Getaway", "TestifyAll", "BrandNewVerb"])
def test_an_unknown_verb_is_a_write(method: str) -> None:
    assert transport_mod._is_write(method)


# ---- jobs.create ------------------------------------------------------------


def test_jobs_create_uses_the_options_key_in_the_body_too() -> None:
    rec = Recorder({"Create": JOB})
    c = client(rec)
    for _ in range(2):
        c.jobs.create(input_url="https://e.com/a.mp4", opts=CallOptions(idempotency_key=KEY))
    assert [rec.body(i)["idempotency_key"] for i in (0, 1)] == [KEY, KEY]
    assert rec.requests[0].content == rec.requests[1].content


def test_jobs_create_argument_wins_over_the_options_key() -> None:
    rec = Recorder({"Create": JOB})
    client(rec).jobs.create(
        input_url="https://e.com/a.mp4",
        idempotency_key="argument",
        opts=CallOptions(idempotency_key=KEY),
    )
    assert rec.body()["idempotency_key"] == "argument"
    assert rec.requests[0].headers["idempotency-key"] == KEY


def test_jobs_create_argument_wins_over_a_reused_request() -> None:
    rec = Recorder({"Create": JOB})
    c = client(rec)
    request = job_pb2.CreateJobRequest(input_url="https://e.com/a.mp4")
    c.jobs.create(request=request, idempotency_key="first")
    request.input_url = "https://e.com/b.mp4"
    c.jobs.create(request=request, idempotency_key="second")
    assert [rec.body(i)["idempotency_key"] for i in (0, 1)] == ["first", "second"]


def test_jobs_create_repeating_one_request_object_stays_one_job() -> None:
    """A caller's own retry loop around one request object relies on this."""
    rec = Recorder({"Create": JOB})
    c = client(rec)
    request = job_pb2.CreateJobRequest(input_url="https://e.com/a.mp4")
    c.jobs.create(request=request)
    c.jobs.create(request=request)
    assert rec.body(0)["idempotency_key"] == rec.body(1)["idempotency_key"]


def test_jobs_create_shortens_an_options_key_too_long_for_the_body() -> None:
    rec = Recorder({"Create": JOB})
    c = client(rec)
    for _ in range(2):
        c.jobs.create(input_url="https://e.com/a.mp4", opts=CallOptions(idempotency_key="k" * 129))
    first, second = (rec.body(i)["idempotency_key"] for i in (0, 1))
    assert first == second
    assert len(first) <= 128
    assert rec.requests[0].headers["idempotency-key"] == "k" * 129
