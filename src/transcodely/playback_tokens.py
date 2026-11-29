"""Sign playback tokens locally, without a network call.

A playback token lets one viewer watch one video in the hosted player,
including a private video. It is a compact JWT signed with HS256 and prefixed
``ptk_``::

    ptk_<base64url(header)>.<base64url(claims)>.<base64url(signature)>

The HMAC key is the playback signing key's whole secret string (``pss_...``,
shown once by ``client.playback_signing_keys.create`` or ``rotate``) used
verbatim as UTF-8 bytes; it is never base64-decoded.

:func:`sign_playback_token` produces exactly the bytes the API's own signer
produces for the same inputs: compact JSON, header keys ``alg, kid, typ``,
claim keys ``vid, sub, exp, ovl, mr, cmp`` (absent optional claims omitted),
``<``, ``>``, ``&`` and ``/`` left literal, non-ASCII written as UTF-8, and
the same escapes as the API for control characters, U+2028 and U+2029.

To mint a token through the API instead (no secret on your side), use
``client.videos.create_playback_token``.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import math
import time
from datetime import datetime

__all__ = [
    "DEFAULT_PLAYBACK_TOKEN_LIFETIME",
    "MAX_PLAYBACK_TOKEN_LIFETIME",
    "MIN_PLAYBACK_TOKEN_LIFETIME",
    "PLAYBACK_TOKEN_MAX_RESOLUTIONS",
    "sign_playback_token",
]

#: Token lifetime when ``expires_in`` is not given: 4 hours, long enough for a
#: lesson plus pauses.
DEFAULT_PLAYBACK_TOKEN_LIFETIME = 14400
#: Shortest accepted ``expires_in``, in seconds.
MIN_PLAYBACK_TOKEN_LIFETIME = 60
#: Longest accepted ``expires_in``, in seconds (24 hours).
MAX_PLAYBACK_TOKEN_LIFETIME = 86400
#: The accepted ``max_resolution`` values, lowest first.
PLAYBACK_TOKEN_MAX_RESOLUTIONS = ("480p", "720p", "1080p", "1440p", "2160p")

_TOKEN_PREFIX = "ptk_"
_SECRET_PREFIX = "pss_"
_MAX_KEY_ID_BYTES = 64
_MAX_VIEWER_ID_CHARS = 128
_MAX_VIEWER_ID_JSON_BYTES = 512
_MAX_OVERLAY_CHARS = 80
_MIN_COMPLETE_AT = 0.1
_MAX_COMPLETE_AT = 1.0

# Escapes the API's JSON encoder (Go encoding/json, HTML escaping off) writes.
_SHORT_ESCAPES = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\f": "\\f",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}


def sign_playback_token(
    *,
    key_id: str,
    secret: str,
    video_id: str,
    viewer_id: str | None = None,
    expires_in: int = DEFAULT_PLAYBACK_TOKEN_LIFETIME,
    overlay_text: str | None = None,
    max_resolution: str | None = None,
    complete_at: float | None = None,
    now: float | datetime | None = None,
) -> str:
    """Sign a playback token with one of your app's playback signing keys.

    No network call. Pass the result to the player page as its ``token``
    query parameter: ``https://play.transcodely.com/v/{video_id}?token=ptk_...``.

    Args:
        key_id: The signing key's id (``psk_...``); it goes in the token's ``kid``.
        secret: The key's secret (``pss_...``), exactly as shown once at create or
            rotate. Keep it on your server.
        video_id: The video the token plays (``vid_...``).
        viewer_id: Your own opaque id for the viewer (the token's ``sub``), 1 to
            128 characters, at most 512 bytes once JSON-encoded, no control
            characters. Enables server-side viewer progress. Not an email address
            or a name: anyone who sees the token can read it.
        expires_in: Lifetime in seconds, 60 to 86400. Default 14400 (4 hours).
            Playback that runs past the expiry stops.
        overlay_text: Text drawn over the video (the token's ``ovl``), 1 to 80
            characters. A visible deterrent, not DRM; readable from the token.
        max_resolution: Highest rendition the player may pick (the token's
            ``mr``): ``"480p"``, ``"720p"``, ``"1080p"``, ``"1440p"`` or ``"2160p"``.
        complete_at: Share of the video the viewer must play before their
            progress record is completed and ``video.viewer.completed`` fires
            (the token's ``cmp``), 0.1 to 1.0. The server's default is 0.9.
        now: The signing time (Unix seconds or a timezone-aware ``datetime``);
            defaults to the current time. For tests.

    Returns:
        The token, ``"ptk_..."``.

    Raises:
        ValueError: An input is out of range. The message names the field and
            never contains the secret.
        TypeError: An input has the wrong type.

    Characters are counted as Unicode code points, as the API counts them. A
    string holding a lone surrogate is refused as invalid UTF-8.
    """
    _require_text("key_id", key_id)
    if len(key_id.encode("utf-8")) > _MAX_KEY_ID_BYTES:
        raise ValueError(f"playback token: key_id must be at most {_MAX_KEY_ID_BYTES} bytes")
    if key_id.startswith(_SECRET_PREFIX):
        # The kid is readable by anyone holding the token: never put a secret there.
        raise ValueError(
            "playback token: key_id looks like a secret (pss_...); pass the key id (psk_...)"
        )
    _require_text("secret", secret)
    _require_text("video_id", video_id)

    if isinstance(expires_in, bool) or not isinstance(expires_in, int):
        raise TypeError("playback token: expires_in must be an int number of seconds")
    if not MIN_PLAYBACK_TOKEN_LIFETIME <= expires_in <= MAX_PLAYBACK_TOKEN_LIFETIME:
        raise ValueError(
            f"playback token: expires_in must be {MIN_PLAYBACK_TOKEN_LIFETIME} to "
            f"{MAX_PLAYBACK_TOKEN_LIFETIME} seconds"
        )

    if viewer_id is not None:
        _require_str("viewer_id", viewer_id)
        if _has_surrogate(viewer_id):
            raise ValueError("playback token: viewer_id is not valid UTF-8")
        if not 1 <= len(viewer_id) <= _MAX_VIEWER_ID_CHARS:
            raise ValueError(
                f"playback token: viewer_id must be 1 to {_MAX_VIEWER_ID_CHARS} characters"
            )
        if len(_json_string(viewer_id).encode("utf-8")) - 2 > _MAX_VIEWER_ID_JSON_BYTES:
            raise ValueError(
                "playback token: viewer_id is longer than "
                f"{_MAX_VIEWER_ID_JSON_BYTES} bytes once JSON-encoded"
            )
        if any(_is_control(c) for c in viewer_id):
            raise ValueError("playback token: viewer_id must not contain control characters")

    if overlay_text is not None:
        _require_str("overlay_text", overlay_text)
        if _has_surrogate(overlay_text):
            raise ValueError("playback token: overlay_text is not valid UTF-8")
        if not 1 <= len(overlay_text) <= _MAX_OVERLAY_CHARS:
            raise ValueError(
                f"playback token: overlay_text must be 1 to {_MAX_OVERLAY_CHARS} characters"
            )

    if max_resolution is not None and max_resolution not in PLAYBACK_TOKEN_MAX_RESOLUTIONS:
        raise ValueError(
            "playback token: max_resolution must be one of "
            + ", ".join(PLAYBACK_TOKEN_MAX_RESOLUTIONS)
        )

    if complete_at is not None:
        if isinstance(complete_at, bool) or not isinstance(complete_at, (int, float)):
            raise TypeError("playback token: complete_at must be a number")
        if math.isnan(complete_at) or not _MIN_COMPLETE_AT <= complete_at <= _MAX_COMPLETE_AT:
            raise ValueError("playback token: complete_at must be a number from 0.1 to 1.0")

    exp = _unix_seconds(now) + expires_in

    header = '{"alg":"HS256","kid":' + _json_string(key_id) + ',"typ":"JWT"}'
    claims = '{"vid":' + _json_string(video_id)
    if viewer_id is not None:
        claims += ',"sub":' + _json_string(viewer_id)
    claims += ',"exp":' + str(exp)
    if overlay_text is not None:
        claims += ',"ovl":' + _json_string(overlay_text)
    if max_resolution is not None:
        claims += ',"mr":' + _json_string(max_resolution)
    if complete_at is not None:
        claims += ',"cmp":' + _json_number(float(complete_at))
    claims += "}"

    signing_input = _b64(header.encode("utf-8")) + "." + _b64(claims.encode("utf-8"))
    signature = hmac.new(
        secret.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256
    ).digest()
    return _TOKEN_PREFIX + signing_input + "." + _b64(signature)


def _require_str(field: str, value: object) -> None:
    if not isinstance(value, str):
        raise TypeError(f"playback token: {field} must be a str")


def _require_text(field: str, value: object) -> None:
    if not isinstance(value, str):
        raise TypeError(f"playback token: {field} must be a str")
    if value == "":
        raise ValueError(f"playback token: {field} is required")
    if _has_surrogate(value):
        # Checked without encoding: a UnicodeEncodeError would carry the whole
        # string (for ``secret``, the secret) on its ``object`` attribute.
        raise ValueError(f"playback token: {field} is not valid UTF-8")


def _has_surrogate(value: str) -> bool:
    return any(0xD800 <= ord(c) <= 0xDFFF for c in value)


def _is_control(c: str) -> bool:
    # C0, DEL and C1: Go's unicode.IsControl, which the API applies to the sub.
    o = ord(c)
    return o <= 0x1F or 0x7F <= o <= 0x9F


def _json_string(value: str) -> str:
    """A JSON string literal exactly as the API's encoder writes it.

    Go's encoding/json with HTML escaping off: ``"`` and ``\\`` escaped,
    ``\\b \\f \\n \\r \\t`` short escapes, other C0 characters as ``\\u00xx``,
    U+2028 and U+2029 as ``\\u2028`` / ``\\u2029``, everything else (DEL, C1,
    ``<``, ``>``, ``&``, ``/``, non-ASCII) literal.
    """
    out = ['"']
    for c in value:
        short = _SHORT_ESCAPES.get(c)
        if short is not None:
            out.append(short)
        elif ord(c) < 0x20 or c in "  ":
            out.append(f"\\u{ord(c):04x}")
        else:
            out.append(c)
    out.append('"')
    return "".join(out)


def _json_number(value: float) -> str:
    # Go writes the shortest round-trip form, and integral values without ".0".
    if value.is_integer():
        return str(int(value))
    return repr(value)


def _unix_seconds(now: float | datetime | None) -> int:
    if now is None:
        return int(time.time())
    if isinstance(now, datetime):
        return math.floor(now.timestamp())
    if isinstance(now, bool) or not isinstance(now, (int, float)):
        raise TypeError("playback token: now must be Unix seconds or a datetime")
    return math.floor(now)


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")
