"""Hand-rolled Connect-RPC HTTP transport over httpx.

Why not a Connect-Python client library? The ecosystem is sparse and none
expose hooks for swapping the JSON codec, but Transcodely's wire format
requires snake_case + simplified-enum JSON. Owning the transport gives us
end-to-end control with ~250 LoC.

Wire format reference:
  - Unary: POST {base_url}/{service.full_name}/{method.name}
           Content-Type: application/json
           body: JSON-encoded request
  - Server-streaming: same URL, Content-Type: application/connect+json
           body: 5-byte envelope header + JSON payload, repeated
           stream ends with an end-stream frame (flag bit 0x02)
"""

from __future__ import annotations

import random
import re
import struct
import time
from collections.abc import Callable, Generator, Iterable
from dataclasses import dataclass, field
from typing import Any, TypeVar

import httpx
from google.protobuf.message import Message
from typing_extensions import Self

from .._codec import json_codec
from ..errors import RateLimitError, TranscodelyError
from ..version import API_VERSION, DEFAULT_BASE_URL
from .error_mapping import connection_error, map_http_error, map_stream_error, sanitized_cause
from .headers import client_user_agent_json, new_idempotency_key, user_agent

TReq = TypeVar("TReq", bound=Message)
TRes = TypeVar("TRes", bound=Message)


@dataclass
class CallOptions:
    """Per-call overrides, passed as ``opts=`` to a resource method.

    .. code-block:: python

        from transcodely import CallOptions

        client.jobs.cancel("job_a1b2c3d4e5f6", opts=CallOptions(idempotency_key="cancel-123"))

    Every field left at its default keeps the client's setting.

    Attributes:
        timeout: Seconds this call may take, instead of the client's ``timeout``.
            On a ``watch`` it is the longest silence before reconnecting (by
            default the client's ``timeout``, at least 30 seconds).
        max_retries: Automatic retries for this call, instead of the client's.
        idempotency_key: Sent as the ``Idempotency-Key`` header on a write
            (ignored on reads). Without one the SDK generates a key per call
            (except for a few writes that are safe to repeat) and
            reuses it across that call's automatic retries; set your own to make
            a retry from another process or after a restart safe too.
        api_version: ``Transcodely-Version`` for this call only.
        headers: Extra request headers for this call only.
    """

    timeout: float | None = None
    max_retries: int | None = None
    idempotency_key: str | None = None
    api_version: str | None = None
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class LogEvent:
    service: str
    method: str
    duration_ms: int
    attempt: int
    status: int | None = None
    request_id: str | None = None
    error: TranscodelyError | None = None


# First words of the RPCs that only read. Every other RPC, one with a verb added
# later included, is a write: the API applies the same rule to Idempotency-Key.
_READ_VERBS = frozenset(
    {
        "List",
        "Get",
        "Watch",
        "Stream",
        "Search",
        "Count",
        "Check",
        "Retrieve",
        "Preview",
        "Summarize",
        "Export",
        "Test",
    }
)

# Writes that get no automatic Idempotency-Key, because repeating them is
# already safe and a key would make an automatic retry worse: after a lost
# response the API refuses to replay an answer that carried a token or a signed
# URL, and the caller would get a conflict instead of the result. A key the
# caller sets is always sent.
_UNKEYED_WRITES = frozenset(
    {
        "AbortMultipartUpload",
        "CompleteMultipartUpload",
        "CompleteTextTrackUpload",
        "CompleteUpload",
        "CreatePlaybackToken",
        "SetDefaultCaptionStyle",
        "Validate",
    }
)

_FIRST_WORD = re.compile(r"[A-Z][a-z0-9]*")


def _is_read(method_name: str) -> bool:
    word = _FIRST_WORD.match(method_name)
    return word is not None and word[0] in _READ_VERBS


def _is_write(method_name: str) -> bool:
    """Whether every call of this RPC carries an Idempotency-Key."""
    return not _is_read(method_name) and method_name not in _UNKEYED_WRITES


def _idempotency_key(method_name: str, opts: CallOptions) -> str | None:
    if opts.idempotency_key and not _is_read(method_name):
        return opts.idempotency_key
    return new_idempotency_key() if _is_write(method_name) else None


# Least seconds of silence a stream is given before it counts as dead.
_MIN_STREAM_READ_TIMEOUT = 30.0


class Transport:
    """Synchronous transport. ``client.jobs.*`` calls go through this."""

    def __init__(
        self,
        api_key: str,
        *,
        organization_id: str | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        api_version: str | None = None,
        default_headers: dict[str, str] | None = None,
        http_client: httpx.Client | None = None,
        logger: Callable[[LogEvent], None] | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("Transcodely: api_key is required")
        self.api_key = api_key
        self.organization_id = organization_id
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.api_version = api_version or API_VERSION
        self.default_headers = default_headers or {}
        self._client = http_client or httpx.Client(timeout=timeout)
        self._owns_client = http_client is None
        self._logger = logger
        #: The API's id for the most recent request (its ``X-Request-Id``
        #: response header), Stripe-style; ``None`` when that request got no
        #: response. An opaque string: log it, do not parse it. Last writer
        #: wins across threads.
        self.last_request_id: str | None = None
        #: Whether the most recent response was the API replaying the first
        #: response to an earlier call with the same Idempotency-Key
        #: (``Idempotent-Replayed: true``) rather than running the call again.
        #: Last writer wins across threads.
        self.last_idempotent_replayed: bool = False

    @property
    def http_client(self) -> httpx.Client:
        """The underlying HTTP client. ``client.uploads`` sends presigned PUTs through it."""
        return self._client

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    # ---------- unary ----------

    def unary(
        self,
        service_name: str,
        method_name: str,
        request: Message,
        response: TRes,
        opts: CallOptions | None = None,
    ) -> TRes:
        opts = opts or CallOptions()
        url = f"{self.base_url}/{service_name}/{method_name}"
        body = json_codec.serialize(request)
        idempotency_key = _idempotency_key(method_name, opts)

        def attempt_call(attempt: int) -> TRes:
            headers = self._build_headers(opts, "application/json", idempotency_key)
            started = time.monotonic()
            resp = self._post(
                url,
                body,
                headers,
                opts.timeout if opts.timeout is not None else self.timeout,
            )
            self._emit(
                LogEvent(
                    service=service_name,
                    method=method_name,
                    attempt=attempt,
                    duration_ms=int((time.monotonic() - started) * 1000),
                    status=resp.status_code,
                    request_id=self.last_request_id,
                )
            )
            if not (200 <= resp.status_code < 300):
                raise map_http_error(
                    status=resp.status_code,
                    body=_try_json(resp.content),
                    headers=resp.headers,
                )
            return json_codec.deserialize(resp.content, response)

        return self._with_retry(service_name, method_name, opts, attempt_call)

    # ---------- server-streaming ----------

    def stream(
        self,
        service_name: str,
        method_name: str,
        request: Message,
        response_factory: Callable[[], TRes],
        opts: CallOptions | None = None,
    ) -> Generator[TRes, None, None]:
        opts = opts or CallOptions()
        url = f"{self.base_url}/{service_name}/{method_name}"
        headers = self._build_headers(opts, "application/connect+json")
        body = _encode_envelope(0, json_codec.serialize(request))
        failure: BaseException | None = None
        try:
            with self._client.stream(
                "POST",
                url,
                content=body,
                headers=headers,
                timeout=self._stream_timeout(opts),
            ) as resp:
                self._record_response(resp)
                if not (200 <= resp.status_code < 300):
                    text = resp.read()
                    raise map_http_error(
                        status=resp.status_code,
                        body=_try_json(text),
                        headers=resp.headers,
                    )
                for frame in _read_envelopes(resp.iter_bytes()):
                    flags, payload = frame
                    if flags & 0x02:
                        # End-stream frame: payload may carry a JSON `error` block.
                        if not payload:
                            return
                        end = _try_json(payload)
                        if isinstance(end, dict) and end.get("error"):
                            raise map_stream_error(end, resp.headers)
                        return
                    yield json_codec.deserialize(payload, response_factory())
            # A complete stream always says so. Without the end-stream frame the
            # connection was cut, however cleanly the body closed.
            failure = RuntimeError("the connection closed before the end-of-stream frame")
        except httpx.HTTPError as exc:
            # Keep only a sanitized copy (see _post).
            failure = sanitized_cause(exc)
        if failure is not None:
            # Raised outside the except block so the httpx exception is not
            # chained as __context__.
            self._record_response(None)
            raise connection_error(failure)

    def _stream_timeout(self, opts: CallOptions) -> httpx.Timeout | float | None:
        """``timeout`` bounds connecting and each silence, never the whole stream.

        The API sends a frame every few seconds, so a long silence means a dead
        connection. The client's own timeout may be tuned for short unary
        calls, so it never lowers the silence allowed on a stream.
        """
        if opts.timeout is not None:
            return opts.timeout
        if not isinstance(self.timeout, (int, float)):
            # Built without a timeout, or with an httpx.Timeout: a deliberate choice.
            return self.timeout
        return httpx.Timeout(self.timeout, read=max(self.timeout, _MIN_STREAM_READ_TIMEOUT))

    # ---------- helpers ----------

    def _post(
        self, url: str, body: bytes, headers: dict[str, str], timeout: float | None
    ) -> httpx.Response:
        failure: BaseException | None = None
        try:
            resp = self._client.post(url, content=body, headers=headers, timeout=timeout)
        except httpx.HTTPError as exc:
            # Keep only a sanitized copy: the httpx exception carries the
            # request and its URL, and may embed the URL in its message.
            failure = sanitized_cause(exc)
        if failure is not None:
            # Raised outside the except block so the httpx exception is not
            # chained as __context__.
            self._record_response(None)
            raise connection_error(failure)
        self._record_response(resp)
        return resp

    def _record_response(self, resp: httpx.Response | None) -> None:
        """Remember the request id and replay flag of the latest response
        (``None`` and ``False`` when the request got no response)."""
        if resp is None:
            self.last_request_id = None
            self.last_idempotent_replayed = False
            return
        self.last_request_id = resp.headers.get("x-request-id") or None
        replayed = resp.headers.get("idempotent-replayed") or ""
        self.last_idempotent_replayed = replayed.strip().lower() == "true"

    def _build_headers(
        self,
        opts: CallOptions,
        content_type: str,
        idempotency_key: str | None = None,
    ) -> dict[str, str]:
        headers = {
            "content-type": content_type,
            "connect-protocol-version": "1",
            "authorization": f"Bearer {self.api_key}",
            "user-agent": user_agent(),
            "x-transcodely-client-user-agent": client_user_agent_json(),
            "transcodely-version": opts.api_version or self.api_version,
            "accept": content_type,
        }
        if self.organization_id:
            headers["x-organization-id"] = self.organization_id
        if idempotency_key:
            headers["idempotency-key"] = idempotency_key
        headers.update(self.default_headers)
        headers.update(opts.headers)
        return headers

    def _emit(self, event: LogEvent) -> None:
        if self._logger is not None:
            try:
                self._logger(event)
            except Exception:  # noqa: BLE001, S110 — a caller's logger must never break requests
                pass

    def _with_retry(
        self,
        service: str,
        method: str,
        opts: CallOptions,
        fn: Callable[[int], TRes],
    ) -> TRes:
        max_retries = opts.max_retries if opts.max_retries is not None else self.max_retries
        last_error: BaseException | None = None
        for attempt in range(1, max_retries + 2):
            try:
                return fn(attempt)
            except Exception as exc:
                last_error = exc
                if attempt > max_retries or not is_retryable(exc):
                    raise
                _sleep_backoff(attempt, exc)
        if last_error is not None:
            raise last_error
        raise RuntimeError("unreachable")


def is_retryable(exc: BaseException) -> bool:
    if not isinstance(exc, TranscodelyError):
        return False
    if isinstance(exc, RateLimitError):
        # Rate limits clear by waiting; quota refusals (limit_exceeded,
        # queue_limit_exceeded, ...) do not, so they are never auto-retried.
        return exc._rate_limited
    if exc.__class__.__name__ == "APIConnectionError":
        return True
    return exc.http_status is not None and exc.http_status >= 500


def retry_after_seconds(exc: BaseException) -> float | None:
    """The wait the API asked for (``Retry-After``), or ``None`` for our own backoff."""
    if isinstance(exc, RateLimitError) and exc.retry_after_ms is not None:
        return max(0.0, exc.retry_after_ms / 1000.0)
    return None


def _sleep_backoff(attempt: int, exc: BaseException) -> None:
    delay = retry_after_seconds(exc)
    if delay is not None:
        time.sleep(delay)
        return
    base = 0.25
    cap = 2.0
    expo = min(cap, base * 2 ** (attempt - 1))
    jitter = expo * (0.5 + random.random() * 0.5)
    time.sleep(jitter)


# ---------- Connect envelope helpers ----------


def _encode_envelope(flags: int, payload: bytes) -> bytes:
    return struct.pack(">BI", flags & 0xFF, len(payload)) + payload


def _read_envelopes(stream: Iterable[bytes]) -> Generator[tuple[int, bytes], None, None]:
    buf = bytearray()
    for chunk in stream:
        if chunk:
            buf.extend(chunk)
        while len(buf) >= 5:
            flags = buf[0]
            length = struct.unpack(">I", bytes(buf[1:5]))[0]
            if len(buf) < 5 + length:
                break
            payload = bytes(buf[5 : 5 + length])
            del buf[: 5 + length]
            yield flags, payload
    if buf:
        # Trailing bytes that didn't make a complete frame
        raise connection_error(RuntimeError("stream ended with partial frame"))


def _try_json(data: bytes) -> Any:
    if not data:
        return None
    try:
        import json

        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return data.decode("utf-8", errors="replace")
