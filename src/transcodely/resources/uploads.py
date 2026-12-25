"""``client.uploads``: push a local file to Transcodely hosting in one call.

The API hands out presigned storage URLs but never touches the bytes itself, so
uploading a file is three steps: open an upload, PUT the bytes, tell the API
the bytes landed. :meth:`Uploads.put_file` does all three. A file that fits in
one part goes up as a single PUT; anything larger uses a multipart upload with
several parts in flight, per-part retries with jittered backoff, automatic
re-signing of an expired part URL, and a server-side abort if the upload
cannot finish.
"""

from __future__ import annotations

import functools
import itertools
import os
import random
import threading
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import wait as wait_futures
from dataclasses import dataclass
from datetime import datetime
from typing import IO, Any, TypeVar, Union

import httpx
from google.protobuf import json_format
from google.protobuf.message import Message

from .._transport.error_mapping import sanitized_cause
from .._transport.transport import Transport, is_retryable, retry_after_seconds
from ..errors import (
    APIConnectionError,
    IdempotentReplayError,
    RateLimitError,
    TranscodelyError,
    UploadAlreadyCreatedError,
    UploadError,
    UploadIncompleteAPIError,
    UploadIncompleteConnectionError,
    UploadIncompleteError,
    UploadIncompleteRateLimitError,
)
from ..v1 import video_pb2
from .videos import Videos

__all__ = [
    "DEFAULT_CONCURRENCY",
    "DEFAULT_MAX_RETRIES",
    "DEFAULT_PART_SIZE",
    "DEFAULT_PART_TIMEOUT",
    "DEFAULT_RETRY_BASE_DELAY",
    "MAX_FILENAME_LENGTH",
    "MAX_PARTS",
    "MAX_UPLOAD_SIZE_BYTES",
    "MIN_PART_SIZE",
    "UploadProgress",
    "UploadSource",
    "Uploads",
    "calculate_part_size",
    "calculate_total_parts",
    "content_type_for_filename",
]

#: Smallest part the storage endpoint accepts, except for the final part (5 MiB).
MIN_PART_SIZE = 5 * 1024 * 1024
#: Part size used when the caller does not pick one (25 MiB, the API default).
DEFAULT_PART_SIZE = 25 * 1024 * 1024
#: Hard ceiling on parts per multipart upload.
MAX_PARTS = 10_000
#: Platform upload ceiling enforced by the API (5 GB).
MAX_UPLOAD_SIZE_BYTES = 5_368_709_120
#: ``filename`` is at most 255 characters on every create request.
MAX_FILENAME_LENGTH = 255
#: Parts uploaded at once when the caller does not pick a number.
DEFAULT_CONCURRENCY = 4
#: Retries per part after the first attempt.
DEFAULT_MAX_RETRIES = 4
#: First backoff step in seconds; doubles per retry, jittered, capped at 10 s.
DEFAULT_RETRY_BASE_DELAY = 0.5
#: Seconds one part PUT may take before it counts as a failed attempt.
DEFAULT_PART_TIMEOUT = 300.0

_MAX_RETRY_DELAY = 10.0

_Completed = TypeVar("_Completed", bound=Message)
# Part numbers the API accepts in one GetUploadPartUrls call.
_URL_BATCH_SIZE = 100


def _backoff(stop: threading.Event, seconds: float) -> bool:
    """Wait out a retry delay; returns True early if the upload was stopped.
    Patched by tests so retries do not really wait."""
    return stop.wait(seconds)


class _Stopped(Exception):
    """A lane gave up because another lane failed or the caller interrupted."""


def _storage_client(api_client: httpx.Client) -> httpx.Client:
    """A client for presigned storage PUTs that carries none of the API
    client's default headers, auth or cookies, so a credential set on a custom
    ``http_client`` never reaches the storage host. It reuses the API client's
    connection pool and proxy mounts when they can be read, and is never closed
    on its own: those belong to the API client."""
    transport = getattr(api_client, "_transport", None)
    mounts = getattr(api_client, "_mounts", None)
    if not isinstance(transport, httpx.BaseTransport):
        return httpx.Client(follow_redirects=False)
    client = httpx.Client(transport=transport, follow_redirects=False)
    if isinstance(mounts, dict):
        client._mounts = dict(mounts)
    return client


#: Anything :meth:`Uploads.put_file` can read bytes from: a filesystem path,
#: a bytes-like object, or a binary file object opened for reading.
UploadSource = Union[str, "os.PathLike[str]", bytes, bytearray, memoryview, IO[bytes]]


@dataclass(frozen=True)
class UploadProgress:
    """Progress snapshot, reported once before the first part and once per completed part."""

    uploaded_bytes: int
    total_bytes: int
    parts_completed: int
    total_parts: int
    #: 0 to 100, rounded.
    percent: int


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


def calculate_part_size(file_size: int, requested_part_size: int | None = None) -> int:
    """Part size for a file: the requested size (or the default), never below
    5 MiB, and raised as far as it takes to stay within 10,000 parts."""
    requested = max(
        requested_part_size if requested_part_size is not None else DEFAULT_PART_SIZE,
        MIN_PART_SIZE,
    )
    return max(requested, -(-file_size // MAX_PARTS))


def calculate_total_parts(file_size: int, part_size: int) -> int:
    """Number of parts a file of ``file_size`` bytes splits into at ``part_size``."""
    return max(1, -(-file_size // part_size))


_CONTENT_TYPES = {
    "mp4": "video/mp4",
    "m4v": "video/x-m4v",
    "mov": "video/quicktime",
    "mkv": "video/x-matroska",
    "webm": "video/webm",
    "avi": "video/x-msvideo",
    "wmv": "video/x-ms-wmv",
    "flv": "video/x-flv",
    "mpg": "video/mpeg",
    "mpeg": "video/mpeg",
    "ts": "video/mp2t",
    "m2ts": "video/mp2t",
    "3gp": "video/3gpp",
    "ogv": "video/ogg",
}


def content_type_for_filename(filename: str) -> str:
    """Best-effort MIME type from a filename extension."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return _CONTENT_TYPES.get(ext, "application/octet-stream")


def _is_retryable_status(status: int, can_resign: bool) -> bool:
    """5xx, 429 and 408 are worth another try. A 403 is too, but only on the
    multipart path, where it means the part URL expired and can be re-signed;
    the single PUT has no re-signer, so retrying would hit the same dead URL."""
    if status == 403:
        return can_resign
    return status >= 500 or status in (429, 408)


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------


def _check_filename(name: str | None) -> str:
    if not name:
        raise UploadError(
            "filename is required for this source: pass filename= "
            "(a path, or a file object with a name, supplies it automatically)"
        )
    # The API counts characters (code points), as len() does.
    if len(name) > MAX_FILENAME_LENGTH:
        raise UploadError(
            f"filename is {len(name)} characters; the API accepts at most {MAX_FILENAME_LENGTH}"
        )
    return name


class _Source:
    """Hands out the file's bytes in order. Not thread-safe: callers serialize."""

    def __init__(
        self,
        *,
        total_bytes: int,
        filename: str,
        content_type: str,
        read: Callable[[int], bytes],
        label: str,
        check_overrun: bool,
        close: Callable[[], None] | None = None,
    ) -> None:
        self.total_bytes = total_bytes
        self.filename = filename
        self.content_type = content_type
        self._read = read
        self._label = label
        self._check_overrun = check_overrun
        self._close = close
        self._consumed = 0
        self._cursor = 0

    def _pull(self, want: int) -> bytes:
        chunks: list[bytes] = []
        have = 0
        while have < want:
            chunk = self._read(want - have)
            if not chunk:
                break
            chunks.append(chunk)
            have += len(chunk)
        self._consumed += have
        return b"".join(chunks)

    def _size_error(self) -> UploadError:
        return UploadError(
            f"{self._label} produced {self._consumed} bytes but its size was "
            f"{self.total_bytes} when the upload was opened; it changed while being uploaded"
        )

    def _assert_no_overrun(self) -> None:
        if self._check_overrun and self._pull(1):
            raise self._size_error()

    def read_all(self) -> bytes:
        body = self._pull(self.total_bytes)
        if len(body) != self.total_bytes:
            raise self._size_error()
        self._assert_no_overrun()
        return body

    def next_part(self, part_size: int, total_parts: int) -> tuple[int, bytes] | None:
        if self._cursor >= total_parts:
            self._assert_no_overrun()
            return None
        self._cursor += 1
        part_number = self._cursor
        want = min(part_size, self.total_bytes - (part_number - 1) * part_size)
        body = self._pull(want)
        if len(body) != want:
            raise self._size_error()
        return part_number, body

    def close(self) -> None:
        if self._close is not None:
            self._close()


def _resolve_source(
    source: Any, filename: str | None, content_type: str | None, size_bytes: int | None
) -> _Source:
    if isinstance(source, (str, os.PathLike)):
        path = os.fspath(source)
        name = _check_filename(filename or os.path.basename(path))
        fh = open(path, "rb")  # noqa: SIM115 - closed by _Source.close
        try:
            total = os.fstat(fh.fileno()).st_size
        except BaseException:
            fh.close()
            raise
        return _Source(
            total_bytes=total,
            filename=name,
            content_type=content_type or content_type_for_filename(name),
            read=fh.read,
            label=path,
            check_overrun=False,
            close=fh.close,
        )

    if isinstance(source, (bytes, bytearray, memoryview)):
        view = memoryview(source).cast("B")
        name = _check_filename(filename)
        pos = 0

        def read_view(n: int) -> bytes:
            nonlocal pos
            chunk = bytes(view[pos : pos + n])
            pos += len(chunk)
            return chunk

        return _Source(
            total_bytes=len(view),
            filename=name,
            content_type=content_type or content_type_for_filename(name),
            read=read_view,
            label="the bytes source",
            check_overrun=False,
        )

    if hasattr(source, "read"):
        own_name = getattr(source, "name", None)
        name = _check_filename(
            filename or (os.path.basename(own_name) if isinstance(own_name, str) else None)
        )
        if size_bytes is not None:
            total = size_bytes
        else:
            seekable = getattr(source, "seekable", None)
            if not (callable(seekable) and seekable()):
                raise UploadError(
                    "size_bytes is required for a file object that cannot seek: "
                    "the API needs the total size before the first byte moves"
                )
            start = source.tell()
            total = source.seek(0, os.SEEK_END) - start
            source.seek(start)
        return _Source(
            total_bytes=total,
            filename=name,
            content_type=content_type or content_type_for_filename(name),
            read=source.read,
            label="the file object",
            check_overrun=True,
        )

    raise TypeError(
        "put_file source must be a path, a bytes-like object or a binary file object, "
        f"got {type(source).__name__}"
    )


# ---------------------------------------------------------------------------
# Presigned part URLs
# ---------------------------------------------------------------------------


class _SignedURL:
    """A presigned storage URL, kept out of reprs.

    The URL is a bearer credential. Error trackers record the repr of every
    local on a traceback, so the SDK holds presigned URLs only inside this
    wrapper and unwraps one solely as the argument of the storage request.
    """

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return "<presigned URL>"

    __str__ = __repr__


def _signed_parts(parts: Sequence[video_pb2.UploadPart]) -> list[tuple[int, _SignedURL]]:
    return [(p.part_number, _SignedURL(p.upload_url)) for p in parts if p.upload_url]


class _PartUrls:
    """Lazily resolves presigned part URLs, fetching misses in batches of up to
    100. Lazy because the URLs expire, and a large upload can outlive a batch
    signed at the start. Thread-safe; misses are fetched one batch at a time."""

    def __init__(
        self,
        total_parts: int,
        fetch: Callable[[list[int]], list[tuple[int, _SignedURL]]],
    ) -> None:
        self._total = total_parts
        self._fetch = fetch
        self._cache: dict[int, _SignedURL] = {}
        self._lock = threading.Lock()
        self._fetch_lock = threading.Lock()

    def seed(self, parts: list[tuple[int, _SignedURL]]) -> None:
        with self._lock:
            self._cache.update(parts)

    def invalidate(self, part_number: int) -> None:
        with self._lock:
            self._cache.pop(part_number, None)

    def get(self, part_number: int) -> _SignedURL:
        with self._lock:
            url = self._cache.get(part_number)
        if url is not None:
            return url
        with self._fetch_lock:
            with self._lock:
                url = self._cache.get(part_number)
                if url is not None:
                    return url
                window: list[int] = []
                n = part_number
                while n <= self._total and len(window) < _URL_BATCH_SIZE:
                    if n not in self._cache:
                        window.append(n)
                    n += 1
            self.seed(self._fetch(window))
            with self._lock:
                url = self._cache.get(part_number)
        if url is None:
            raise UploadError(f"no presigned URL returned for part {part_number}")
        return url


# ---------------------------------------------------------------------------
# The uploader
# ---------------------------------------------------------------------------


class Uploads:
    """Upload local files to Transcodely hosting. Reached as ``client.uploads``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport
        self._videos = Videos(transport)
        self._storage: httpx.Client | None = None

    def put_file(
        self,
        source: UploadSource,
        *,
        app_id: str | None = None,
        filename: str | None = None,
        content_type: str | None = None,
        size_bytes: int | None = None,
        title: str | None = None,
        description: str | None = None,
        tags: Sequence[str] | None = None,
        visibility: str | None = None,
        preset: str | None = None,
        hover_previews: bool | None = None,
        auto_captions: bool | None = None,
        auto_insights: bool | None = None,
        highlights: Mapping[str, Any] | Message | None = None,
        source_pinned: bool | None = None,
        processing: str | int | None = None,
        expires_at: datetime | str | None = None,
        part_size: int | None = None,
        concurrency: int = DEFAULT_CONCURRENCY,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry_base_delay: float = DEFAULT_RETRY_BASE_DELAY,
        part_timeout: float | None = DEFAULT_PART_TIMEOUT,
        on_progress: Callable[[UploadProgress], None] | None = None,
    ) -> video_pb2.Video:
        """Upload a file and return the hosted video it created.

        The transcode starts as soon as the upload completes, so the returned
        video is already ``processing``. Wait for it with
        :meth:`~transcodely.resources.videos.Videos.wait_until_ready`. With
        ``processing="none"`` nothing is encoded and the video is returned in
        status ``uploaded``, ready to be a job's ``input_video_id``.

        Args:
            source: A filesystem path, a bytes-like object, or a binary file
                object opened for reading. A path or a file object's ``name``
                supplies ``filename``; a file object that cannot seek needs
                ``size_bytes``. A file object you pass is read from its current
                position and is not closed.
            app_id: App the video is created under. Optional for an API key
                (the key's own app is used); a different app's id is refused
                with ``permission_denied``.
            filename: Required for bytes, and for a file object without a name.
            content_type: Inferred from the filename extension when omitted.
            size_bytes: Required only for a file object that cannot seek.
            title, description, tags, visibility, preset, hover_previews,
            auto_captions, auto_insights, highlights, source_pinned: Passed to
                the create call unchanged; see ``videos.create_upload``.
                ``auto_insights`` and ``highlights`` are billed (see the
                pricing page); a pinned source is billed as hosted storage.
            processing: ``"auto"`` (the default) encodes the video for playback
                when the upload completes; ``"none"`` stores the file and
                encodes nothing. ``"none"`` cannot be combined with ``preset``,
                ``hover_previews``, ``auto_captions``, ``auto_insights`` or
                ``highlights``, and needs a ``video/*`` or ``audio/*`` content
                type (or ``application/octet-stream``). The stored source is
                deleted after the platform's default source retention
                (currently at most 7 days) unless ``source_pinned=True``,
                which is billed as retained storage.
            expires_at: Delete the whole video at, or within about an hour
                after, this time (a ``datetime``,
                naive taken as UTC, or an RFC 3339 string), as
                ``videos.delete`` would. Between one hour and 3650 days ahead.
            part_size: Bytes per part. Raised to at least 5 MiB, and further if
                10,000 parts would not cover the file. Default 25 MiB. A file
                that fits in one part is sent as a single PUT.
            concurrency: Parts in flight at once. Default 4.
            max_retries: Retries per part, and of the call that completes the
                upload, after the first attempt. Default 4.
                Network failures, 5xx, 408 and 429 are retried; an expired part
                URL (403) is re-signed and retried on the multipart path.
            retry_base_delay: First backoff step in seconds. Default 0.5.
            part_timeout: Seconds one part PUT may take. Default 300.
            on_progress: Called with an :class:`UploadProgress` before the
                first part and after each part lands (per part, not per byte).
                Calls never overlap, but may come from a worker thread.

        Raises:
            ValueError: A numeric option is out of range (negative
                ``max_retries``, ``concurrency`` below 1, ...).
            UploadError: The file is empty or over 5 GB, the filename is
                missing or too long, the file changed size while being read, or
                a part failed after every retry. A failed multipart upload is
                aborted server-side first, once every part in flight has
                settled. When one part fails (or on Ctrl-C) the other parts
                stop taking new work and cut their retry waits short.
            UploadAlreadyCreatedError: The response to the create call was
                lost and the SDK's retry found the video already created; its
                ``video_id`` (and ``upload_id``) name what exists, so you can
                delete it or keep it. No bytes were sent.
            UploadIncompleteError: Every byte is stored but completing the
                upload kept failing for a temporary reason. Nothing is deleted;
                its ``video_id``, ``upload_id`` and ``parts`` let you finish it.
            TranscodelyError: An API call was refused (billing, validation,
                permissions); see the error classes.
        """
        _validate_numbers(
            size_bytes=size_bytes,
            part_size=part_size,
            concurrency=concurrency,
            max_retries=max_retries,
            retry_base_delay=retry_base_delay,
            part_timeout=part_timeout,
        )
        src = _resolve_source(source, filename, content_type, size_bytes)
        try:
            total = src.total_bytes
            if total <= 0:
                raise UploadError("refusing to upload an empty file (0 bytes)")
            if total > MAX_UPLOAD_SIZE_BYTES:
                raise UploadError(f"file is {total} bytes, over the 5 GB platform upload ceiling")

            psize = calculate_part_size(total, part_size)
            total_parts = calculate_total_parts(total, psize)
            report = _progress_reporter(on_progress, total, total_parts)
            report(0, 0)

            meta: dict[str, Any] = {
                "filename": src.filename,
                "content_type": src.content_type,
                "size_bytes": total,
            }
            optional: dict[str, Any] = {
                "app_id": app_id,
                "title": title,
                "description": description,
                "tags": list(tags) if tags is not None else None,
                "visibility": visibility,
                "preset": preset,
                "hover_previews": hover_previews,
                "auto_captions": auto_captions,
                "auto_insights": auto_insights,
                "highlights": (
                    json_format.MessageToDict(highlights, preserving_proto_field_name=True)
                    if isinstance(highlights, Message)
                    else highlights
                ),
                "source_pinned": source_pinned,
                "processing": processing,
                "expires_at": expires_at,
            }
            meta.update({k: v for k, v in optional.items() if v is not None})

            retry = _RetryPolicy(max_retries, retry_base_delay, part_timeout)
            if total_parts == 1:
                return self._single(src, meta, retry, report)
            return self._multipart(src, meta, psize, total_parts, concurrency, retry, report)
        finally:
            src.close()

    # ---- single PUT ---------------------------------------------------------

    def _single(
        self,
        src: _Source,
        meta: dict[str, Any],
        retry: _RetryPolicy,
        report: Callable[[int, int], None],
    ) -> video_pb2.Video:
        body = src.read_all()
        video_id, upload_url = self._open_single(meta)
        self._attempt(1, lambda: upload_url, None, body, src.content_type, retry, threading.Event())
        report(src.total_bytes, 1)
        done = self._complete(
            lambda: self._videos.complete_upload(id=video_id), retry, video_id=video_id
        )
        if not done.HasField("video"):
            raise UploadError("CompleteUpload returned no video")
        return done.video

    def _open_single(self, meta: dict[str, Any]) -> tuple[str, _SignedURL]:
        """CreateUpload, returning the video id and the wrapped upload URL. The
        response (which holds the URL in the clear) never outlives this frame."""
        try:
            created = self._videos.create_upload(**meta)
        except IdempotentReplayError as exc:
            raise _already_created(exc, multipart=False) from exc
        video_id = created.video.id if created.HasField("video") else ""
        if not video_id:
            raise UploadError("CreateUpload returned no video")
        return video_id, _SignedURL(created.upload_url)

    # ---- multipart ----------------------------------------------------------

    def _multipart(
        self,
        src: _Source,
        meta: dict[str, Any],
        part_size: int,
        total_parts: int,
        concurrency: int,
        retry: _RetryPolicy,
        report: Callable[[int, int], None],
    ) -> video_pb2.Video:
        video_id, upload_id, seeded = self._open_multipart(meta, part_size, total_parts)

        try:
            urls = _PartUrls(
                total_parts,
                lambda numbers: _signed_parts(
                    self._videos.get_upload_part_urls(
                        id=video_id, upload_id=upload_id, part_numbers=numbers
                    ).parts
                ),
            )
            urls.seed(seeded)
            del seeded
            etags = self._upload_parts(
                src, urls, part_size, total_parts, concurrency, retry, report
            )
            parts = [{"part_number": n, "etag": etags[n]} for n in sorted(etags)]
            done = self._complete(
                lambda: self._videos.complete_multipart_upload(
                    id=video_id, upload_id=upload_id, parts=parts
                ),
                retry,
                video_id=video_id,
                upload_id=upload_id,
                parts=parts,
            )
            if not done.HasField("video"):
                raise UploadError("CompleteMultipartUpload returned no video")
            return done.video
        except UploadIncompleteError:
            # Every part is stored and only the last call is missing: aborting
            # would throw the whole transfer away.
            raise
        except BaseException:
            # An incomplete multipart upload holds storage until something
            # aborts it, so always try. The complete call is inside this block
            # on purpose: a refusal there would otherwise strand the upload.
            try:
                self._videos.abort_multipart_upload(id=video_id, upload_id=upload_id)
            except TranscodelyError:
                pass  # the original failure is the one to report
            raise

    def _complete(
        self,
        call: Callable[[], _Completed],
        retry: _RetryPolicy,
        *,
        video_id: str,
        upload_id: str | None = None,
        parts: list[dict[str, Any]] | None = None,
    ) -> _Completed:
        """Run a completion call, retried for longer than other API calls: it is
        safe to repeat, and giving up on it wastes the whole transfer."""
        for attempt in itertools.count():
            try:
                return call()
            except TranscodelyError as exc:
                if not is_retryable(exc):
                    raise
                if attempt >= retry.max_retries:
                    raise _incomplete(exc, video_id, upload_id, parts) from exc
                delay = retry_after_seconds(exc)
            if delay is None:
                delay = min(retry.delay(attempt), _MAX_RETRY_DELAY)
            _backoff(threading.Event(), delay)
        raise AssertionError("unreachable")

    def _open_multipart(
        self, meta: dict[str, Any], part_size: int, total_parts: int
    ) -> tuple[str, str, list[tuple[int, _SignedURL]]]:
        """CreateMultipartUpload, returning the video id, upload id and the
        wrapped part URLs it seeded. The response (which holds the URLs in the
        clear) never outlives this frame."""
        try:
            started = self._videos.create_multipart_upload(
                **meta, total_parts=total_parts, part_size_bytes=part_size
            )
        except IdempotentReplayError as exc:
            err = _already_created(exc, multipart=True)
            if err.video_id and err.upload_id:
                # The first attempt opened a multipart upload this call can
                # never finish (its part URLs are not returned again): free it.
                try:
                    self._videos.abort_multipart_upload(id=err.video_id, upload_id=err.upload_id)
                except TranscodelyError:
                    pass  # the replay is the failure to report
            raise err from exc
        video_id = started.video.id if started.HasField("video") else ""
        upload_id = started.upload_id
        if not video_id or not upload_id:
            raise UploadError("CreateMultipartUpload returned no video or upload id")
        return video_id, upload_id, _signed_parts(started.parts)

    def _upload_parts(
        self,
        src: _Source,
        urls: _PartUrls,
        part_size: int,
        total_parts: int,
        concurrency: int,
        retry: _RetryPolicy,
        report: Callable[[int, int], None],
    ) -> dict[int, str]:
        etags: dict[int, str] = {}
        uploaded = 0
        state_lock = threading.Lock()
        source_lock = threading.Lock()
        # Set by the first lane that fails, so the others stop taking new parts
        # instead of reading the rest of the file into a doomed upload.
        stopped = threading.Event()

        def lane() -> None:
            nonlocal uploaded
            try:
                while not stopped.is_set():
                    with source_lock:
                        plan = src.next_part(part_size, total_parts)
                    if plan is None:
                        return
                    number, body = plan
                    etag = self._attempt(
                        number,
                        functools.partial(urls.get, number),
                        functools.partial(urls.invalidate, number),
                        body,
                        src.content_type,
                        retry,
                        stopped,
                    )
                    with state_lock:
                        etags[number] = etag
                        uploaded += len(body)
                        report(uploaded, len(etags))
            except BaseException:
                stopped.set()
                raise

        lanes = max(1, min(concurrency, total_parts))
        pool = ThreadPoolExecutor(max_workers=lanes, thread_name_prefix="transcodely-upload")
        futures: list[Future[None]] = []
        try:
            futures = [pool.submit(lane) for _ in range(lanes)]
            # Wait for every lane, not just the first failure: aborting while
            # other parts are still in flight could let one land after the
            # abort and recreate the upload the abort exists to remove.
            wait_futures(futures)
        except BaseException:
            stopped.set()
            raise
        finally:
            pool.shutdown(wait=True)
        # Report the failure that stopped the upload, not a lane that merely
        # gave up because of it.
        errors = [e for e in (f.exception() for f in futures) if e is not None]
        for exc in errors:
            if not isinstance(exc, _Stopped):
                raise exc
        if errors:
            raise errors[0]
        return etags

    # ---- one part -----------------------------------------------------------

    def _attempt(
        self,
        part_number: int,
        url: Callable[[], _SignedURL],
        invalidate: Callable[[], None] | None,
        body: bytes,
        content_type: str,
        retry: _RetryPolicy,
        stop: threading.Event,
    ) -> str:
        """PUT one part (or the whole file) with retries; returns the ETag.

        ``invalidate`` is what makes a 403 retryable: it is passed on the
        multipart path, where the URL can be re-signed, and omitted for the
        single PUT, where there is nothing new to try."""
        last: BaseException | None = None
        for attempt in range(retry.max_retries + 1):
            if stop.is_set():
                raise _Stopped(f"part {part_number}: upload stopped")
            try:
                return self._put(url(), body, content_type, retry.timeout)
            except UploadError as exc:
                last = exc
                status = exc.http_status
                if status == 403 and invalidate is not None:
                    invalidate()
                # An UploadError without a status is a local problem (a missing
                # ETag): sending the same bytes again cannot fix it.
                retryable = status is not None and _is_retryable_status(
                    status, invalidate is not None
                )
            except (httpx.HTTPError, httpx.InvalidURL, httpx.StreamError) as exc:
                # Never keep the httpx exception itself: it holds the request,
                # whose URL is the presigned (bearer) storage URL, and some
                # messages embed that URL. Keep a sanitized copy instead.
                last = sanitized_cause(exc)
                retryable = isinstance(exc, httpx.TransportError)
            if not retryable or attempt == retry.max_retries:
                break
            if _backoff(stop, min(retry.delay(attempt), _MAX_RETRY_DELAY)):
                raise _Stopped(f"part {part_number}: upload stopped")

        # Raised outside any except block, so nothing unsanitized is chained.
        if isinstance(last, UploadError):
            raise UploadError(
                f"part {part_number} failed to upload: {last}", http_status=last.http_status
            ) from last
        detail = f"{type(last).__name__}: {last}" if last is not None else "unknown error"
        raise UploadError(f"part {part_number} failed to upload: {detail}") from last

    def _put(self, url: _SignedURL, body: bytes, content_type: str, timeout: float | None) -> str:
        if self._storage is None:
            self._storage = _storage_client(self._t.http_client)
        # Unwrapped only as the argument, so no frame holds the URL in the clear.
        res = self._storage.put(
            url.reveal(), content=body, headers={"content-type": content_type}, timeout=timeout
        )
        if not 200 <= res.status_code < 300:
            if res.status_code == 403:
                message = (
                    "the storage endpoint rejected the upload URL (HTTP 403): it has expired, "
                    "or the file changed size after the upload was opened"
                )
            else:
                message = f"presigned PUT failed with HTTP {res.status_code}"
            raise UploadError(message, http_status=res.status_code)
        etag: str | None = res.headers.get("etag")
        if not etag:
            # No http_status on purpose: the transfer succeeded, so this is not
            # retryable; re-sending the bytes would get the same answer.
            raise UploadError(
                f"the storage endpoint accepted the part (HTTP {res.status_code}) but returned "
                "no ETag header; the upload cannot be completed without it"
            )
        return etag.replace('"', "")


def _already_created(exc: IdempotentReplayError, *, multipart: bool) -> UploadAlreadyCreatedError:
    """The error for a create call the transport retried after its first
    attempt had already created the video (see :class:`UploadAlreadyCreatedError`)."""
    video_id = exc.resource_ids.get("video_id")
    upload_id = exc.resource_ids.get("upload_id") if multipart else None
    created = f"video {video_id}" if video_id else "a video"
    message = (
        f"the upload was already created by an earlier attempt of this call ({created}) "
        "whose response was lost; its upload URL is not returned again, so no bytes were "
        "sent."
    )
    if multipart and upload_id:
        message += " The multipart upload has been aborted."
    message += " Delete the video or keep it, then call put_file again."
    return UploadAlreadyCreatedError(
        message,
        video_id=video_id,
        upload_id=upload_id,
        code="upload_already_created",
        http_status=exc.http_status,
        request_id=exc.request_id,
    )


def _incomplete(
    exc: TranscodelyError, video_id: str, upload_id: str | None, parts: list[dict[str, Any]] | None
) -> UploadIncompleteError:
    """The error for an upload whose bytes are stored but not completed. It keeps
    the class and details of ``exc``, so handlers for either class match."""
    details: dict[str, Any] = {}
    cls: type[UploadIncompleteError] = UploadIncompleteAPIError
    if isinstance(exc, APIConnectionError):
        cls = UploadIncompleteConnectionError
    elif isinstance(exc, RateLimitError):
        cls = UploadIncompleteRateLimitError
        details["retry_after_ms"] = exc.retry_after_ms
    return cls(
        f"every byte of video {video_id} was uploaded, but completing the upload failed: {exc} "
        "(nothing was deleted; complete it later with the ids on this error)",
        video_id=video_id,
        upload_id=upload_id,
        parts=parts,
        code=exc.code,
        type=exc.type,
        errors=exc.errors,
        http_status=exc.http_status,
        request_id=exc.request_id,
        raw=exc.raw,
        **details,
    )


def _validate_numbers(
    *,
    size_bytes: int | None,
    part_size: int | None,
    concurrency: int,
    max_retries: int,
    retry_base_delay: float,
    part_timeout: float | None,
) -> None:
    if size_bytes is not None and size_bytes < 0:
        raise ValueError(f"size_bytes must be 0 or more, got {size_bytes}")
    if part_size is not None and part_size <= 0:
        raise ValueError(f"part_size must be positive, got {part_size}")
    if concurrency < 1:
        raise ValueError(f"concurrency must be at least 1, got {concurrency}")
    if max_retries < 0:
        raise ValueError(f"max_retries must be 0 or more, got {max_retries}")
    if retry_base_delay < 0:
        raise ValueError(f"retry_base_delay must be 0 or more, got {retry_base_delay}")
    if part_timeout is not None and part_timeout <= 0:
        raise ValueError(f"part_timeout must be positive or None, got {part_timeout}")


@dataclass(frozen=True)
class _RetryPolicy:
    max_retries: int
    base_delay: float
    timeout: float | None

    def delay(self, attempt: int) -> float:
        """Jittered wait after failed attempt number ``attempt`` (from 0)."""
        return float(self.base_delay * (2**attempt) * (0.5 + random.random() * 0.5))


def _progress_reporter(
    on_progress: Callable[[UploadProgress], None] | None, total_bytes: int, total_parts: int
) -> Callable[[int, int], None]:
    if on_progress is None:
        return lambda _bytes, _parts: None

    def report(uploaded_bytes: int, parts_completed: int) -> None:
        on_progress(
            UploadProgress(
                uploaded_bytes=uploaded_bytes,
                total_bytes=total_bytes,
                parts_completed=parts_completed,
                total_parts=total_parts,
                percent=(uploaded_bytes * 100 + total_bytes // 2) // total_bytes
                if total_bytes
                else 0,
            )
        )

    return report
