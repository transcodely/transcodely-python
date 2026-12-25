"""Typed exception hierarchy for the Transcodely SDK.

Every exception raised by SDK methods inherits from :class:`TranscodelyError`,
so ``except TranscodelyError`` plus ``isinstance`` checks is enough for typed
error handling. Mirrors the TypeScript and Go SDK error classes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FieldViolation:
    """A field-level validation violation from an :class:`InvalidRequestError`."""

    field: str
    description: str


class TranscodelyError(Exception):
    """Base class for every Transcodely SDK exception.

    ``request_id`` is the API's id for the failed request (the
    ``X-Request-Id`` response header, ``req_`` plus 16 characters today).
    Treat it as an opaque string: log it and quote it to support, but do not
    parse it. It is ``None`` when no response arrived (a connection error).
    """

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        type: str | None = None,
        errors: list[FieldViolation] | None = None,
        http_status: int | None = None,
        request_id: str | None = None,
        raw: Any = None,
    ) -> None:
        super().__init__(message)
        self.code: str | None = code
        self.type: str | None = type
        self.errors: list[FieldViolation] = errors or []
        self.http_status: int | None = http_status
        self.request_id: str | None = request_id
        self.raw: Any = raw

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(message={super().__str__()!r}, code={self.code!r}, "
            f"http_status={self.http_status!r}, request_id={self.request_id!r})"
        )


class APIConnectionError(TranscodelyError):
    """Network failure: DNS, TLS, connection refused, no HTTP response."""


class APIError(TranscodelyError):
    """5xx server-side error."""


class AuthenticationError(TranscodelyError):
    """401 — invalid, missing, revoked, or expired API key."""


class PermissionError(TranscodelyError):
    """403 — authenticated but lacking permission."""


class NotFoundError(TranscodelyError):
    """404 — entity not found."""


class ConflictError(TranscodelyError):
    """409 — already exists, idempotency conflict, slug taken."""


class IdempotentReplayError(ConflictError):
    """409 ``already_exists`` for a retried write whose first call already succeeded.

    The API replays the first response to a retry with the same
    ``Idempotency-Key``, body and API key. It does not keep a response that
    carried a secret or a signed URL (an upload URL, a playback token, a new
    API key, ...), so such a retry is refused with this error instead.
    ``resource_ids`` names what the first call created, keyed by field
    (``{"video_id": "vid_...", "upload_id": "..."}``); fetch the resource by
    that id rather than creating it again. It is empty when the key was first
    used by another API key of the same app.
    """

    def __init__(
        self,
        message: str,
        *,
        resource_ids: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.resource_ids: dict[str, str] = dict(resource_ids or {})


class RateLimitError(TranscodelyError):
    """429 — rate-limited. ``retry_after_ms`` reflects the ``Retry-After`` header."""

    def __init__(
        self,
        message: str,
        *,
        retry_after_ms: int | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.retry_after_ms: int | None = retry_after_ms
        # Whether this 429 is a rate limit (clears by waiting, so the transport
        # retries it) rather than a quota refusal such as ``limit_exceeded``
        # (does not clear by waiting, so it is surfaced after one request).
        # Set by the error mapper from the response's ``error-code`` header.
        self._rate_limited: bool = True


class InvalidRequestError(TranscodelyError):
    """400 / 422 — request body or parameters were invalid."""


class PreconditionError(TranscodelyError):
    """Connect code ``failed_precondition`` (HTTP 400 on the wire).

    The request is valid but the resource or account is in the wrong state, e.g. a
    job that is not cancelable, or a billing refusal such as ``billing_past_due``.
    """


class WebhookError(TranscodelyError):
    """Base class for webhook signature-verification failures.

    Raised by :func:`transcodely.construct_event` /
    :func:`transcodely.verify_signature`. Catch this to handle any verification
    failure, or one of its subclasses to distinguish the cause.
    """


class WebhookSignatureError(WebhookError):
    """The signature header was malformed or no signature matched the body."""


class WebhookTimestampError(WebhookError):
    """The signature timestamp fell outside the allowed tolerance window."""


class WebhookPayloadError(WebhookError):
    """The body was not valid JSON or did not match the event-envelope shape."""


class UploadError(TranscodelyError):
    """A file upload through :meth:`~transcodely.resources.uploads.Uploads.put_file` failed.

    Raised for problems with the bytes themselves rather than with an API call:
    an empty or oversized file, a missing filename, a storage endpoint that
    refused a part after every retry, or a file that changed size while it was
    being read. ``http_status`` is set when the storage endpoint answered with
    an HTTP error. API refusals (billing, validation, permissions) keep their
    own exception classes.
    """


class UploadAlreadyCreatedError(UploadError):
    """:meth:`~transcodely.resources.uploads.Uploads.put_file` lost the response
    to its own create call, and the API had already created the video.

    The SDK retried the create with the same ``Idempotency-Key``. The API does
    not keep a response carrying an upload URL, so it answered with the ids of
    what the first call created instead; no bytes were sent. ``video_id`` (and
    ``upload_id`` for a multipart upload, which has been aborted) name it.
    Delete the video with ``client.videos.delete(video_id)`` or keep it, then
    call ``put_file`` again for a fresh upload. ``__cause__`` is the
    :class:`IdempotentReplayError` the API answered.
    """

    def __init__(
        self,
        message: str,
        *,
        video_id: str | None = None,
        upload_id: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.video_id: str | None = video_id
        self.upload_id: str | None = upload_id


class UploadIncompleteError(UploadError):
    """:meth:`~transcodely.resources.uploads.Uploads.put_file` stored every byte, but
    the call that completes the upload kept failing for a temporary reason.

    Nothing was deleted, so the file need not be sent again. A little later,
    finish it with ``client.videos.complete_multipart_upload(id=err.video_id,
    upload_id=err.upload_id, parts=err.parts)``, or, when ``upload_id`` is
    ``None``, with ``client.videos.complete_upload(id=err.video_id)``. Both are
    safe to repeat. To drop the upload instead, delete the video.

    The error is also an instance of the class the completion call failed with
    (:class:`APIConnectionError`, :class:`APIError` or :class:`RateLimitError`),
    which is its ``__cause__``.
    """

    def __init__(
        self,
        message: str,
        *,
        video_id: str,
        upload_id: str | None = None,
        parts: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.video_id: str = video_id
        self.upload_id: str | None = upload_id
        self.parts: list[dict[str, Any]] = parts or []


class UploadIncompleteConnectionError(UploadIncompleteError, APIConnectionError):
    """:class:`UploadIncompleteError` after a network failure."""


class UploadIncompleteAPIError(UploadIncompleteError, APIError):
    """:class:`UploadIncompleteError` after a 5xx."""


class UploadIncompleteRateLimitError(UploadIncompleteError, RateLimitError):
    """:class:`UploadIncompleteError` after a rate limit."""


class VideoFailedError(TranscodelyError):
    """The video reached a status it will never leave for ``ready``.

    Raised by :meth:`~transcodely.resources.videos.Videos.wait_until_ready` when
    the video is in ``error`` (the message carries the video's
    ``error_message``), or was ``archived`` or ``deleted`` while you waited.
    ``video`` is the last snapshot read and ``status`` its status.
    """

    def __init__(self, message: str, *, video: Any = None, status: str | None = None) -> None:
        super().__init__(message, code="video_failed")
        self.video: Any = video
        self.status: str | None = status


class WaitTimeoutError(TranscodelyError, TimeoutError):
    """:meth:`~transcodely.resources.videos.Videos.wait_until_ready` ran out of time.

    The video is still processing; nothing was canceled. ``video`` is the last
    snapshot read. Also an instance of the built-in :class:`TimeoutError`.
    """

    def __init__(self, message: str, *, video: Any = None) -> None:
        super().__init__(message, code="wait_timeout")
        self.video: Any = video
