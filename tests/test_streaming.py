"""Tests for the watch() reconnect + heartbeat-filter wrapper."""

from __future__ import annotations

from collections.abc import Generator, Iterable

import pytest

from transcodely.errors import APIConnectionError, APIError, NotFoundError, RateLimitError
from transcodely.streaming import watch


def _gen(items: Iterable[dict]) -> Generator[dict, None, None]:
    yield from items


def _gen_then_raise(items: Iterable[dict], err: Exception) -> Generator[dict, None, None]:
    yield from items
    raise err


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip the random backoff sleep so tests run instantly."""
    monkeypatch.setattr("transcodely.streaming.time.sleep", lambda _s: None)


class TestWatch:
    def test_yields_events_in_order_when_no_filter(self) -> None:
        events = [
            {"kind": "snapshot", "n": 0},
            {"kind": "update", "n": 1},
            {"kind": "heartbeat", "n": 2},
        ]
        out = list(watch(lambda: _gen(events)))
        assert out == events

    def test_filters_heartbeats_with_predicate(self) -> None:
        events = [
            {"kind": "snapshot", "n": 0},
            {"kind": "heartbeat", "n": 1},
            {"kind": "update", "n": 2},
            {"kind": "heartbeat", "n": 3},
        ]
        out = list(watch(lambda: _gen(events), is_heartbeat=lambda e: e["kind"] == "heartbeat"))
        assert [e["n"] for e in out] == [0, 2]

    def test_include_heartbeats_overrides_filter(self) -> None:
        events = [
            {"kind": "snapshot", "n": 0},
            {"kind": "heartbeat", "n": 1},
        ]
        out = list(
            watch(
                lambda: _gen(events),
                is_heartbeat=lambda e: e["kind"] == "heartbeat",
                include_heartbeats=True,
            )
        )
        assert out == events

    def test_reconnects_on_api_connection_error(self) -> None:
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise APIConnectionError("transient")
            yield {"kind": "snapshot", "n": 99}

        out = list(watch(factory, max_reconnects=3))
        assert out == [{"kind": "snapshot", "n": 99}]
        assert attempts["n"] == 2

    def test_does_not_reconnect_on_non_connection_error(self) -> None:
        def factory() -> Generator[dict, None, None]:
            raise NotFoundError("missing")
            yield  # unreachable, makes this a generator

        with pytest.raises(NotFoundError):
            list(watch(factory))

    def test_gives_up_after_max_reconnects(self) -> None:
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            raise APIConnectionError("down")
            yield  # unreachable

        with pytest.raises(APIConnectionError):
            list(watch(factory, max_reconnects=2))
        assert attempts["n"] == 3  # initial + 2 reconnects

    def test_reconnects_after_partial_stream_then_failure(self) -> None:
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            if attempts["n"] == 1:
                yield from _gen_then_raise(
                    [{"kind": "snapshot", "n": 0}, {"kind": "update", "n": 1}],
                    APIConnectionError("dropped mid-stream"),
                )
                return
            yield {"kind": "snapshot", "n": 2}

        out = list(watch(factory))
        assert [e["n"] for e in out] == [0, 1, 2]


class TestReconnectBudget:
    """``max_reconnects`` counts failures in a row, not over the whole watch."""

    def _dropping(self, drops: int, item: dict) -> tuple[dict, object]:
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            yield {**item, "n": attempts["n"]}
            if attempts["n"] <= drops:
                raise APIConnectionError("dropped")

        return attempts, factory

    def test_a_received_event_resets_the_count(self) -> None:
        attempts, factory = self._dropping(12, {"kind": "update"})
        out = list(watch(factory, max_reconnects=5))
        assert attempts["n"] == 13
        assert len(out) == 13

    def test_a_filtered_heartbeat_resets_it_too(self) -> None:
        attempts, factory = self._dropping(12, {"kind": "heartbeat"})
        out = list(watch(factory, is_heartbeat=lambda e: e["kind"] == "heartbeat"))
        assert attempts["n"] == 13
        assert out == []

    def test_zero_still_means_never_reconnect(self) -> None:
        attempts, factory = self._dropping(1, {"kind": "update"})
        with pytest.raises(APIConnectionError):
            list(watch(factory, max_reconnects=0))
        assert attempts["n"] == 1

    @pytest.mark.parametrize(
        "error",
        [APIError("busy", http_status=503), RateLimitError("slow down", http_status=429)],
    )
    def test_reconnects_on_a_temporary_api_error(self, error: Exception) -> None:
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise error
            yield {"kind": "snapshot"}

        assert list(watch(factory)) == [{"kind": "snapshot"}]
        assert attempts["n"] == 2

    def test_does_not_reconnect_on_a_quota_refusal(self) -> None:
        refusal = RateLimitError("limit reached", http_status=429, code="limit_exceeded")
        refusal._rate_limited = False
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            raise refusal
            yield  # unreachable

        with pytest.raises(RateLimitError):
            list(watch(factory))
        assert attempts["n"] == 1

    def test_waits_as_long_as_retry_after_asks(self, monkeypatch: pytest.MonkeyPatch) -> None:
        slept: list[float] = []
        monkeypatch.setattr("transcodely.streaming.time.sleep", slept.append)
        attempts = {"n": 0}

        def factory() -> Generator[dict, None, None]:
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise RateLimitError("slow down", http_status=429, retry_after_ms=7000)
            yield {"kind": "snapshot"}

        list(watch(factory))
        assert slept == [7.0]
