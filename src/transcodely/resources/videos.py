"""Video resource — uploads, get/list/update/delete, watch, usage."""

from __future__ import annotations

import builtins
import time
from collections.abc import Generator, Sequence
from datetime import datetime
from typing import Any, cast

from .._transport.transport import CallOptions, Transport
from ..errors import VideoFailedError, WaitTimeoutError
from ..pagination import Page, PageContents
from ..streaming import watch
from ..v1 import (
    playback_pb2,
    subtitles_pb2,
    video_pb2,
    video_text_track_pb2,
    viewer_progress_pb2,
    viewer_progress_report_pb2,
)
from ._helpers import fill_from_dict, kwargs_options, resolve_enum

_SERVICE = "transcodely.v1.VideoService"

#: Default seconds :meth:`Videos.wait_until_ready` waits before giving up.
DEFAULT_WAIT_TIMEOUT = 1800.0
#: Default seconds between two reads in :meth:`Videos.wait_until_ready`.
DEFAULT_POLL_INTERVAL = 2.0
#: Page size :meth:`Videos.list` sends when none is given (1 to 100; 0 means the API default).
DEFAULT_PAGE_SIZE = 20

# Statuses a video never leaves for "ready". "uploaded" is final: an upload
# made with processing "none" is stored and never encoded.
_NEVER_READY = ("archived", "deleted", "uploaded")

# Patched by tests so waiting does not really sleep.
_sleep = time.sleep
_monotonic = time.monotonic


class Videos:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.CreateUploadResponse:
        req = fill_from_dict(video_pb2.CreateUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "CreateUpload", req, video_pb2.CreateUploadResponse(), kwargs_options(opts)
        )

    def complete_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.CompleteUploadResponse:
        req = fill_from_dict(video_pb2.CompleteUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CompleteUpload",
            req,
            video_pb2.CompleteUploadResponse(),
            kwargs_options(opts),
        )

    def create_from_url(self, *, opts: CallOptions | None = None, **kwargs: Any) -> video_pb2.Video:
        """One-call video ingest from a publicly-reachable http(s) URL.

        No upload step: the API records the video in "processing" and hands
        the URL to the transcoding pipeline. Returns the ``Video`` directly
        (``CreateFromUrlResponse`` carries nothing else) — playback/embed
        URLs populate once it reaches "ready" (watch it or subscribe to
        ``video.ready``).
        """
        req = fill_from_dict(video_pb2.CreateFromUrlRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "CreateFromUrl", req, video_pb2.CreateFromUrlResponse(), kwargs_options(opts)
        ).video

    def create_multipart_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.CreateMultipartUploadResponse:
        req = fill_from_dict(video_pb2.CreateMultipartUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CreateMultipartUpload",
            req,
            video_pb2.CreateMultipartUploadResponse(),
            kwargs_options(opts),
        )

    def get_upload_part_urls(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetUploadPartUrlsResponse:
        req = fill_from_dict(video_pb2.GetUploadPartUrlsRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "GetUploadPartUrls",
            req,
            video_pb2.GetUploadPartUrlsResponse(),
            kwargs_options(opts),
        )

    def get_multipart_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetMultipartUploadResponse:
        """An open multipart upload and the parts the storage bucket already holds.

        Lets a client that lost its state upload only what is missing and then
        complete. ``upload_id`` is optional; the response carries it. An upload
        that is not open (completed, aborted or expired) raises ``NotFoundError``.
        """
        req = fill_from_dict(video_pb2.GetMultipartUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "GetMultipartUpload",
            req,
            video_pb2.GetMultipartUploadResponse(),
            kwargs_options(opts),
        )

    def complete_multipart_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.CompleteMultipartUploadResponse:
        req = fill_from_dict(video_pb2.CompleteMultipartUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CompleteMultipartUpload",
            req,
            video_pb2.CompleteMultipartUploadResponse(),
            kwargs_options(opts),
        )

    def abort_multipart_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.AbortMultipartUploadResponse:
        req = fill_from_dict(video_pb2.AbortMultipartUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "AbortMultipartUpload",
            req,
            video_pb2.AbortMultipartUploadResponse(),
            kwargs_options(opts),
        )

    def get(self, id: str, opts: CallOptions | None = None) -> video_pb2.Video:
        req = video_pb2.GetVideoRequest(id=id)
        return self._t.unary(_SERVICE, "Get", req, video_pb2.GetVideoResponse(), opts).video

    def wait_until_ready(
        self,
        id: str,
        *,
        timeout: float | None = DEFAULT_WAIT_TIMEOUT,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        opts: CallOptions | None = None,
    ) -> video_pb2.Video:
        """Block until the video is ``ready`` and return it.

        Reads the video every ``poll_interval`` seconds (default 2). The
        returned video carries ``playback_url``, ``embed_url`` and the rest of
        the playback surface.

        Call it after the upload has completed (``uploads.put_file`` returns
        then). A video still in ``uploading`` is waiting for its bytes, not
        processing, so waiting on it runs out the whole ``timeout``.

        Args:
            id: The video id (``vid_...``).
            timeout: Seconds to wait in total. Default 1800 (30 minutes).
                ``None`` waits without limit.
            poll_interval: Seconds between two reads, more than 0. Default 2.
            opts: Per-call options for each read.

        Raises:
            ValueError: ``poll_interval`` is 0 or less, or ``timeout`` is negative.
            VideoFailedError: The video is in ``error`` (the message carries its
                ``error_message``), or is ``archived``, ``deleted`` or
                ``uploaded`` (an upload made with ``processing="none"`` is
                never encoded).
            WaitTimeoutError: ``timeout`` passed while the video was still
                processing. Nothing is canceled; call again to keep waiting.
            NotFoundError: No such video in this app.
        """
        if poll_interval <= 0:
            raise ValueError(f"poll_interval must be more than 0 seconds, got {poll_interval}")
        if timeout is not None and timeout < 0:
            raise ValueError(f"timeout must be 0 or more seconds, or None, got {timeout}")
        deadline = None if timeout is None else _monotonic() + timeout
        while True:
            video = self.get(id, opts)
            status = video.status
            if status == "ready":
                return video
            if status == "error":
                reason = video.error_message or "no reason was given"
                raise VideoFailedError(
                    f"video {id} failed to process: {reason}", video=video, status=status
                )
            if status in _NEVER_READY:
                raise VideoFailedError(
                    f"video {id} was uploaded with processing none and will not become ready"
                    if status == "uploaded"
                    else f"video {id} is {status} and will not become ready",
                    video=video,
                    status=status,
                )
            delay = poll_interval
            if deadline is not None:
                remaining = deadline - _monotonic()
                if remaining <= 0:
                    raise WaitTimeoutError(
                        f"video {id} was still {status or 'not ready'} after {timeout:g} s",
                        video=video,
                    )
                delay = min(delay, remaining)
            _sleep(delay)

    def list(
        self,
        *,
        page_size: int | None = None,
        status: str | None = None,
        app_id: str | None = None,
        query: str | None = None,
        tags: Sequence[str] | None = None,
        visibility: str | None = None,
        order_by: int | str | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[video_pb2.Video]:
        """Videos, newest first unless ``order_by`` says otherwise.

        ``page_size`` is 1 to 100 (default 20). ``status`` keeps videos in one
        status (``"ready"``, ``"processing"``, ...). ``app_id`` is optional for
        an API-key caller (the key's own app is used).

        ``query`` (1 to 200 characters) keeps videos whose title, description
        or any tag contains the text, ignoring case; it is matched literally
        (``%`` and ``_`` are not wildcards). ``tags`` keeps videos carrying
        every one of the given tags (at most 20, matched exactly).
        ``visibility`` is ``"public"``, ``"unlisted"`` or ``"private"``.
        ``order_by`` accepts the simplified string (``"created_at_desc"``,
        ``"title_asc"``, ``"duration_desc"``, ``"size_desc"``) or a
        ``VideoListOrder`` value. Servers older than the release that added
        these four filters ignore them and return the list unfiltered, newest
        first.

        Pass a saved ``next_cursor`` (the response's ``next_page_token``) as
        ``cursor`` to resume a walk; a cursor is valid only with the same
        filters and ``order_by`` it was issued for.
        """
        size = DEFAULT_PAGE_SIZE if page_size is None else page_size
        order_value = (
            None
            if order_by is None
            else resolve_enum(order_by, video_pb2.VideoListOrder.DESCRIPTOR)
        )
        tag_list = builtins.list(tags or [])

        def fetch(page_cursor: str | None) -> PageContents[video_pb2.Video]:
            req = video_pb2.ListVideosRequest(page_size=size)
            if status is not None:
                req.status = status
            if app_id is not None:
                req.app_id = app_id
            if query is not None:
                req.query = query
            if tag_list:
                req.tags.extend(tag_list)
            if visibility is not None:
                req.visibility = visibility
            if order_value is not None:
                # resolve_enum returns a plain int; the field is typed as the enum.
                req.order_by = cast("video_pb2.VideoListOrder", order_value)
            if page_cursor:
                req.page_token = page_cursor
            res = self._t.unary(_SERVICE, "List", req, video_pb2.ListVideosResponse(), opts)
            return PageContents(items=list(res.videos), next_cursor=res.next_page_token or None)

        return Page(fetch, start_cursor=cursor)

    def get_source_download_url(
        self, id: str, opts: CallOptions | None = None
    ) -> video_pb2.GetSourceDownloadUrlResponse:
        """A short-lived download link for the video's original source file.

        The file is exactly as it was uploaded or ingested, available while
        Transcodely still stores it (the app's retention window after the
        video is ready, or as long as the video is pinned). Returns the whole
        response: ``.download_url``, ``.expires_at`` (one hour by default; call
        again for a fresh link), and ``.size_bytes`` / ``.content_type`` when
        known. The link is a bearer link: do not log or share it. The download
        is not billed.

        Raises :class:`~transcodely.PreconditionError` when there is no
        stored source (deleted by retention, never stored by Transcodely, or
        the upload has not completed) and :class:`~transcodely.NotFoundError`
        for a video of another app or organization.
        """
        req = video_pb2.GetSourceDownloadUrlRequest(video_id=id)
        return self._t.unary(
            _SERVICE,
            "GetSourceDownloadUrl",
            req,
            video_pb2.GetSourceDownloadUrlResponse(),
            opts,
        )

    def update(self, *, opts: CallOptions | None = None, **kwargs: Any) -> video_pb2.Video:
        req = fill_from_dict(video_pb2.UpdateVideoRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "Update", req, video_pb2.UpdateVideoResponse(), kwargs_options(opts)
        ).video

    def delete(self, id: str, opts: CallOptions | None = None) -> None:
        req = video_pb2.DeleteVideoRequest(id=id)
        self._t.unary(_SERVICE, "Delete", req, video_pb2.DeleteVideoResponse(), opts)

    def watch(
        self,
        id: str,
        *,
        include_heartbeats: bool = False,
        max_reconnects: int = 5,
        opts: CallOptions | None = None,
    ) -> Generator[video_pb2.WatchVideoResponse, None, None]:
        def factory() -> Generator[video_pb2.WatchVideoResponse, None, None]:
            req = video_pb2.WatchVideoRequest(id=id)
            yield from self._t.stream(_SERVICE, "Watch", req, video_pb2.WatchVideoResponse, opts)

        yield from watch(
            factory,
            is_heartbeat=lambda e: getattr(e, "event", "") == "heartbeat",
            include_heartbeats=include_heartbeats,
            max_reconnects=max_reconnects,
        )

    def get_usage(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetUsageResponse:
        req = fill_from_dict(video_pb2.GetUsageRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "GetUsage", req, video_pb2.GetUsageResponse(), kwargs_options(opts)
        )

    def get_stats(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetStatsResponse:
        """Playback analytics for a single video: plays, watch time, and unique
        viewers per UTC day, plus range totals.

        Pass ``video_id`` (required) and optional ``start_date`` / ``end_date``
        (inclusive, ``YYYY-MM-DD``). Returns the full ``GetStatsResponse`` —
        ``.daily`` holds per-day rows (oldest first, activity-only, no zero-fill)
        and ``.totals`` the range aggregate. Stats are best-effort and roll up
        hourly, so recent activity can lag by up to an hour.
        """
        req = fill_from_dict(video_pb2.GetStatsRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "GetStats", req, video_pb2.GetStatsResponse(), kwargs_options(opts)
        )

    def get_playback_series(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetPlaybackSeriesResponse:
        """Daily playback totals for an app (or every app of the organization).

        Optional kwargs: ``app_id`` (API-key callers may omit it — their key's
        app is used), ``start_date`` / ``end_date`` (inclusive, ``YYYY-MM-DD``
        UTC; default the 30 days ending today, at most 90 days). Returns the
        full ``GetPlaybackSeriesResponse``: ``.daily`` holds one row per UTC
        day, oldest first, zero-filled so it charts as is; ``.totals`` the
        window aggregate; ``.start_date`` / ``.end_date`` the window actually
        used. Same hourly rollup as :meth:`get_stats`, so recent activity can
        lag by up to an hour.
        """
        req = fill_from_dict(video_pb2.GetPlaybackSeriesRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "GetPlaybackSeries",
            req,
            video_pb2.GetPlaybackSeriesResponse(),
            kwargs_options(opts),
        )

    def list_top_videos(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.ListTopVideosResponse:
        """An app's top videos ranked by plays over a date range.

        Optional kwargs: ``app_id`` (API-key callers may omit it — their key's
        app is used), ``start_date`` / ``end_date`` (inclusive, ``YYYY-MM-DD``),
        and ``limit`` (1-100, default 10). Returns the full
        ``ListTopVideosResponse`` — ``.items`` is the ranked list of
        ``TopVideo`` rows (by plays, then watch time, descending).
        """
        req = fill_from_dict(video_pb2.ListTopVideosRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "ListTopVideos", req, video_pb2.ListTopVideosResponse(), kwargs_options(opts)
        )

    def get_seo_markup(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.GetSeoMarkupResponse:
        """Ready-to-paste SEO markup for a hosted video, built for YOUR watch page.

        Pass ``video_id`` and ``watch_url`` (required; the absolute ``https://``
        URL of the page that shows the video), plus optional ``deep_link_param``
        (query parameter your page reads to start at a time, default ``"t"``)
        and ``language`` (ISO 639-2, when the video has several transcripts).
        Returns the full ``GetSeoMarkupResponse``: ``.json_ld`` (schema.org
        VideoObject, with chapter Clip key moments when insights are ready),
        ``.sitemap_entry`` (a video-sitemap ``<url>`` entry) and
        ``.html_fragment`` (server-renderable summary, key points, chapter links
        and the full transcript). Every string is escaped for its context;
        paste it as-is.
        """
        req = fill_from_dict(video_pb2.GetSeoMarkupRequest(), kwargs)
        return self._t.unary(
            _SERVICE, "GetSeoMarkup", req, video_pb2.GetSeoMarkupResponse(), kwargs_options(opts)
        )

    def generate_insights(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> subtitles_pb2.TranscriptInsights:
        """Generate AI insights from a hosted video's existing AI captions.

        Runs the insights pass (title suggestions, summary, key points,
        chapters, questions, key terms, highlights, topics) without
        transcribing again. Pass ``id`` (the ``vid_...`` video, required), plus
        optional ``language`` (ISO 639-2; needed only when the video has several
        AI caption tracks), ``hint`` (free-text guidance, at most 300
        characters) and ``app_id``. Returns the ``TranscriptInsights`` entry in
        ``"pending"``; it also appears on ``video.insights``, and
        ``video.insights.ready`` or ``video.insights.failed`` fires when it
        finishes. Billed EUR 0.05 per video plus EUR 0.005 per minute of source
        at list price (custom pricing may differ; see the pricing page),
        charged only when the insights become ready.

        While an entry for the same video and language is pending, the call
        returns that entry and bills nothing new. A video without AI captions is
        refused with failed_precondition (code ``captions_required``).
        """
        req = fill_from_dict(video_pb2.GenerateInsightsRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "GenerateInsights",
            req,
            video_pb2.GenerateInsightsResponse(),
            kwargs_options(opts),
        ).insights

    def generate_highlights(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> builtins.list[video_pb2.VideoHighlight]:
        """Cut highlight clips from a hosted video around its insights' quotes.

        Pass ``id`` (the ``vid_...`` video, required), plus optional
        ``language`` (ISO 639-2; needed only when the video has ready insights
        in several languages), ``config`` (a dict or ``HighlightsConfig``:
        ``max_count`` 1-10, default 5; ``min_seconds`` default 8;
        ``max_seconds`` default 60; ``padding_seconds`` default 1.5) and
        ``app_id``. Returns the highlights in ``"pending"``; they also appear on
        ``video.highlights``, and ``video.highlights.ready`` (or
        ``video.highlights.failed``, when none could be rendered) fires once
        every one has finished.

        Each clip is its own clip job on the video, billed as its rendered
        (clipped) minutes at your effective encoding rate, with no processing
        fee. While any highlight of the video is pending, the call returns the
        current set and bills nothing new; once all are ready or failed, a new
        call replaces them. A video without ready insights is refused with
        failed_precondition (code ``highlights_require_insights``).
        """
        req = fill_from_dict(video_pb2.GenerateHighlightsRequest(), kwargs)
        return list(
            self._t.unary(
                _SERVICE,
                "GenerateHighlights",
                req,
                video_pb2.GenerateHighlightsResponse(),
                kwargs_options(opts),
            ).highlights
        )

    def translate_captions(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.TranslateCaptionsResponse:
        """Translate a hosted video's existing AI captions into other languages.

        Pass ``id`` (the ``vid_...`` video, required) and ``target_languages``
        (ISO 639-2 codes, 1 to 10, distinct), plus optional ``source_language``
        (needed only when the video has several AI caption tracks),
        ``include_insights`` (default ``True``: ready insights in the source
        language are translated too and appear as one more ``video.insights``
        entry per language) and ``app_id``. Creates one captions-only job on
        the video that writes, per target language, a caption track, its
        transcript renditions and (on HLS) a caption rendition in the manifest,
        without transcribing again.

        The response names the job (``job_id``), the normalized
        ``source_language`` and ``target_languages``, ``estimated_fee_eur`` and
        ``in_flight``: targets an earlier, still-running job already carries,
        which are not requested again. Billed as the ``captions_translation``
        fee, EUR 0.02 per source minute per language (at least EUR 0.05 per language), only for languages
        actually delivered. A video without AI captions is refused with
        failed_precondition (code ``captions_required``); deployments without
        the feature refuse it with ``parameter_unsupported``.
        """
        req = fill_from_dict(video_pb2.TranslateCaptionsRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "TranslateCaptions",
            req,
            video_pb2.TranslateCaptionsResponse(),
            kwargs_options(opts),
        )

    def restyle_captions(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.RestyleCaptionsResponse:
        """Re-cut a hosted video's existing AI captions into a new cue style.

        Pass ``id`` (the ``vid_...`` video, required), plus optional
        ``language`` (needed only when the video has several AI caption
        tracks), ``cue_style`` (a dict such as ``{"preset": "compact"}`` or
        ``{"max_lines": 1}``; when absent, or for the limits it leaves unset,
        the app's default cue style is used, else ``standard``) and ``app_id``.
        The words and their timings come from the track's stored transcript,
        so nothing is transcribed again; only their grouping into cues changes.

        Creates a captions-only job on the video (``job_id`` in the response,
        with ``video_id``, the normalized ``language``, the resolved
        ``cue_style`` and its ``style_variant``). A language keeps one caption
        track per style (``VideoTextTrack.style_variant``): when it has no
        track in the requested style yet the job adds one next to the existing
        styles (``adds_variant`` in the response), not the default unless
        ``make_default=True``; otherwise that style's track is re-cut in place.
        Insights are kept; translations keep their old cues until translated
        again.
        Free: no captions, translation or processing fee. Refused with
        failed_precondition (code ``captions_required``,
        ``insights_transcript_unavailable`` or ``captions_job_in_flight``) when
        there is nothing to restyle or a captions job of that language is still
        running.
        """
        req = fill_from_dict(video_pb2.RestyleCaptionsRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "RestyleCaptions",
            req,
            video_pb2.RestyleCaptionsResponse(),
            kwargs_options(opts),
        )

    def set_default_caption_style(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.Video:
        """Make another of a language's caption styles its default.

        Pass ``id`` (the ``vid_...`` video), ``language`` (ISO 639-2) and
        ``style_variant`` (``"compact"``, ``"standard"`` or ``"long"``), plus
        optional ``app_id``. The default style is the one players select for
        the language and the one labelled with the language name alone
        (``VideoTextTrack.is_default``); the previous default stays available
        under "<language> (<style>)". For a video that streams as HLS the
        master playlist is rewritten and purged from the CDN. Translations of
        the language become stale (``VideoTextTrack.stale``) until translated
        again. Free. Returns the video with its text tracks as they are now.

        Setting the current default again succeeds and changes nothing.
        Refused with not_found when the video has no AI caption track of that
        language in that style, with failed_precondition (code
        ``captions_job_in_flight``) while a captions job of the language is
        running, and with unavailable (code ``translation_busy`` or
        ``caption_manifest_busy``) when the same request can be retried after
        a few seconds.
        """
        req = fill_from_dict(video_pb2.SetDefaultCaptionStyleRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "SetDefaultCaptionStyle",
            req,
            video_pb2.SetDefaultCaptionStyleResponse(),
            kwargs_options(opts),
        ).video

    def delete_caption_style(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.Video:
        """Remove one style of a language's AI captions.

        Pass ``id`` (the ``vid_...`` video), ``language`` (ISO 639-2) and
        ``style_variant`` (``"compact"``, ``"standard"`` or ``"long"``), plus
        optional ``app_id``. Removes the caption track, its entry in the
        video's HLS master playlist (purged from the CDN) and its files. The
        language's default style cannot be removed, which also keeps a
        language's only style: make another style the default first with
        ``set_default_caption_style``. Free. Returns the video with its text
        tracks as they are now.

        Refused with not_found when the video has no AI caption track of that
        language in that style, with invalid_argument (code
        ``parameter_invalid``) when that track is the language's default, and
        with the same ``captions_job_in_flight``, ``translation_busy`` and
        ``caption_manifest_busy`` refusals as ``set_default_caption_style``.
        """
        req = fill_from_dict(video_pb2.DeleteCaptionStyleRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "DeleteCaptionStyle",
            req,
            video_pb2.DeleteCaptionStyleResponse(),
            kwargs_options(opts),
        ).video

    def create_text_track(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.CreateTextTrackResponse:
        """Attach a caption file you already have (SubRip or WebVTT) to a hosted video.

        Pass ``video_id`` (the ``vid_...`` video), ``language`` (e.g. ``"en"``
        or ``"pt-BR"``) and ``source``: ``{"url": "https://..."}`` to have the
        file fetched during the call, or ``{"upload": {"size_bytes": n}}`` to
        upload it yourself. Optional: ``kind`` (``"subtitles"``, the default,
        or ``"captions"``), ``label``, ``replace`` (replace an uploaded track of
        the same language and kind) and ``app_id``. Free. The video may be
        ready or still processing; the app's managed hosting must be on.

        Returns the whole response. With ``source.url`` the ``text_track`` is
        ``"ready"``. With ``source.upload`` it is ``"processing"`` and the
        response carries ``upload_url`` (signed for exactly ``size_bytes``) and
        ``upload_url_expires_at``: PUT the file there, then call
        :meth:`complete_text_track_upload`.

        Refused with invalid_argument (code ``text_track_invalid``, the message
        says what is wrong and where, or ``text_track_too_large`` over 5 MB),
        already_exists when the video already has an uploaded track of that
        language and kind and ``replace`` is false, failed_precondition when
        managed hosting is off or the video is not ready or processing (or
        ``captions_job_in_flight`` when ``replace`` would remove a track a
        running job reads), and unavailable (``caption_manifest_busy``,
        ``translation_busy``) when the same request can be retried after a few
        seconds.
        """
        req = fill_from_dict(video_text_track_pb2.CreateTextTrackRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CreateTextTrack",
            req,
            video_pb2.CreateTextTrackResponse(),
            kwargs_options(opts),
        )

    def complete_text_track_upload(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.VideoTextTrack:
        """Finish a track created with ``source.upload`` once its file has been PUT.

        Pass ``video_id`` and ``text_track_id`` (the ``trk_...`` track), plus
        optional ``app_id``. The file is read, checked and attached exactly as
        a ``source.url`` file is, and the track is returned ``"ready"``. A
        refused file marks the track ``"failed"`` (see ``failure_message``) and
        raises the same ``text_track_invalid`` or ``text_track_too_large``
        error. A file that was never uploaded is refused with
        failed_precondition (code ``text_track_upload_missing``) and the track
        stays ``"processing"``, so the upload can be retried. Calling it again
        on a ready track returns the track unchanged.
        """
        req = fill_from_dict(video_text_track_pb2.CompleteTextTrackUploadRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CompleteTextTrackUpload",
            req,
            video_pb2.CompleteTextTrackUploadResponse(),
            kwargs_options(opts),
        ).text_track

    def delete_text_track(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> video_pb2.Video:
        """Remove a track attached with :meth:`create_text_track`.

        Pass ``video_id`` and ``text_track_id``, plus optional ``app_id``.
        Removes its entry in the video's HLS master playlist (purged from the
        CDN), the track and its files. Free. Only uploaded tracks
        (``VideoTextTrack.uploaded``) can be removed here; AI caption styles
        are removed with :meth:`delete_caption_style`. Returns the video with
        its text tracks as they are now.

        Refused with not_found (code ``text_track_not_found``) for a track that
        is not an uploaded track of this video, with failed_precondition (code
        ``captions_job_in_flight``) while a running job reads the track, and
        with unavailable (``caption_manifest_busy``, ``translation_busy``) when
        the same request can be retried after a few seconds.
        """
        req = fill_from_dict(video_text_track_pb2.DeleteTextTrackRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "DeleteTextTrack",
            req,
            video_pb2.DeleteTextTrackResponse(),
            kwargs_options(opts),
        ).video

    # ---- Protected playback -------------------------------------------------

    def create_playback_token(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> playback_pb2.CreatePlaybackTokenResponse:
        """Mint a playback token that lets one viewer watch this video in the hosted player.

        Works for every visibility, private included. Call it from your server,
        never from a browser. Pass ``video_id`` (required), plus optional
        ``viewer_id`` (your own opaque id for the viewer, the token's ``sub``:
        1 to 128 characters, no control characters; enables viewer progress;
        not an email address or a name), ``expires_in`` (seconds, 60 to 86400,
        default 14400), ``overlay_text`` (1 to 80 characters drawn over the
        video), ``max_resolution`` (``"480p"`` ... ``"2160p"``) and
        ``complete_at`` (0.1 to 1.0, default 0.9: the share the viewer must
        play before their progress record is completed).

        Returns the whole response: ``.token`` (``"ptk_..."``), ``.expires_at``
        and ``.player_url`` (the player page with the token, ready for an
        iframe ``src``). Tokens are not stored and cannot be revoked one by one:
        rotate the signing key with ``expire_previous_in=0`` instead. The token
        is signed with the app's newest active playback signing key; an app
        without one gets a key created first (its secret is never shown).

        To sign tokens without a network call, use
        :func:`transcodely.sign_playback_token` with a key from
        ``client.playback_signing_keys.create``. The response is a generated
        protobuf message whose ``str()`` prints the token: do not log it.
        """
        req = fill_from_dict(playback_pb2.CreatePlaybackTokenRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CreatePlaybackToken",
            req,
            playback_pb2.CreatePlaybackTokenResponse(),
            kwargs_options(opts),
        )

    # ---- Viewer progress ----------------------------------------------------

    def get_viewer_progress(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> viewer_progress_pb2.ViewerProgress:
        """One viewer's progress through one video in the hosted player.

        Pass ``video_id`` and ``viewer_id`` (the ``sub`` of the playback tokens
        you issued for the viewer). Returns the
        :class:`~transcodely.types.ViewerProgress`: ``position_seconds`` (where
        the player resumes), ``played_seconds`` (seconds actually played, each
        part counted once), ``percent_played``, ``complete_threshold``,
        ``completed`` and ``completed_at``. Recorded only for player pages
        opened with a playback token that carries a viewer id. Raises
        :class:`~transcodely.NotFoundError` (code ``viewer_progress_not_found``)
        when nothing has been recorded yet.
        """
        req = fill_from_dict(viewer_progress_pb2.GetViewerProgressRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "GetViewerProgress",
            req,
            viewer_progress_pb2.GetViewerProgressResponse(),
            kwargs_options(opts),
        ).progress

    def list_viewer_progress(
        self,
        *,
        viewer_id: str | None = None,
        video_id: str | None = None,
        tag: str | None = None,
        completed: bool | None = None,
        updated_after: datetime | None = None,
        app_id: str | None = None,
        page_size: int | None = None,
        cursor: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[viewer_progress_pb2.ViewerProgress]:
        """Progress records in the app, most recently updated first.

        Pass exactly one of ``viewer_id`` (that viewer's records), ``video_id``
        (every viewer's record of that video) or ``tag`` (every viewer's records
        of the videos carrying the tag, at most 200 videos). ``completed`` and
        ``updated_after`` narrow the list; ``page_size`` is 1 to 100 (default
        20). Pass a saved ``next_cursor`` as ``cursor`` to resume a walk. A
        record a viewer is still playing moves to the front when it is
        updated, so it can appear twice or be missed during one walk; for a
        consistent copy of many records use :meth:`create_progress_export`.
        """

        def fetch(cursor: str | None) -> PageContents[viewer_progress_pb2.ViewerProgress]:
            req = viewer_progress_pb2.ListViewerProgressRequest()
            if viewer_id is not None:
                req.viewer_id = viewer_id
            if video_id is not None:
                req.video_id = video_id
            if tag is not None:
                req.tag = tag
            if completed is not None:
                req.completed = completed
            if updated_after is not None:
                req.updated_after.FromDatetime(updated_after)
            if app_id is not None:
                req.app_id = app_id
            if page_size is not None:
                req.page_size = page_size
            if cursor is not None:
                req.page_token = cursor
            res = self._t.unary(
                _SERVICE,
                "ListViewerProgress",
                req,
                viewer_progress_pb2.ListViewerProgressResponse(),
                opts,
            )
            return PageContents(items=list(res.progress), next_cursor=res.next_page_token or None)

        return Page(fetch, start_cursor=cursor)

    def delete_viewer_data(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> viewer_progress_pb2.DeleteViewerDataResponse:
        """Delete every progress record of one viewer in the app, for an erasure request.

        Pass ``viewer_id``, plus optional ``app_id``. Returns the whole response;
        ``.deleted_count`` is how many records were deleted (0 is not an error).
        Works for a suspended app too. Ready progress exports that cover one of
        the viewer's videos are withdrawn (they become ``"expired"``), and
        exports still being built are built again without the viewer. A player
        page still open with a valid playback token can record the viewer again
        until that token expires.
        """
        req = fill_from_dict(viewer_progress_pb2.DeleteViewerDataRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "DeleteViewerData",
            req,
            viewer_progress_pb2.DeleteViewerDataResponse(),
            kwargs_options(opts),
        )

    def summarize_viewer_progress(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> viewer_progress_report_pb2.ViewerProgressSummary:
        """A progress roll-up across a set of videos (a course).

        Pass exactly one of ``tag`` (every video in the app carrying it, at most
        200) or ``video_ids`` (1 to 200), plus optional ``app_id``. Returns the
        :class:`~transcodely.types.ViewerProgressSummary`: ``video_count``,
        ``viewer_count``, ``viewers_completed_all`` and one entry per video
        (``viewers``, ``completed``, ``average_percent_played``). Progress counts
        what was played; it does not measure attention.
        """
        req = fill_from_dict(viewer_progress_report_pb2.SummarizeViewerProgressRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "SummarizeViewerProgress",
            req,
            viewer_progress_report_pb2.SummarizeViewerProgressResponse(),
            kwargs_options(opts),
        ).summary

    def create_progress_export(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> viewer_progress_report_pb2.ProgressExport:
        """Start a CSV export of progress records, built in the background.

        Pass exactly one of ``video_id`` or ``tag``, plus optional
        ``updated_after`` (an RFC 3339 string) and ``app_id``. Returns the
        :class:`~transcodely.types.ProgressExport` in ``"pending"``: poll
        :meth:`get_progress_export` until it is ``"ready"``, then download
        ``download_url``. At most 5 exports per app per hour; a sixth is refused
        with :class:`~transcodely.RateLimitError` (code
        ``progress_export_rate_limited``) after the SDK's automatic retries.
        """
        req = fill_from_dict(viewer_progress_report_pb2.CreateProgressExportRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "CreateProgressExport",
            req,
            viewer_progress_report_pb2.CreateProgressExportResponse(),
            kwargs_options(opts),
        ).export

    def get_progress_export(
        self, id: str, opts: CallOptions | None = None
    ) -> viewer_progress_report_pb2.ProgressExport:
        """Fetch a progress export (``pex_...``).

        While it is ``"ready"`` it carries ``download_url``, valid for one hour
        and made fresh on every call. Treat that link like a password: the file
        holds your viewer ids. The file is deleted 7 days after it was built.
        """
        req = viewer_progress_report_pb2.GetProgressExportRequest(id=id)
        return self._t.unary(
            _SERVICE,
            "GetProgressExport",
            req,
            viewer_progress_report_pb2.GetProgressExportResponse(),
            opts,
        ).export

    def get_free_trial(self, opts: CallOptions | None = None) -> video_pb2.FreeTrial:
        """The caller's organization's free captions trial.

        One video with AI captions and AI insights at no charge. ``status`` is
        ``"available"`` when the next upload or URL-ingest with ``free_trial``
        set will take it, ``"used"`` once a video has (``video_id``; a failed
        trial video hands it back), or ``"unavailable"`` with
        ``unavailable_reason`` saying why. ``max_duration_seconds`` and
        ``max_upload_bytes`` give the trial's limits.
        """
        req = video_pb2.GetFreeTrialRequest()
        return self._t.unary(
            _SERVICE, "GetFreeTrial", req, video_pb2.GetFreeTrialResponse(), opts
        ).free_trial
