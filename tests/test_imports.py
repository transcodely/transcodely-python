"""Tests for the ImportService surface (``client.imports``).

Three guarantees:

1. **Wire shape** — every method POSTs to ``/transcodely.v1.ImportService/<RPC>``
   with a snake_case JSON body and simplified lowercase enum strings, and
   decodes the snake_case response.
2. **Facade completeness** — every RPC on the service has a method on
   ``Imports``, every message and enum is re-exported from ``transcodely.types``,
   and the namespace hangs off the client.
3. **Ergonomics** — the response field is named ``import`` (a Python keyword),
   so every single-import method returns the ``Import`` itself, and the two list
   methods page through the cursor.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from google.protobuf.descriptor_pool import Default as default_pool

from transcodely import Transcodely, types
from transcodely.resources.imports import Imports
from transcodely.v1 import import_pb2

_BASE = "https://example.invalid"
_SVC = "/transcodely.v1.ImportService/"

_IMPORT_JSON: dict[str, Any] = {
    "id": "imp_a1b2c3d4e5f6",
    "app_id": "app_k1l2m3n4o5",
    "status": "paused",
    "pause_reason": "spend_cap_reached",
    "source": {"type": "urls"},
    "defaults": {"visibility": "unlisted", "auto_captions": True},
    "max_spend_eur": 25.0,
    "spent_eur": 24.1,
    "reserved_eur": 0.5,
    "quote": {
        "item_count": 2,
        "known_duration_seconds": 600,
        "unknown_duration_items": 1,
        "estimated_encode_eur": 1.25,
        "estimated_storage_eur_per_month": 0.04,
        "currency": "EUR",
        "free_encode_seconds_applied": 0,
    },
    "counts": {"pending": 1, "running": 0, "succeeded": 1},
    "created_at": "2026-11-28T10:00:00Z",
    "updated_at": "2026-11-28T10:05:00Z",
}


class Recorder:
    """httpx handler that records requests and answers per RPC name."""

    def __init__(self, answers: dict[str, Any | Callable[[dict[str, Any]], Any]]) -> None:
        self._answers = answers
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        method = request.url.path.rsplit("/", 1)[-1]
        answer = self._answers[method]
        body = json.loads(request.content) if request.content else {}
        payload = answer(body) if callable(answer) else answer
        return httpx.Response(200, json=payload)

    def body(self, i: int = -1) -> dict[str, Any]:
        """The JSON body sent, minus the zero values the codec always prints.

        The codec emits every field without presence (``"app_id": ""``,
        ``"tags": []``), as the API's own codec does; the server reads them as
        unset. Dropping them keeps each assertion about what the call chose to
        send. Every key is checked to be snake_case first.
        """
        content = self.requests[i].content
        raw = json.loads(content) if content else {}
        _assert_snake_case(raw)
        return _without_zero_values(raw)


def _assert_snake_case(value: Any) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            assert k == k.lower(), f"non snake_case key {k!r}"
            _assert_snake_case(v)
    elif isinstance(value, list):
        for v in value:
            _assert_snake_case(v)


def _without_zero_values(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _without_zero_values(v) for k, v in value.items() if v != "" and v != []}
    if isinstance(value, list):
        return [_without_zero_values(v) for v in value]
    return value


def _client(rec: Recorder) -> Transcodely:
    return Transcodely(
        api_key="ak_test",
        base_url=_BASE,
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(rec)),
    )


# ---- Wire shape -------------------------------------------------------------


def test_create_sends_snake_case_items_and_lowercase_enums() -> None:
    rec = Recorder({"Create": {"import": {**_IMPORT_JSON, "status": "draft"}}})
    imp = _client(rec).imports.create(
        source={"type": "urls"},
        defaults={"visibility": "unlisted", "auto_captions": True, "auto_translations": ["deu"]},
        items=[
            {
                "url": "https://cdn.example.com/lesson-1.mp4",
                "external_id": "lesson-1",
                "duration_seconds": 600,
                "text_tracks": [
                    {"url": "https://cdn.example.com/lesson-1.en.vtt", "kind": "captions"}
                ],
            },
            {"url": "https://cdn.example.com/lesson-2.mp4"},
        ],
        max_spend_eur=25,
    )

    req = rec.requests[0]
    assert req.url.path == _SVC + "Create"
    assert req.method == "POST"
    # Create is a write: it carries an Idempotency-Key so a retry is safe.
    assert req.headers.get("idempotency-key")
    assert rec.body() == {
        "source": {"type": "urls"},
        "defaults": {
            "visibility": "unlisted",
            "auto_captions": True,
            "auto_translations": ["deu"],
        },
        "items": [
            {
                "url": "https://cdn.example.com/lesson-1.mp4",
                "external_id": "lesson-1",
                "duration_seconds": 600.0,
                "text_tracks": [
                    {"url": "https://cdn.example.com/lesson-1.en.vtt", "kind": "captions"}
                ],
            },
            {"url": "https://cdn.example.com/lesson-2.mp4"},
        ],
        "max_spend_eur": 25.0,
    }

    # The Import itself comes back, not the response wrapper.
    assert isinstance(imp, import_pb2.Import)
    assert imp.id == "imp_a1b2c3d4e5f6"
    assert imp.status == import_pb2.IMPORT_STATUS_DRAFT
    assert imp.quote.item_count == 2
    assert imp.quote.unknown_duration_items == 1
    assert imp.quote.currency == "EUR"


def test_response_decodes_pause_reason_and_counts() -> None:
    rec = Recorder({"Get": {"import": _IMPORT_JSON}})
    imp = _client(rec).imports.get("imp_a1b2c3d4e5f6")

    assert rec.requests[0].url.path == _SVC + "Get"
    assert rec.body() == {"id": "imp_a1b2c3d4e5f6"}
    # Reads carry no Idempotency-Key.
    assert "idempotency-key" not in rec.requests[0].headers
    assert imp.status == import_pb2.IMPORT_STATUS_PAUSED
    assert imp.HasField("pause_reason")
    assert imp.pause_reason == import_pb2.IMPORT_PAUSE_REASON_SPEND_CAP_REACHED
    assert imp.HasField("max_spend_eur")
    assert imp.max_spend_eur == 25.0
    assert imp.counts.pending == 1
    assert imp.counts.succeeded == 1
    assert imp.source.type == import_pb2.IMPORT_SOURCE_TYPE_URLS


def test_add_items_sends_id_and_items() -> None:
    rec = Recorder({"AddItems": {"import": _IMPORT_JSON}})
    imp = _client(rec).imports.add_items(
        id="imp_a1b2c3d4e5f6",
        items=[{"url": "https://cdn.example.com/lesson-3.mp4", "visibility": "private"}],
    )

    assert rec.requests[0].url.path == _SVC + "AddItems"
    assert rec.body() == {
        "id": "imp_a1b2c3d4e5f6",
        "items": [{"url": "https://cdn.example.com/lesson-3.mp4", "visibility": "private"}],
    }
    # AddItems is not a read: without a key, a retried 5xx would append twice.
    assert rec.requests[0].headers.get("idempotency-key")
    assert imp.id == "imp_a1b2c3d4e5f6"


@pytest.mark.parametrize(
    ("method", "rpc", "kwargs", "body"),
    [
        (
            "start",
            "Start",
            {"max_spend_eur": 40},
            {"id": "imp_a1b2c3d4e5f6", "max_spend_eur": 40.0},
        ),
        ("start", "Start", {}, {"id": "imp_a1b2c3d4e5f6"}),
        ("pause", "Pause", {}, {"id": "imp_a1b2c3d4e5f6"}),
        ("resume", "Resume", {}, {"id": "imp_a1b2c3d4e5f6"}),
        ("cancel", "Cancel", {}, {"id": "imp_a1b2c3d4e5f6"}),
    ],
)
def test_transitions_send_the_id_and_return_the_import(
    method: str, rpc: str, kwargs: dict[str, Any], body: dict[str, Any]
) -> None:
    rec = Recorder({rpc: {"import": {**_IMPORT_JSON, "status": "running"}}})
    imp = getattr(_client(rec).imports, method)("imp_a1b2c3d4e5f6", **kwargs)

    req = rec.requests[0]
    assert req.url.path == _SVC + rpc
    assert rec.body() == body
    assert req.headers.get("idempotency-key"), f"{rpc} carries no Idempotency-Key"
    assert imp.status == import_pb2.IMPORT_STATUS_RUNNING


def test_update_sends_the_new_cap() -> None:
    rec = Recorder({"Update": {"import": {**_IMPORT_JSON, "status": "running"}}})
    imp = _client(rec).imports.update(id="imp_a1b2c3d4e5f6", max_spend_eur=50)

    assert rec.requests[0].url.path == _SVC + "Update"
    assert rec.body() == {"id": "imp_a1b2c3d4e5f6", "max_spend_eur": 50.0}
    assert rec.requests[0].headers.get("idempotency-key")
    assert imp.status == import_pb2.IMPORT_STATUS_RUNNING


def test_list_sends_lowercase_status_and_pages_through_the_cursor() -> None:
    def respond(body: dict[str, Any]) -> dict[str, Any]:
        if body.get("pagination", {}).get("cursor") == "cur1":
            return {"imports": [{"id": "imp_page2"}], "pagination": {}}
        return {"imports": [{"id": "imp_page1"}], "pagination": {"next_cursor": "cur1"}}

    rec = Recorder({"List": respond})
    page = _client(rec).imports.list(status="paused", limit=10)
    seen = [i.id for i in page.auto_paging_iter()]

    assert seen == ["imp_page1", "imp_page2"]
    assert rec.requests[0].url.path == _SVC + "List"
    assert rec.body(0) == {"status": "paused", "pagination": {"limit": 10, "offset": 0}}
    assert rec.body(1) == {
        "status": "paused",
        "pagination": {"limit": 10, "offset": 0, "cursor": "cur1"},
    }


def test_list_accepts_the_generated_constant() -> None:
    rec = Recorder({"List": {"imports": [], "pagination": {}}})
    list(_client(rec).imports.list(status=import_pb2.IMPORT_STATUS_COMPLETED))
    assert rec.body() == {"status": "completed"}


def test_list_items_decodes_items_and_pages() -> None:
    def respond(body: dict[str, Any]) -> dict[str, Any]:
        if body.get("pagination", {}).get("cursor") == "c2":
            return {
                "items": [
                    {
                        "id": "imi_b2c3d4e5f6g7h8",
                        "import_id": "imp_a1b2c3d4e5f6",
                        "status": "skipped",
                        "url": "https://cdn.example.com/lesson-1.mp4",
                        "external_id": "lesson-1",
                        "duplicate_of_item_id": "imi_a1b2c3d4e5f6g7",
                    }
                ],
                "pagination": {},
            }
        return {
            "items": [
                {
                    "id": "imi_a1b2c3d4e5f6g7",
                    "import_id": "imp_a1b2c3d4e5f6",
                    "status": "failed",
                    "url": "https://cdn.example.com/lesson-2.mp4",
                    "error": {"code": "limit_exceeded", "message": "Spend limit reached."},
                    "warnings": [
                        {"code": "text_tracks_not_ingested", "message": "Not ingested yet."}
                    ],
                    "estimated_cost_eur": 0.12,
                }
            ],
            "pagination": {"next_cursor": "c2"},
        }

    rec = Recorder({"ListItems": respond})
    items = list(
        _client(rec).imports.list_items("imp_a1b2c3d4e5f6", status="failed").auto_paging_iter()
    )

    assert rec.requests[0].url.path == _SVC + "ListItems"
    assert rec.body(0) == {"id": "imp_a1b2c3d4e5f6", "status": "failed"}
    assert rec.body(1) == {
        "id": "imp_a1b2c3d4e5f6",
        "status": "failed",
        "pagination": {"limit": 0, "offset": 0, "cursor": "c2"},
    }
    assert [i.id for i in items] == ["imi_a1b2c3d4e5f6g7", "imi_b2c3d4e5f6g7h8"]
    failed, skipped = items
    assert failed.status == import_pb2.IMPORT_ITEM_STATUS_FAILED
    assert failed.error.code == "limit_exceeded"
    assert failed.warnings[0].code == "text_tracks_not_ingested"
    assert skipped.status == import_pb2.IMPORT_ITEM_STATUS_SKIPPED
    assert skipped.duplicate_of_item_id == "imi_a1b2c3d4e5f6g7"


def test_id_only_methods_take_no_app_id() -> None:
    # Same shape as jobs.get / jobs.cancel: the API key's app is used.
    import inspect

    for name in ("get", "pause", "resume", "cancel", "start"):
        params = inspect.signature(getattr(Imports, name)).parameters
        assert "app_id" not in params, name
    assert "max_spend_eur" in inspect.signature(Imports.start).parameters


def test_unknown_status_string_is_refused_before_sending() -> None:
    rec = Recorder({})
    with pytest.raises(ValueError, match="ImportStatus"):
        _client(rec).imports.list(status="finished")
    assert rec.requests == []


# ---- Facade completeness -----------------------------------------------------


def test_facade_covers_every_rpc() -> None:
    """Adding an RPC without a facade method fails here, not in production."""
    svc = default_pool().FindServiceByName("transcodely.v1.ImportService")
    expected = {
        "".join("_" + c.lower() if c.isupper() and i else c.lower() for i, c in enumerate(m.name))
        for m in svc.methods
    }
    actual = {n for n in vars(Imports) if not n.startswith("_")}
    assert actual == expected
    assert len(expected) == 10


def test_every_import_message_and_enum_is_re_exported_from_types() -> None:
    desc = import_pb2.DESCRIPTOR
    names = list(desc.message_types_by_name) + list(desc.enum_types_by_name)
    assert len(names) == 34
    for name in names:
        assert name in types.__all__, f"{name} missing from transcodely.types.__all__"
        assert getattr(types, name) is getattr(import_pb2, name), name


def test_headline_import_types_are_exported_from_the_package() -> None:
    import transcodely

    for name in ("Import", "ImportItem", "ImportStatus", "ImportItemStatus", "ImportPauseReason"):
        assert name in transcodely.__all__, name
        assert getattr(transcodely, name) is getattr(import_pb2, name), name


def test_client_exposes_the_namespace() -> None:
    client = Transcodely(api_key="ak_test")
    assert isinstance(client.imports, Imports)
    assert client.imports is client.imports
