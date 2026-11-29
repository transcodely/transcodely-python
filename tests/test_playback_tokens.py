"""The local playback-token signer (``transcodely.sign_playback_token``).

The shared vector comes from the player contract (CONTRACT.md section 2.5) and
the API's ``internal/services/playbacktoken/vector_test.go``. The other expected
tokens were produced by the API's own ``playbacktoken.Sign`` (api origin/master
79873826, token.go run unmodified) from the same inputs, so they pin the JSON
encoding (key order, escapes, number format) byte for byte, not just "a token
that verifies".
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from datetime import datetime, timezone
from typing import Any

import pytest

import transcodely
from transcodely import sign_playback_token
from transcodely.playback_tokens import DEFAULT_PLAYBACK_TOKEN_LIFETIME

KEY_ID = "psk_testvector0001"
SECRET = "pss_dGVzdC12ZWN0b3Itc2VjcmV0LWRvLW5vdC11c2UtMDE"
VIDEO_ID = "vid_testvector0001"
NOW = 1800000000

# CONTRACT.md section 2.5, copied whole.
VECTOR_EXPECTED = "ptk_eyJhbGciOiJIUzI1NiIsImtpZCI6InBza190ZXN0dmVjdG9yMDAwMSIsInR5cCI6IkpXVCJ9.eyJ2aWQiOiJ2aWRfdGVzdHZlY3RvcjAwMDEiLCJzdWIiOiJ1c2VyXzg4NDEiLCJleHAiOjE4MDAwMTQ0MDAsIm92bCI6ImFuYUBleGFtcGxlLmNvbSIsIm1yIjoiMTA4MHAifQ.fB9UQjBsfckJGZPX7uILOckTn24-15tnbm7KJq94VVo"


def _sign(**kwargs: Any) -> str:
    args: dict[str, Any] = {"key_id": KEY_ID, "secret": SECRET, "video_id": VIDEO_ID, "now": NOW}
    args.update(kwargs)
    return sign_playback_token(**args)


def _b64decode(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _parts(token: str) -> tuple[bytes, bytes, bytes]:
    assert token.startswith("ptk_")
    h, c, s = token[len("ptk_") :].split(".")
    return _b64decode(h), _b64decode(c), _b64decode(s)


# ---- The shared vector -------------------------------------------------------


def test_reproduces_the_shared_contract_vector_byte_for_byte() -> None:
    token = sign_playback_token(
        key_id="psk_testvector0001",
        secret="pss_dGVzdC12ZWN0b3Itc2VjcmV0LWRvLW5vdC11c2UtMDE",
        video_id="vid_testvector0001",
        viewer_id="user_8841",
        overlay_text="ana@example.com",
        max_resolution="1080p",
        now=1800000000,
    )
    assert token == VECTOR_EXPECTED


def test_vector_json_is_compact_with_the_server_key_order() -> None:
    header, claims, _ = _parts(VECTOR_EXPECTED)
    assert header == b'{"alg":"HS256","kid":"psk_testvector0001","typ":"JWT"}'
    assert claims == (
        b'{"vid":"vid_testvector0001","sub":"user_8841","exp":1800014400,'
        b'"ovl":"ana@example.com","mr":"1080p"}'
    )


def test_exported_from_the_package_root() -> None:
    assert transcodely.sign_playback_token is sign_playback_token
    assert "sign_playback_token" in transcodely.__all__


# ---- Byte-for-byte against the server's Sign ---------------------------------


def test_minimal_token_matches_the_server() -> None:
    assert (
        _sign(expires_in=3600)
        == "ptk_eyJhbGciOiJIUzI1NiIsImtpZCI6InBza190ZXN0dmVjdG9yMDAwMSIsInR5cCI6IkpXVCJ9.eyJ2aWQiOiJ2aWRfdGVzdHZlY3RvcjAwMDEiLCJleHAiOjE4MDAwMDM2MDB9.dsi4orBj39k1plrmXQQ0OqcZ2s8_oEpvKkAlZFyB3BI"
    )


def test_escaping_and_non_ascii_match_the_server() -> None:
    # HTML characters and "/" stay literal, non-ASCII is UTF-8, the sub's
    # U+2028 is escaped as the server escapes it, the overlay's control
    # characters get the server's short and \\u00xx escapes (DEL and C1 stay
    # literal), and cmp 1.0 is written "1" as Go writes it.
    token = _sign(
        expires_in=60,
        viewer_id="u/ß<日>&\u2028😀",
        overlay_text='Ana "A" <a&b>\n\t\b\f\x01\x7f\u0085/é',
        max_resolution="2160p",
        complete_at=1.0,
    )
    assert (
        token
        == "ptk_eyJhbGciOiJIUzI1NiIsImtpZCI6InBza190ZXN0dmVjdG9yMDAwMSIsInR5cCI6IkpXVCJ9.eyJ2aWQiOiJ2aWRfdGVzdHZlY3RvcjAwMDEiLCJzdWIiOiJ1L8OfPOaXpT4mXHUyMDI48J-YgCIsImV4cCI6MTgwMDAwMDA2MCwib3ZsIjoiQW5hIFwiQVwiIDxhJmI-XG5cdFxiXGZcdTAwMDF_woUvw6kiLCJtciI6IjIxNjBwIiwiY21wIjoxfQ.RswDa1_-p9HltdnRt96_OVHy4fG0vVl0S1FOcvFriew"
    )
    _, claims, _ = _parts(token)
    assert b"<a&b>" in claims
    assert b"\\u2028" in claims
    assert "ß".encode() in claims


def test_completion_threshold_matches_the_server() -> None:
    token = _sign(expires_in=86400, viewer_id="user_8841", complete_at=0.85)
    assert (
        token
        == "ptk_eyJhbGciOiJIUzI1NiIsImtpZCI6InBza190ZXN0dmVjdG9yMDAwMSIsInR5cCI6IkpXVCJ9.eyJ2aWQiOiJ2aWRfdGVzdHZlY3RvcjAwMDEiLCJzdWIiOiJ1c2VyXzg4NDEiLCJleHAiOjE4MDAwODY0MDAsImNtcCI6MC44NX0.Sx2M1MWnJFboawUR5IQ61B2axlHi42UbL1vWGzztKXg"
    )
    _, claims, _ = _parts(token)
    assert claims.endswith(b',"cmp":0.85}')


# ---- Round trip, with the HMAC recomputed independently ----------------------


def test_round_trip_recomputes_the_hmac_independently() -> None:
    token = _sign(viewer_id="viewer-ü", overlay_text="ana@example.com", complete_at=0.5)
    signing_input = token[len("ptk_") :].rsplit(".", 1)[0]
    header, claims, signature = _parts(token)

    expected = hmac.new(SECRET.encode("utf-8"), signing_input.encode(), hashlib.sha256).digest()
    assert hmac.compare_digest(signature, expected)
    # The secret is used verbatim, never base64-decoded.
    decoded_key = _b64decode(SECRET[len("pss_") :])
    assert signature != hmac.new(decoded_key, signing_input.encode(), hashlib.sha256).digest()

    assert json.loads(header) == {"alg": "HS256", "kid": KEY_ID, "typ": "JWT"}
    assert json.loads(claims) == {
        "vid": VIDEO_ID,
        "sub": "viewer-ü",
        "exp": NOW + DEFAULT_PLAYBACK_TOKEN_LIFETIME,
        "ovl": "ana@example.com",
        "cmp": 0.5,
    }
    assert "=" not in token


def test_optional_claims_are_omitted() -> None:
    _, claims, _ = _parts(_sign())
    assert json.loads(claims) == {"vid": VIDEO_ID, "exp": NOW + 14400}


def test_now_accepts_a_datetime_and_defaults_to_the_clock() -> None:
    when = datetime.fromtimestamp(NOW, tz=timezone.utc)
    assert _sign(now=when) == _sign(now=NOW)
    assert _sign(now=NOW + 0.9) == _sign(now=NOW)  # whole seconds, like the server

    args = {"key_id": KEY_ID, "secret": SECRET, "video_id": VIDEO_ID}
    _, claims, _ = _parts(sign_playback_token(**args))
    exp = json.loads(claims)["exp"]
    assert abs(exp - (int(datetime.now(timezone.utc).timestamp()) + 14400)) <= 5


def test_expires_in_bounds_are_accepted() -> None:
    for seconds in (60, 86400):
        _, claims, _ = _parts(_sign(expires_in=seconds))
        assert json.loads(claims)["exp"] == NOW + seconds


def test_limits_count_code_points_not_utf16_units_or_bytes() -> None:
    # 128 four-byte emoji: 128 characters, 512 bytes of JSON. Accepted.
    _sign(viewer_id="😀" * 128)
    _sign(overlay_text="😀" * 80)
    with pytest.raises(ValueError, match="overlay_text must be 1 to 80 characters"):
        _sign(overlay_text="😀" * 81)


# ---- Refusals ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"viewer_id": "a" * 129}, "viewer_id must be 1 to 128 characters"),
        ({"viewer_id": ""}, "viewer_id must be 1 to 128 characters"),
        # 128 characters, but U+2028 is 6 bytes of JSON each: 768 > 512.
        ({"viewer_id": "\u2028" * 128}, "longer than 512 bytes once JSON-encoded"),
        ({"viewer_id": "a\u0000b"}, "viewer_id must not contain control characters"),
        ({"viewer_id": "a\u007fb"}, "viewer_id must not contain control characters"),
        ({"viewer_id": "a\u0085b"}, "viewer_id must not contain control characters"),
        ({"viewer_id": "line\nbreak"}, "viewer_id must not contain control characters"),
        ({"viewer_id": "a\ud800b"}, "viewer_id is not valid UTF-8"),
        ({"overlay_text": ""}, "overlay_text must be 1 to 80 characters"),
        ({"overlay_text": "x" * 81}, "overlay_text must be 1 to 80 characters"),
        ({"overlay_text": "\udfff"}, "overlay_text is not valid UTF-8"),
        ({"max_resolution": "4k"}, "max_resolution must be one of 480p, 720p"),
        ({"max_resolution": "1080P"}, "max_resolution must be one of"),
        ({"expires_in": 59}, "expires_in must be 60 to 86400 seconds"),
        ({"expires_in": 86401}, "expires_in must be 60 to 86400 seconds"),
        ({"expires_in": 0}, "expires_in must be 60 to 86400 seconds"),
        ({"complete_at": 0.09}, "complete_at must be a number from 0.1 to 1.0"),
        ({"complete_at": 1.01}, "complete_at must be a number from 0.1 to 1.0"),
        ({"complete_at": float("nan")}, "complete_at must be a number from 0.1 to 1.0"),
        ({"key_id": ""}, "key_id is required"),
        ({"key_id": "psk_" + "a" * 61}, "key_id must be at most 64 bytes"),
        ({"secret": ""}, "secret is required"),
        ({"secret": "pss_\ud800"}, "secret is not valid UTF-8"),
        ({"video_id": ""}, "video_id is required"),
    ],
)
def test_refusals_name_the_field(kwargs: dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        _sign(**kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"expires_in": 3600.0},
        {"expires_in": True},
        {"expires_in": "3600"},
        {"complete_at": True},
        {"complete_at": "0.9"},
        {"viewer_id": 8841},
        {"secret": b"pss_bytes"},
        {"now": "1800000000"},
    ],
)
def test_wrong_types_are_refused(kwargs: dict[str, Any]) -> None:
    with pytest.raises(TypeError):
        _sign(**kwargs)


# ---- The secret never leaks ---------------------------------------------------

_BAD_INPUTS: list[dict[str, Any]] = [
    {"viewer_id": "a" * 129},
    {"viewer_id": "\u2028" * 128},
    {"viewer_id": "a\u0000"},
    {"viewer_id": "a\ud800"},
    {"overlay_text": ""},
    {"overlay_text": "\ud800"},
    {"max_resolution": "4k"},
    {"expires_in": 59},
    {"expires_in": 86401},
    {"expires_in": 1.5},
    {"complete_at": 2.0},
    {"key_id": ""},
    {"key_id": "x" * 65},
    {"video_id": ""},
    {"now": "soon"},
]


@pytest.mark.parametrize("kwargs", _BAD_INPUTS)
def test_no_signer_error_contains_the_secret(kwargs: dict[str, Any]) -> None:
    with pytest.raises((ValueError, TypeError)) as info:
        _sign(**kwargs)
    _assert_secret_absent(info.value, SECRET)


def test_errors_about_the_secret_never_echo_it() -> None:
    lone_surrogate_secret = "pss_supersecret\ud800value"
    with pytest.raises(ValueError) as info:
        _sign(secret=lone_surrogate_secret)
    _assert_secret_absent(info.value, "supersecret")
    # No UnicodeEncodeError (whose .object would hold the whole secret) is chained.
    assert info.value.__cause__ is None
    assert info.value.__context__ is None


def test_key_id_is_not_checked_for_a_prefix() -> None:
    # Like the server's Sign and the JS / Go signers: any non-empty key id of
    # at most 64 bytes is accepted, whatever it starts with.
    _, claims, _ = _parts(_sign(key_id="pss_not_a_key_id"))
    header, _, _ = _parts(_sign(key_id="pss_not_a_key_id"))
    assert json.loads(header)["kid"] == "pss_not_a_key_id"
    assert json.loads(claims)["vid"] == VIDEO_ID


def test_expires_in_none_means_the_default_lifetime() -> None:
    _, claims, _ = _parts(_sign(expires_in=None))
    assert json.loads(claims)["exp"] == NOW + 14400
    assert _sign(expires_in=None) == _sign()


def _assert_secret_absent(exc: BaseException, secret: str) -> None:
    for text in (str(exc), repr(exc), *map(str, exc.args)):
        assert secret not in text
        assert SECRET not in text
