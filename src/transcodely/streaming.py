"""Watch-stream wrapper with auto-reconnect and HEARTBEAT filtering."""

from __future__ import annotations

import random
import time
from collections.abc import Callable, Generator
from typing import TypeVar

from ._transport.transport import is_retryable, retry_after_seconds
from .errors import TranscodelyError

T = TypeVar("T")


def watch(
    factory: Callable[[], Generator[T, None, None]],
    *,
    is_heartbeat: Callable[[T], bool] | None = None,
    include_heartbeats: bool = False,
    max_reconnects: int = 5,
) -> Generator[T, None, None]:
    """Wrap a stream factory with reconnect + heartbeat-filter semantics.

    ``factory`` is called once per connection. When it fails with a dropped
    connection, a 5xx or a rate limit we call it again with backoff. Every
    received event (heartbeats included) resets the count, so
    ``max_reconnects`` limits the failures in a row rather than the length of
    the watch. Any other error is raised at once. Watch RPCs are read-only and
    every reconnect starts with a SNAPSHOT event, so resuming is safe.
    """
    attempt = 0
    while True:
        try:
            for event in factory():
                attempt = 0
                if not include_heartbeats and is_heartbeat is not None and is_heartbeat(event):
                    continue
                yield event
            return
        except TranscodelyError as exc:
            attempt += 1
            if attempt > max_reconnects or not is_retryable(exc):
                raise
            delay = retry_after_seconds(exc)
        if delay is None:
            _backoff(attempt)
        else:
            time.sleep(delay)


def _backoff(attempt: int) -> None:
    base = 0.5
    cap = 5.0
    expo = min(cap, base * 2 ** (attempt - 1))
    time.sleep(expo * (0.5 + random.random() * 0.5))
