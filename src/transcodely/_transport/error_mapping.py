"""Map a Connect-RPC error response (HTTP status + JSON body) to a typed exception."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from typing import Any

from ..errors import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    ConflictError,
    FieldViolation,
    IdempotentReplayError,
    InvalidRequestError,
    NotFoundError,
    PermissionError,
    PreconditionError,
    RateLimitError,
    TranscodelyError,
)


def map_http_error(*, status: int, body: Any, headers: Mapping[str, str]) -> TranscodelyError:
    request_id = _header(headers, "x-request-id")
    parsed = _parse_body(body)
    message = parsed.get("message") or f"HTTP {status}"
    detail = _error_details(parsed.get("details"))
    # The body's ErrorDetails code first; otherwise the stable `error-code`
    # header the API stamps on every error (``limit_exceeded``,
    # ``import_not_found``, ...), which is the only place most refusals carry it.
    code = detail.get("code") or _header(headers, "error-code") or None
    raw_violations = detail.get("field_violations") or detail.get("fieldViolations") or []
    violations = [
        FieldViolation(field=v.get("field", ""), description=v.get("description", ""))
        for v in raw_violations
        if isinstance(v, dict)
    ]
    kwargs = {
        "code": code,
        "type": parsed.get("code"),
        "errors": violations,
        "http_status": status,
        "request_id": request_id,
        "raw": body,
    }

    # Precondition failures are classified on the Connect code in the body: the
    # API's connect-go transport sends failed_precondition as HTTP 400, not 412.
    # 412 stays as a fallback for bodies that carry no Connect code.
    if parsed.get("code") == "failed_precondition":
        return PreconditionError(message, **kwargs)
    if status == 401:
        return AuthenticationError(message, **kwargs)
    if status == 403:
        return PermissionError(message, **kwargs)
    if status == 404:
        return NotFoundError(message, **kwargs)
    if status == 409:
        if _header(headers, "idempotent-replay") == "1":
            return IdempotentReplayError(
                message, resource_ids=_replayed_resource_ids(headers), **kwargs
            )
        return ConflictError(message, **kwargs)
    if status == 412:
        return PreconditionError(message, **kwargs)
    if status == 422:
        return InvalidRequestError(message, **kwargs)
    if status == 429:
        retry_after = _header(headers, "retry-after")
        retry_after_ms: int | None = None
        if retry_after:
            try:
                retry_after_ms = max(0, int(retry_after) * 1000)
            except ValueError:
                retry_after_ms = None
        err = RateLimitError(message, retry_after_ms=retry_after_ms, **kwargs)
        err._rate_limited = is_rate_limit_code(_header(headers, "error-code") or code)
        return err
    if status >= 500:
        return APIError(message, **kwargs)
    if status >= 400:
        return InvalidRequestError(message, **kwargs)
    return APIError(message, **kwargs)


# Connect code -> HTTP status, as the API's unary responses use it. A stream
# reports its errors inside an HTTP 200, so the status has to come from the code.
_CONNECT_CODE_STATUS = {
    "canceled": 499,
    "invalid_argument": 400,
    "deadline_exceeded": 504,
    "not_found": 404,
    "already_exists": 409,
    "permission_denied": 403,
    "resource_exhausted": 429,
    "failed_precondition": 400,
    "aborted": 409,
    "out_of_range": 400,
    "unimplemented": 501,
    "unauthenticated": 401,
    "unavailable": 503,
}


def map_stream_error(end: Mapping[str, Any], headers: Mapping[str, str]) -> TranscodelyError:
    """Map the ``error`` of a Connect end-stream frame to a typed exception.

    ``end`` is the frame's JSON payload. Its ``metadata`` carries what a unary
    error sends as response headers (``error-code``, ``retry-after``), each as
    a list of values. ``headers`` are the stream's own response headers.
    """
    merged = {str(k).lower(): str(v) for k, v in headers.items()}
    metadata = end.get("metadata")
    if isinstance(metadata, dict):
        for name, values in metadata.items():
            if isinstance(values, list) and values:
                merged[str(name).lower()] = ", ".join(str(v) for v in values)
    error = end["error"]
    code = error.get("code") if isinstance(error, dict) else None
    # internal, unknown, data_loss and any code this SDK does not know are 500.
    status = _CONNECT_CODE_STATUS.get(code, 500) if isinstance(code, str) else 500
    return map_http_error(status=status, body=error, headers=merged)


# Headers that end in "-id" but are request/trace ids or belong to proxies and
# CDNs in front of the API, never ids of what a replayed call created.
_NOT_RESOURCE_ID_SUFFIXES = ("request-id", "trace-id", "ray-id")
_NOT_RESOURCE_ID_PREFIXES = ("x-", "cf-", "fly-")
# Printable ASCII without spaces, at most 256 characters. Deliberately wider
# than word characters: storage multipart upload ids look like "2~AbC...".
_RESOURCE_ID_VALUE = re.compile(r"[\x21-\x7e]{1,256}")


def _replayed_resource_ids(headers: Mapping[str, str]) -> dict[str, str]:
    """The ids an ``already_exists`` replay refusal names, as ``{"video_id": ...}``.

    Read only when the ``idempotent-replay: 1`` marker is present. The API
    sends one metadata entry per created resource, named after its field
    with dashes (``video-id``, ``upload-id``); a unary Connect error carries
    metadata as response headers. Request/trace ids and proxy or CDN headers
    are skipped, as are values that do not look like an id.
    """
    if _header(headers, "idempotent-replay") != "1":
        return {}
    items = getattr(headers, "items", None)
    if not callable(items):
        return {}
    ids: dict[str, str] = {}
    for name, value in items():
        key = str(name).lower()
        if (
            not key.endswith("-id")
            or key.endswith(_NOT_RESOURCE_ID_SUFFIXES)
            or key.startswith(_NOT_RESOURCE_ID_PREFIXES)
        ):
            continue
        text = str(value)
        if _RESOURCE_ID_VALUE.fullmatch(text):
            ids[key.replace("-", "_")] = text
    return ids


def is_rate_limit_code(code: str | None) -> bool:
    """Whether a 429's error code names a rate limit rather than a quota refusal.

    The API answers both with 429 (Connect ``resource_exhausted``). A rate
    limit clears by waiting: no code, the generic ``resource_exhausted``
    fallback, or any code naming a rate limit (``watch_rate_limited``,
    ``webhook_test_rate_limit``, ``rate_limit_error``, ``target_rate_limited``).
    Every other code is a quota refusal (``limit_exceeded``,
    ``queue_limit_exceeded``, ``free_trial_unavailable_today``, ...) that waiting
    does not clear, so a code this SDK does not know defaults to not retried.
    """
    if not code or code == "resource_exhausted":
        return True
    return "rate_limit" in code


# Anything URL-shaped: scheme://... up to whitespace or a quote. Presigned
# storage URLs carry their signature in the query string, and httpx embeds the
# request URL in some exception messages.
_URL_RE = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*://[^\s'\"<>]+")


def redact_urls(text: str) -> str:
    """``text`` with every URL in it replaced by ``<url redacted>``."""
    return _URL_RE.sub("<url redacted>", text)


def sanitized_cause(exc: BaseException) -> BaseException:
    """A copy of an HTTP-client exception that is safe to chain and print.

    The copy keeps the exception's class (so ``isinstance`` checks on
    ``__cause__`` still work) and its message with every URL redacted, and
    drops the request (with its URL), the traceback and any chained
    exceptions. A class that cannot be rebuilt from a message alone becomes a
    ``RuntimeError`` naming it.
    """
    message = redact_urls(str(exc))
    try:
        clean = type(exc)(message)
    except Exception:  # noqa: BLE001 — some exception classes need more arguments
        clean = RuntimeError(f"{type(exc).__name__}: {message}")
    if redact_urls(str(clean)) != str(clean) or redact_urls(repr(clean)) != repr(clean):
        clean = RuntimeError(f"{type(exc).__name__}: {message}")
    return clean


def connection_error(cause: BaseException, message: str | None = None) -> APIConnectionError:
    msg = message or str(cause) or "network request failed"
    err = APIConnectionError(msg)
    err.__cause__ = cause
    return err


_ERROR_DETAILS_TYPE = "transcodely.v1.ErrorDetails"


def _error_details(details: Any) -> dict[str, Any]:
    """Return the debug payload of the first ErrorDetails detail, or ``{}``.

    A detail is read when its type names ErrorDetails, or when it has no type
    (bodies that omit it). A detail of any other type, or one that is not an
    object, is skipped, so the error degrades to its message instead of taking
    a foreign detail's fields.
    """
    if not isinstance(details, list):
        return {}
    for d in details:
        if not isinstance(d, dict):
            continue
        typ = d.get("type")
        if (
            typ is None
            or typ == _ERROR_DETAILS_TYPE
            or str(typ).endswith("/" + _ERROR_DETAILS_TYPE)
        ):
            debug = d.get("debug")
            return debug if isinstance(debug, dict) else {}
    return {}


def _parse_body(body: Any) -> dict[str, Any]:
    if isinstance(body, dict):
        return body
    if isinstance(body, (bytes, bytearray)):
        try:
            return json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {"message": body.decode("utf-8", errors="replace")}
    if isinstance(body, str):
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return {"message": body}
    return {}


def _header(headers: Mapping[str, str], key: str) -> str | None:
    # httpx headers are case-insensitive but expose .get with the lowercase form.
    if hasattr(headers, "get"):
        try:
            return headers.get(key) or headers.get(key.title())
        except Exception:  # noqa: BLE001 — headers may be any duck-typed mapping
            return None
    return None
