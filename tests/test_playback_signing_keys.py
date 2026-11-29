"""``client.playback_signing_keys`` and ``client.videos.create_playback_token``.

Wire shape, facade completeness, the once-only secret, and what an automatic
retry does to the two writes that return a secret (Create and Rotate): it must
never mint a second key or rotate twice without the caller noticing.
"""

from __future__ import annotations

import inspect

import httpx
import pytest
from google.protobuf.descriptor_pool import Default as default_pool

from tests._wire import Recorder, client, error
from transcodely import (
    ConflictError,
    Page,
    PreconditionError,
    Transcodely,
    TranscodelyError,
    types,
)
from transcodely._transport import transport as transport_mod
from transcodely.resources.playback_signing_keys import PlaybackSigningKeys
from transcodely.v1 import playback_pb2

_SVC = "/transcodely.v1.PlaybackSigningKeyService/"
_SECRET = "pss_c2VjcmV0LXNob3duLW9uY2Utb25seS1mb3ItdGVzdHM"

_KEY = {
    "id": "psk_a1b2c3d4e5f6g7",
    "object": "playback_signing_key",
    "app_id": "app_k1l2m3n4o5",
    "name": "WordPress site",
    "secret_hint": "ests",
    "status": "active",
    "created_at": "2026-11-28T10:00:00Z",
}


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(transport_mod.time, "sleep", lambda _s: None)


# ---- Wire shape -------------------------------------------------------------


def test_create_returns_key_and_the_one_time_secret() -> None:
    rec = Recorder({"Create": {"key": _KEY, "secret": _SECRET}})
    res = client(rec).playback_signing_keys.create(name="WordPress site", app_id="app_k1l2m3n4o5")

    assert rec.path() == _SVC + "Create"
    assert rec.body() == {"name": "WordPress site", "app_id": "app_k1l2m3n4o5"}
    assert rec.requests[0].headers.get("idempotency-key")
    assert isinstance(res, playback_pb2.CreatePlaybackSigningKeyResponse)
    assert res.secret == _SECRET
    assert res.key.id == "psk_a1b2c3d4e5f6g7"
    assert res.key.status == "active"
    assert not res.key.HasField("expires_at")


def test_list_returns_the_keys() -> None:
    expiring = {**_KEY, "id": "psk_old0000000000", "status": "expiring"}
    rec = Recorder({"List": [{"keys": [_KEY, expiring]}, {"keys": [_KEY, expiring]}]})
    page = client(rec).playback_signing_keys.list(app_id="app_k1l2m3n4o5")
    # A Page like every other list (and like JS / Go); the RPC has no
    # pagination, so it is always a single page.
    assert isinstance(page, Page)
    keys = page.items
    assert page.next_cursor is None
    assert len(rec.requests) == 1
    # Walking every page stops after the one page.
    assert [k.id for k in page.auto_paging_iter()] == [k.id for k in keys]
    assert len(rec.requests) == 2

    assert rec.path() == _SVC + "List"
    assert rec.body() == {"app_id": "app_k1l2m3n4o5"}
    assert "idempotency-key" not in rec.requests[0].headers
    assert [k.id for k in keys] == ["psk_a1b2c3d4e5f6g7", "psk_old0000000000"]
    assert [k.status for k in keys] == ["active", "expiring"]


def test_list_without_app_id_sends_an_empty_request() -> None:
    rec = Recorder({"List": {"keys": []}})
    assert client(rec).playback_signing_keys.list().items == []
    assert rec.body() == {}


def test_rotate_sends_options_and_returns_new_key_secret_and_previous() -> None:
    new_key = {**_KEY, "id": "psk_new0000000000", "rotated_from": "psk_a1b2c3d4e5f6g7"}
    previous = {**_KEY, "status": "expiring", "expires_at": "2026-11-29T10:00:00Z"}
    rec = Recorder({"Rotate": {"key": new_key, "secret": _SECRET, "previous": previous}})
    res = client(rec).playback_signing_keys.rotate(
        "psk_a1b2c3d4e5f6g7", expire_previous_in=0, name="rotated"
    )

    assert rec.path() == _SVC + "Rotate"
    # expire_previous_in=0 ("stop the old key now") is sent, not dropped as a zero.
    assert rec.body() == {"id": "psk_a1b2c3d4e5f6g7", "expire_previous_in": 0, "name": "rotated"}
    assert res.secret == _SECRET
    assert res.key.rotated_from == "psk_a1b2c3d4e5f6g7"
    assert res.previous.status == "expiring"


def test_rotate_without_options_leaves_the_defaults_to_the_server() -> None:
    rec = Recorder({"Rotate": {"key": _KEY, "secret": _SECRET, "previous": _KEY}})
    client(rec).playback_signing_keys.rotate("psk_a1b2c3d4e5f6g7")
    assert rec.body() == {"id": "psk_a1b2c3d4e5f6g7"}


def test_delete_returns_the_expired_key() -> None:
    rec = Recorder({"Delete": {"key": {**_KEY, "status": "expired"}}})
    key = client(rec).playback_signing_keys.delete("psk_a1b2c3d4e5f6g7")
    assert rec.path() == _SVC + "Delete"
    assert rec.body() == {"id": "psk_a1b2c3d4e5f6g7"}
    assert isinstance(key, playback_pb2.PlaybackSigningKey)
    assert key.status == "expired"


def test_create_playback_token_sends_the_options_and_returns_the_whole_response() -> None:
    rec = Recorder(
        {
            "CreatePlaybackToken": {
                "token": "ptk_header.claims.sig",
                "expires_at": "2026-12-01T14:00:00Z",
                "player_url": "https://play.transcodely.com/v/vid_a1b2c3d4e5f6g7?token=ptk_header.claims.sig",
            }
        }
    )
    res = client(rec).videos.create_playback_token(
        video_id="vid_a1b2c3d4e5f6g7",
        viewer_id="user_8841",
        expires_in=14400,
        overlay_text="ana@example.com",
        max_resolution="1080p",
        complete_at=0.8,
    )
    assert rec.path() == "/transcodely.v1.VideoService/CreatePlaybackToken"
    assert rec.body() == {
        "video_id": "vid_a1b2c3d4e5f6g7",
        "viewer_id": "user_8841",
        "expires_in": 14400,
        "overlay_text": "ana@example.com",
        "max_resolution": "1080p",
        "complete_at": 0.8,
    }
    assert isinstance(res, playback_pb2.CreatePlaybackTokenResponse)
    assert res.token == "ptk_header.claims.sig"
    assert res.player_url.endswith("?token=ptk_header.claims.sig")
    assert res.expires_at.seconds > 0


# ---- Retries and idempotency of the writes that return a secret --------------


@pytest.mark.parametrize("method", ["Create", "Rotate", "Delete"])
def test_writes_carry_one_idempotency_key_across_retries(method: str) -> None:
    ok = {"key": _KEY, "secret": _SECRET, "previous": _KEY}
    rec = Recorder({method: [error(503, "unavailable", "try again"), ok]})
    keys = client(rec, max_retries=2).playback_signing_keys
    if method == "Create":
        keys.create()
    elif method == "Rotate":
        keys.rotate("psk_a1b2c3d4e5f6g7")
    else:
        keys.delete("psk_a1b2c3d4e5f6g7")

    assert len(rec.requests) == 2
    first = rec.requests[0].headers.get("idempotency-key")
    assert first
    assert rec.requests[1].headers.get("idempotency-key") == first


@pytest.mark.parametrize("method", ["Create", "Rotate"])
def test_a_retry_after_a_lost_response_is_refused_not_repeated(method: str) -> None:
    # Attempt 1 reaches the server and commits, but the response is lost.
    # Attempt 2 carries the same Idempotency-Key, so the API answers it as a
    # replay (already_exists) instead of minting or rotating again; the caller
    # gets a ConflictError, never a second secret.
    seen_keys: list[str | None] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_keys.append(request.headers.get("idempotency-key"))
        if len(seen_keys) == 1:
            raise httpx.ReadError("connection reset", request=request)
        return httpx.Response(
            409,
            headers={"idempotent-replay": "1"},
            json={
                "code": "already_exists",
                "message": "Idempotency-Key replay: re-fetch the resource",
            },
        )

    c = Transcodely(
        api_key="ak_test",
        base_url="https://example.invalid",
        max_retries=3,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    with pytest.raises(ConflictError):
        if method == "Create":
            c.playback_signing_keys.create(name="site")
        else:
            c.playback_signing_keys.rotate("psk_a1b2c3d4e5f6g7")
    assert len(seen_keys) == 2, "the replay refusal must not be retried"
    assert seen_keys[0] and seen_keys[0] == seen_keys[1]


def test_create_playback_token_sends_no_idempotency_key() -> None:
    # Minting a token has no side effect worth deduplicating (tokens are not
    # stored), so it carries no key: the API then neither stores the minted
    # token in its idempotency records nor answers a retry with a conflict.
    rec = Recorder({"CreatePlaybackToken": {"token": "ptk_a.b.c"}})
    client(rec).videos.create_playback_token(video_id="vid_a1b2c3d4e5f6g7")
    assert "idempotency-key" not in rec.requests[0].headers


def test_create_playback_token_retried_unavailable_yields_a_token() -> None:
    rec = Recorder(
        {
            "CreatePlaybackToken": [
                error(503, "unavailable", "try again"),
                {"token": "ptk_fresh.claims.sig"},
            ]
        }
    )
    res = client(rec, max_retries=2).videos.create_playback_token(video_id="vid_a1b2c3d4e5f6g7")
    assert res.token == "ptk_fresh.claims.sig"
    assert len(rec.requests) == 2
    assert all("idempotency-key" not in r.headers for r in rec.requests)


def test_other_creates_keep_their_idempotency_key() -> None:
    for method in ("Create", "CreatePlaybackSigningKey", "CreateProgressExport", "CreateJob"):
        assert transport_mod._is_write(method), method
    assert not transport_mod._is_write("CreatePlaybackToken")


def test_rotate_is_a_write_for_the_transport() -> None:
    assert transport_mod._is_write("Rotate")
    assert transport_mod._is_write("RotateWebhookSecret")
    assert not transport_mod._is_write("ListPlaybackSigningKeys")


# ---- Error codes --------------------------------------------------------------


@pytest.mark.parametrize(
    "code",
    [
        "playback_signing_key_limit_reached",
        "playback_signing_key_expired",
        "playback_signing_key_already_rotated",
    ],
)
def test_precondition_codes_surface_from_the_error_code_header(code: str) -> None:
    rec = Recorder({"Rotate": error(400, "failed_precondition", "refused", code)})
    with pytest.raises(PreconditionError) as info:
        client(rec, max_retries=3).playback_signing_keys.rotate("psk_a1b2c3d4e5f6g7")
    assert info.value.code == code
    assert len(rec.requests) == 1


def test_not_found_code_surfaces() -> None:
    rec = Recorder(
        {"Delete": error(404, "not_found", "no such key", "playback_signing_key_not_found")}
    )
    with pytest.raises(TranscodelyError) as info:
        client(rec).playback_signing_keys.delete("psk_missing0000000")
    assert info.value.code == "playback_signing_key_not_found"


# ---- Facade completeness ------------------------------------------------------


def test_facade_covers_every_rpc() -> None:
    svc = default_pool().FindServiceByName("transcodely.v1.PlaybackSigningKeyService")
    expected = {m.name.lower() for m in svc.methods}
    actual = {n for n in vars(PlaybackSigningKeys) if not n.startswith("_")}
    assert actual == expected == {"create", "list", "rotate", "delete"}


def test_id_only_methods_take_id_and_opts() -> None:
    for name in ("rotate", "delete"):
        params = list(inspect.signature(getattr(PlaybackSigningKeys, name)).parameters)
        assert params[:2] == ["self", "id"], name
        assert "opts" in params, name
        assert "app_id" not in params, name


def test_every_playback_message_is_re_exported_from_types() -> None:
    desc = playback_pb2.DESCRIPTOR
    names = list(desc.message_types_by_name) + list(desc.enum_types_by_name)
    assert len(names) == 11
    for name in names:
        assert name in types.__all__, name
        assert getattr(types, name) is getattr(playback_pb2, name), name


def test_client_exposes_the_namespace() -> None:
    c = Transcodely(api_key="ak_test")
    assert isinstance(c.playback_signing_keys, PlaybackSigningKeys)
    assert c.playback_signing_keys is c.playback_signing_keys


# ---- Secrets in errors --------------------------------------------------------


def test_sdk_errors_from_these_calls_do_not_carry_the_secret() -> None:
    # The request carries no secret, and a refusal's body never echoes one; the
    # SDK error is built from the response alone. Guard that the request body
    # (which for create_playback_token holds the viewer id and overlay) is not
    # copied into the exception either.
    rec = Recorder({"CreatePlaybackToken": error(400, "invalid_argument", "bad viewer_id")})
    with pytest.raises(TranscodelyError) as info:
        client(rec).videos.create_playback_token(
            video_id="vid_a1b2c3d4e5f6g7", overlay_text="secret-overlay@example.com"
        )
    for text in (str(info.value), repr(info.value), repr(info.value.raw)):
        assert "secret-overlay@example.com" not in text
