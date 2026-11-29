"""Public types for the webhook surface.

Python port of the TypeScript SDK's ``webhooks/types.ts`` — the customer-facing
:class:`Event` shape plus the resource-decoder table shared between the verify
helper (:func:`transcodely.construct_event`) and the ``client.events`` resource
bridge. Both paths converge on the same :class:`Event`, so a ``job.succeeded``
handler behaves identically whether the event arrived over an HTTP delivery or
was pulled from :meth:`Events.retrieve`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Literal

from google.protobuf.message import Message

from ..resources._helpers import fill_from_dict
from ..v1 import app_pb2, import_pb2, job_pb2, subtitles_pb2, video_pb2, viewer_progress_pb2

#: The 27 canonical event types the webhook system can emit, mirroring the API's
#: ``domain.WebhookEventTypes()``. The ``"*"`` wildcard is intentionally absent —
#: it is a subscription value only, never the ``type`` of an emitted event. Used
#: for annotations and documentation; the ``Event.type`` field is a plain ``str``
#: so an older SDK still parses a ``type`` the API has since added (forward
#: compatibility).
EventType = Literal[
    "job.created",
    "job.succeeded",
    "job.failed",
    "job.canceled",
    "job.progress",
    "job.insights.ready",
    "job.insights.failed",
    "output.created",
    "output.ready",
    "output.failed",
    "output.progress",
    "video.uploaded",
    "video.ready",
    "video.failed",
    "video.deleted",
    "video.source_scheduled_for_deletion",
    "video.insights.ready",
    "video.insights.failed",
    "video.highlights.ready",
    "video.highlights.failed",
    "video.viewer.completed",
    "app.created",
    "app.updated",
    "app.spend_limit_warning",
    "app.spend_limit_exceeded",
    "import.completed",
    "import.paused",
]


@dataclass(frozen=True)
class EventRequest:
    """The originating API request that triggered an event, if known."""

    #: Request ID (``req_*``), or ``None`` for events emitted outside a request
    #: scope (worker-callback events like ``job.succeeded`` and every test send).
    id: str | None
    #: Idempotency key the original request carried, or ``None``.
    idempotency_key: str | None


@dataclass(frozen=True, kw_only=True)
class Event:
    """A webhook event, unified across the HTTP delivery envelope and the API.

    ``data`` carries the decoded resource snapshot — a :class:`~transcodely.Job`,
    :class:`~transcodely.JobOutput`, :class:`~transcodely.Video`, or
    :class:`~transcodely.App` for a known resource ``type``, or the raw ``dict``
    for an unrecognized one (forward compatibility). ``import.completed`` and
    ``import.paused`` carry the :class:`~transcodely.Import` (a paused one with
    its ``pause_reason``). ``video.insights.ready``
    and ``video.insights.failed`` carry a :class:`~transcodely.TranscriptInsights`
    entry (requested with ``videos.generate_insights``), not a ``Video``.
    ``video.viewer.completed`` carries the :class:`~transcodely.ViewerProgress`
    record that became completed (``played_seconds``, ``percent_played``,
    ``completed_at``, ...); de-duplicate on ``data.video_id`` + ``data.viewer_id``
    or the event ``id``.

    The two spend-limit events (``app.spend_limit_warning`` and
    ``app.spend_limit_exceeded``) are the exception: they carry a notification
    payload, not a resource snapshot, so ``data`` is the raw ``dict`` with keys
    ``app_id``, ``period_start``, ``period_end`` (RFC 3339 full-dates, UTC),
    ``limit_eur``, ``spent_eur``, ``threshold_pct`` (``80`` or ``100``), and
    ``currency`` (always ``"EUR"``).
    """

    #: Event ID (``evt_*``).
    id: str
    #: Resource discriminator. Always ``"event"``.
    object: str = "event"
    #: API version at emit time (e.g. ``"2026-05-23"``). Frozen for the event's life.
    api_version: str
    #: RFC 3339 UTC timestamp of when the event was created.
    created: str
    #: Event type, e.g. ``"job.succeeded"``. See :data:`EventType`.
    type: str
    #: The decoded resource snapshot (a proto message, or ``dict`` for unknown types).
    data: Any
    #: Delivery attempts still pending across all subscribed endpoints.
    pending_webhooks: int
    #: The originating API request.
    request: EventRequest


#: Alias matching the TypeScript SDK's ``WebhookEvent`` name.
WebhookEvent = Event

Decoder = Callable[[Mapping[str, Any]], Message]

#: Event-type prefix → resource decoder. Shared by ``construct_event`` (verify
#: path; ``data`` arrives pre-parsed) and the ``events`` resource bridge (API
#: path; ``data`` arrives as a JSON string on the proto ``Event``). ``output.``
#: is listed first to make the intent explicit; the prefixes are disjoint.
RESOURCE_DECODERS: list[tuple[str, Decoder]] = [
    ("output.", lambda d: fill_from_dict(job_pb2.JobOutput(), d)),
    ("job.", lambda d: fill_from_dict(job_pb2.Job(), d)),
    ("video.", lambda d: fill_from_dict(video_pb2.Video(), d)),
    ("app.", lambda d: fill_from_dict(app_pb2.App(), d)),
    ("import.", lambda d: fill_from_dict(import_pb2.Import(), d)),
]


#: Event types that share a resource prefix but carry a notification payload
#: rather than a resource snapshot. Their ``data`` is left as the raw ``dict``.
_NOTIFICATION_EVENT_TYPES = frozenset({"app.spend_limit_warning", "app.spend_limit_exceeded"})

#: Event types that share a resource prefix but carry a different resource:
#: ``video.insights.ready`` / ``video.insights.failed`` deliver the
#: ``TranscriptInsights`` entry requested with ``videos.generate_insights``, and
#: ``video.viewer.completed`` the ``ViewerProgress`` record, not a ``Video``
#: snapshot. Checked before the prefix table.
EXACT_TYPE_DECODERS: dict[str, Decoder] = {
    "video.insights.ready": lambda d: fill_from_dict(subtitles_pb2.TranscriptInsights(), d),
    "video.insights.failed": lambda d: fill_from_dict(subtitles_pb2.TranscriptInsights(), d),
    "video.viewer.completed": lambda d: fill_from_dict(viewer_progress_pb2.ViewerProgress(), d),
}


def decoder_for_type(type: str) -> Decoder | None:
    """Return a resource decoder for ``type``, or ``None`` if the type has none.

    Unknown types and the spend-limit notification events (which share the
    ``app.`` prefix but carry a notification payload, not an App snapshot) return
    ``None`` — their ``data`` stays the raw ``dict``.
    """
    if type in _NOTIFICATION_EVENT_TYPES:
        return None
    exact = EXACT_TYPE_DECODERS.get(type)
    if exact is not None:
        return exact
    for prefix, decode in RESOURCE_DECODERS:
        if type.startswith(prefix):
            return decode
    return None


__all__ = [
    "EXACT_TYPE_DECODERS",
    "RESOURCE_DECODERS",
    "Event",
    "EventRequest",
    "EventType",
    "WebhookEvent",
    "decoder_for_type",
]
