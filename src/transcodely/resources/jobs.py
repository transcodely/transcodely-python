"""Job resource — create / get / list / cancel / confirm / watch / get_output_download_url."""

from __future__ import annotations

import hashlib
from collections.abc import Generator, Mapping, Sequence
from datetime import datetime
from typing import Any, cast

from .._transport.headers import new_idempotency_key
from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..streaming import watch
from ..v1 import job_pb2
from ._helpers import assign_pagination, fill_from_dict, first_page_offset, resolve_enum

_SERVICE = "transcodely.v1.JobService"

# Longest ``idempotency_key`` the API accepts in a job request.
_MAX_BODY_KEY_LENGTH = 128


def _body_key(opts: CallOptions | None) -> str | None:
    """The job's key for a caller who set one only in ``opts``: the same key, or
    a fixed-length stand-in for one too long for the request field."""
    key = opts.idempotency_key if opts is not None else None
    if not key or len(key) <= _MAX_BODY_KEY_LENGTH:
        return key
    return "sha256_" + hashlib.sha256(key.encode()).hexdigest()


class Jobs:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(
        self,
        input_url: str | None = None,
        outputs: list[Mapping[str, Any]] | None = None,
        *,
        output_origin_id: str | None = None,
        output_path_template: str | None = None,
        managed: bool | None = None,
        input_origin_id: str | None = None,
        input_path: str | None = None,
        input_video_id: str | None = None,
        priority: int | str | None = None,
        delayed_start: bool | None = None,
        webhook_url: str | None = None,
        metadata: Mapping[str, str] | None = None,
        clip: job_pb2.ClipConfig | Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        request: job_pb2.CreateJobRequest | None = None,
        opts: CallOptions | None = None,
    ) -> job_pb2.Job:
        """Create a new transcoding job.

        Keyword arguments mirror the API's snake_case fields. Enum-valued fields —
        ``priority`` here, plus any enum inside ``outputs`` dicts — accept either the
        simplified lowercase string (``"standard"``, ``"h264"``) or the raw proto int.
        Provide inputs via exactly one of: ``input_url`` (direct URL),
        ``input_origin_id`` + ``input_path`` (origin mode), or ``input_video_id``
        (a hosted ``vid_`` video, e.g. to retro-caption it); the server rejects
        more than one. Pass a fully-built ``request=`` to bypass the convenience
        kwargs entirely.

        ``idempotency_key`` names the job: a repeat with the same key and the
        same arguments returns the first job. It defaults to the key in
        ``opts``, else to a new uuid4. With ``request=`` it replaces the key the
        request carries; when both are missing, the generated key is written to
        your request object, so sending that same object again is a retry of the
        same job. Pass a new ``idempotency_key`` (or clear the field) to reuse
        one request object for another job.

        ``output_path_template`` overrides where
        rendered outputs are written within the output origin (e.g.
        ``"videos/{job_id}/{output}"``). Set ``managed=True`` to write outputs to
        Transcodely-managed hosting storage and create a video record; managed apps do
        not require an ``output_origin_id``.

        ``clip`` trims the input to a sub-range before encoding — pass a
        :class:`~transcodely.types.ClipConfig` or a plain dict like
        ``{"start_seconds": 2, "end_seconds": 7}``. It applies job-wide (every output
        and thumbnails/sprites are computed within the range) and reduces cost, since
        billing keys off the produced output duration. Omit ``end_seconds`` (or leave it
        ``0``) to encode through to the end of the input; a range outside the probed
        input duration fails the job at probe time with ``input_clip_out_of_range``.
        """
        if request is None:
            payload: dict[str, Any] = {}
            clip_msg: job_pb2.ClipConfig | None = None
            if isinstance(clip, job_pb2.ClipConfig):
                clip_msg = clip
            elif clip is not None:
                payload["clip"] = dict(clip)
            if input_url is not None:
                payload["input_url"] = input_url
            if input_origin_id is not None:
                payload["input_origin_id"] = input_origin_id
            if input_path is not None:
                payload["input_path"] = input_path
            if input_video_id is not None:
                payload["input_video_id"] = input_video_id
            if output_origin_id is not None:
                payload["output_origin_id"] = output_origin_id
            if output_path_template is not None:
                payload["output_path_template"] = output_path_template
            if managed is not None:
                payload["managed"] = managed
            if outputs:
                payload["outputs"] = list(outputs)
            if priority is not None:
                payload["priority"] = priority
            if delayed_start is not None:
                payload["delayed_start"] = delayed_start
            if webhook_url is not None:
                payload["webhook_url"] = webhook_url
            if metadata:
                payload["metadata"] = dict(metadata)
            req = job_pb2.CreateJobRequest()
            fill_from_dict(req, payload)
            if clip_msg is not None:
                req.clip.CopyFrom(clip_msg)
        else:
            req = request
            if idempotency_key and request.idempotency_key not in ("", idempotency_key):
                # Leave the key the caller's object already carries alone.
                req = job_pb2.CreateJobRequest()
                req.CopyFrom(request)
        if idempotency_key:
            req.idempotency_key = idempotency_key
        elif not req.idempotency_key:
            req.idempotency_key = _body_key(opts) or new_idempotency_key()
        res = self._t.unary(_SERVICE, "Create", req, job_pb2.CreateJobResponse(), opts)
        return res.job

    def get(self, id: str, opts: CallOptions | None = None) -> job_pb2.Job:
        req = job_pb2.GetJobRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, job_pb2.GetJobResponse(), opts).job

    def list(
        self,
        *,
        status: int | str | None = None,
        statuses: Sequence[int | str] | None = None,
        metadata: Mapping[str, str] | None = None,
        app_id: str | None = None,
        input_video_id: str | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        limit: int | None = None,
        offset: int | None = None,
        cursor: str | None = None,
        pagination: Mapping[str, Any] | None = None,
        opts: CallOptions | None = None,
    ) -> Page[job_pb2.Job]:
        """List jobs, newest first, optionally filtered.

        ``status`` / ``statuses`` accept the simplified lowercase string
        (``"processing"``) or the raw ``JobStatus`` int; a non-empty
        ``statuses`` matches any of its values and replaces ``status``.
        ``metadata`` keeps jobs carrying every given pair exactly (at most 10
        pairs). ``created_after`` / ``created_before`` are inclusive.
        ``app_id`` is optional for an API-key caller (the key's own app is
        used). ``input_video_id`` (``vid_...``) keeps the jobs whose input is
        that hosted video (captions, translations, insights, highlight clips
        and re-encodes); a video of another app matches nothing.

        ``limit`` is at most 100 (the API defaults to 20). ``cursor`` starts the
        list at a saved ``next_cursor`` (a bare job id is accepted too);
        ``offset`` skips rows; it is sent with the first page only (the API
        honours it only when no cursor is given), and later pages follow the
        cursor. Pagination
        may also be given as a ``pagination={"limit": ..., "offset": ...,
        "cursor": ...}`` mapping; explicit keyword args take precedence.
        """
        status_value = (
            resolve_enum(status, job_pb2.JobStatus.DESCRIPTOR) if status is not None else None
        )
        statuses_values = [resolve_enum(s, job_pb2.JobStatus.DESCRIPTOR) for s in statuses or []]
        pag = dict(pagination) if pagination else {}
        eff_limit = limit if limit is not None else pag.get("limit")
        eff_offset = offset if offset is not None else pag.get("offset")
        start_cursor = cursor if cursor is not None else pag.get("cursor")

        def fetch(page_cursor: str | None) -> PageContents[job_pb2.Job]:
            req = job_pb2.ListJobsRequest()
            if status_value is not None:
                # resolve_enum returns a plain int; the field is typed as the enum.
                req.status = cast("job_pb2.JobStatus", status_value)
            if statuses_values:
                req.statuses.extend(cast("list[job_pb2.JobStatus]", statuses_values))
            if metadata:
                req.metadata.update(dict(metadata))
            if app_id is not None:
                req.app_id = app_id
            if input_video_id is not None:
                req.input_video_id = input_video_id
            if created_after is not None:
                req.created_after.FromDatetime(created_after)
            if created_before is not None:
                req.created_before.FromDatetime(created_before)
            assign_pagination(
                req.pagination,
                limit=eff_limit,
                cursor=page_cursor,
                offset=first_page_offset(eff_offset, page_cursor, start_cursor),
            )
            res = self._t.unary(_SERVICE, "List", req, job_pb2.ListJobsResponse(), opts)
            return PageContents(
                items=list(res.jobs),
                next_cursor=res.pagination.next_cursor or None,
            )

        return Page(fetch, start_cursor=start_cursor)

    def cancel(self, id: str, opts: CallOptions | None = None) -> job_pb2.Job:
        req = job_pb2.CancelJobRequest(id=id)
        return self._t.unary(_SERVICE, "Cancel", req, job_pb2.CancelJobResponse(), opts).job

    def confirm(self, id: str, opts: CallOptions | None = None) -> job_pb2.Job:
        req = job_pb2.ConfirmJobRequest(id=id)
        return self._t.unary(_SERVICE, "Confirm", req, job_pb2.ConfirmJobResponse(), opts).job

    def get_output_download_url(
        self, job_id: str, output_id: str, opts: CallOptions | None = None
    ) -> job_pb2.GetOutputDownloadUrlResponse:
        """A short-lived download link for one completed output file of a job.

        The job must write to Transcodely-managed storage; a browser following
        the link saves the file (named after the file as it is stored) rather
        than playing it. Returns the whole response: ``.download_url``,
        ``.expires_at`` (one hour by default; call again for a fresh link),
        ``.filename``, ``.content_type``, and ``.size_bytes`` when known. The
        link is a bearer link: do not log or share it. The download is not
        billed.

        Only single-file outputs (mp4, webm, mov, mkv) can be downloaded.
        Raises :class:`~transcodely.PreconditionError` whose ``code`` is
        ``output_not_single_file`` for an HLS, DASH or adaptive output (play it
        through ``JobOutput.signed_url``), ``output_not_completed`` while the
        output has not completed, ``output_not_managed`` when the job writes to
        your own storage, and ``output_deleted`` when the file is no longer
        stored; :class:`~transcodely.NotFoundError` for a job of another app or
        an output that is not one of this job's.
        """
        req = job_pb2.GetOutputDownloadUrlRequest(job_id=job_id, output_id=output_id)
        return self._t.unary(
            _SERVICE,
            "GetOutputDownloadUrl",
            req,
            job_pb2.GetOutputDownloadUrlResponse(),
            opts,
        )

    def watch(
        self,
        id: str,
        *,
        include_heartbeats: bool = False,
        max_reconnects: int = 5,
        opts: CallOptions | None = None,
    ) -> Generator[job_pb2.WatchJobResponse, None, None]:
        """Stream live job state until the job finishes.

        HEARTBEAT events are filtered by default. A dropped or silent
        connection, a 5xx and a rate limit are reconnected with backoff;
        ``max_reconnects`` is how many failures in a row (without an event in
        between) are tolerated before the error is raised.
        """

        def factory() -> Generator[job_pb2.WatchJobResponse, None, None]:
            req = job_pb2.WatchJobRequest(id=id)
            yield from self._t.stream(_SERVICE, "Watch", req, job_pb2.WatchJobResponse, opts)

        yield from watch(
            factory,
            is_heartbeat=lambda e: e.event == job_pb2.WATCH_EVENT_TYPE_HEARTBEAT,
            include_heartbeats=include_heartbeats,
            max_reconnects=max_reconnects,
        )
