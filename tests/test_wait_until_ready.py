"""Tests for ``client.videos.wait_until_ready`` against an in-process httpx mock."""

from __future__ import annotations

import pytest

from transcodely import (
    NotFoundError,
    TranscodelyError,
    VideoFailedError,
    WaitTimeoutError,
)
from transcodely.resources import videos as videos_mod

from ._wire import Recorder, client, error

VID = "vid_a1b2c3d4e5f6g7"


def video(status: str, **extra: object) -> dict[str, object]:
    return {"video": {"id": VID, "app_id": "app_k1l2m3n4o5", "status": status, **extra}}


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.slept: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    c = Clock()
    monkeypatch.setattr(videos_mod, "_monotonic", c.monotonic)
    monkeypatch.setattr(videos_mod, "_sleep", c.sleep)
    return c


def test_returns_once_ready(clock: Clock) -> None:
    rec = Recorder(
        {
            "Get": [
                video("processing"),
                video("processing"),
                video("ready", playback_url="https://cdn.invalid/v.m3u8"),
            ]
        }
    )
    v = client(rec).videos.wait_until_ready(VID, poll_interval=5)
    assert v.status == "ready"
    assert v.playback_url == "https://cdn.invalid/v.m3u8"
    assert clock.slept == [5, 5]
    assert all(rec.path(i).endswith(".VideoService/Get") for i in range(3))
    assert rec.body(0) == {"id": VID}


def test_already_ready_does_not_sleep(clock: Clock) -> None:
    rec = Recorder({"Get": [video("ready")]})
    client(rec).videos.wait_until_ready(VID)
    assert clock.slept == []


def test_error_status_raises_with_reason(clock: Clock) -> None:
    rec = Recorder(
        {
            "Get": [
                video("processing"),
                video("error", error_message="The source file has no video stream."),
            ]
        }
    )
    with pytest.raises(VideoFailedError) as info:
        client(rec).videos.wait_until_ready(VID)
    err = info.value
    assert isinstance(err, TranscodelyError)
    assert str(err) == f"video {VID} failed to process: The source file has no video stream."
    assert err.status == "error"
    assert err.code == "video_failed"
    assert err.video.id == VID


def test_error_status_without_reason(clock: Clock) -> None:
    rec = Recorder({"Get": [video("error")]})
    with pytest.raises(VideoFailedError, match="no reason was given"):
        client(rec).videos.wait_until_ready(VID)


@pytest.mark.parametrize("status", ["archived", "deleted"])
def test_statuses_that_never_become_ready(clock: Clock, status: str) -> None:
    rec = Recorder({"Get": [video(status)]})
    with pytest.raises(VideoFailedError, match=f"is {status} and will not become ready"):
        client(rec).videos.wait_until_ready(VID)


def test_uploaded_status_never_becomes_ready(clock: Clock) -> None:
    rec = Recorder({"Get": [video("uploaded")]})
    with pytest.raises(VideoFailedError, match="uploaded with processing none") as info:
        client(rec).videos.wait_until_ready(VID)
    assert info.value.status == "uploaded"


def test_timeout(clock: Clock) -> None:
    rec = Recorder({"Get": [video("uploading")] + [video("processing")] * 10})
    with pytest.raises(WaitTimeoutError) as info:
        client(rec).videos.wait_until_ready(VID, timeout=5, poll_interval=2)
    err = info.value
    assert isinstance(err, TimeoutError)
    assert str(err) == f"video {VID} was still processing after 5 s"
    assert err.video.status == "processing"
    # 2 + 2 + the last 1 s that was left, then one final read.
    assert clock.slept == [2, 2, 1]
    assert len(rec.requests) == 4


def test_no_timeout_waits_on(clock: Clock) -> None:
    rec = Recorder({"Get": [video("processing")] * 50 + [video("ready")]})
    v = client(rec).videos.wait_until_ready(VID, timeout=None, poll_interval=60)
    assert v.status == "ready"
    assert len(clock.slept) == 50


def test_api_errors_propagate(clock: Clock) -> None:
    rec = Recorder({"Get": [error(404, "not_found", "video not found")]})
    with pytest.raises(NotFoundError):
        client(rec).videos.wait_until_ready(VID)


@pytest.mark.parametrize("poll_interval", [0, -1, -0.5])
def test_non_positive_poll_interval_is_refused(clock: Clock, poll_interval: float) -> None:
    rec = Recorder({"Get": [video("processing")]})
    with pytest.raises(ValueError, match="poll_interval"):
        client(rec).videos.wait_until_ready(VID, poll_interval=poll_interval)
    assert rec.requests == []


def test_negative_timeout_is_refused(clock: Clock) -> None:
    rec = Recorder({"Get": [video("processing")]})
    with pytest.raises(ValueError, match="timeout"):
        client(rec).videos.wait_until_ready(VID, timeout=-1)
    assert rec.requests == []


def test_uploading_video_waits_out_the_timeout(clock: Clock) -> None:
    rec = Recorder({"Get": [video("uploading")] * 10})
    with pytest.raises(WaitTimeoutError, match="still uploading after 4 s"):
        client(rec).videos.wait_until_ready(VID, timeout=4, poll_interval=2)
