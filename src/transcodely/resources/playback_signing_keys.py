"""Playback signing key resource — the secrets that sign playback tokens.

A playback token lets one viewer watch one video in the hosted player,
including a private video. Your server can sign tokens itself with a key
(:func:`transcodely.sign_playback_token`, no network call) or mint them with
``client.videos.create_playback_token``.

A key's secret (``pss_...``) is shown **once**: in the response of
:meth:`PlaybackSigningKeys.create` and of :meth:`PlaybackSigningKeys.rotate`.
It cannot be retrieved again; ``list`` shows only ``secret_hint``, the last
four characters. Store the key id (``psk_...``, it goes in the token's
``kid``) together with the secret.

The responses that carry a secret are generated protobuf messages, whose
``str()`` / ``repr()`` print every field, the secret included: do not log them.
"""

from __future__ import annotations

from typing import Any

from .._transport.transport import CallOptions, Transport
from ..pagination import Page, PageContents
from ..v1 import playback_pb2
from ._helpers import fill_from_dict, kwargs_options

_SERVICE = "transcodely.v1.PlaybackSigningKeyService"


class PlaybackSigningKeys:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    def create(
        self, *, opts: CallOptions | None = None, **kwargs: Any
    ) -> playback_pb2.CreatePlaybackSigningKeyResponse:
        """Create a playback signing key. The secret is shown only in this response.

        Optional kwargs: ``name`` (up to 100 characters, e.g. ``"WordPress
        site"``) and ``app_id`` (API-key callers may omit it: their key's app is
        used). Returns the whole response: ``.key`` (the
        :class:`~transcodely.types.PlaybackSigningKey`) and ``.secret``
        (``"pss_..."``). Store the secret now; it cannot be retrieved again.

        At most 5 keys that have not expired per app; a sixth is refused with
        failed_precondition (code ``playback_signing_key_limit_reached``).

        Sent with an Idempotency-Key, so an automatic retry after a lost
        response never creates a second key: it is refused with a
        :class:`~transcodely.ConflictError` instead (the key was created, its
        secret is lost; delete it and create another).
        """
        req = fill_from_dict(playback_pb2.CreatePlaybackSigningKeyRequest(), kwargs)
        return self._t.unary(
            _SERVICE,
            "Create",
            req,
            playback_pb2.CreatePlaybackSigningKeyResponse(),
            kwargs_options(opts),
        )

    def list(
        self,
        *,
        app_id: str | None = None,
        opts: CallOptions | None = None,
    ) -> Page[playback_pb2.PlaybackSigningKey]:
        """An app's playback signing keys, newest first, expired ones included (at most 100).

        Returns a :class:`~transcodely.Page` like every other list. The RPC has
        no pagination (it returns every key, at most 100), so the page is
        always the only one: ``next_cursor`` is ``None``.

        Secrets are never returned; ``secret_hint`` shows the last four
        characters. ``status`` is ``"active"``, ``"expiring"`` (after a rotation,
        until ``expires_at``) or ``"expired"``.
        """

        def fetch(_cursor: str | None) -> PageContents[playback_pb2.PlaybackSigningKey]:
            req = playback_pb2.ListPlaybackSigningKeysRequest()
            if app_id is not None:
                req.app_id = app_id
            res = self._t.unary(
                _SERVICE, "List", req, playback_pb2.ListPlaybackSigningKeysResponse(), opts
            )
            return PageContents(items=list(res.keys), next_cursor=None)

        return Page(fetch)

    def rotate(
        self,
        id: str,
        *,
        expire_previous_in: int | None = None,
        name: str | None = None,
        opts: CallOptions | None = None,
    ) -> playback_pb2.RotatePlaybackSigningKeyResponse:
        """Replace a key with a NEW key (new id, new secret).

        The old key keeps verifying tokens for ``expire_previous_in`` seconds (0
        to 604800, default 86400) so your servers can switch over; ``0`` stops
        it at once, which is how issued tokens are revoked. ``name`` names the
        new key (default: the old key's name).

        Returns the whole response: ``.key`` (the new key), ``.secret`` (its
        secret, shown only here) and ``.previous`` (the old key, now
        ``"expiring"`` or ``"expired"``). Store both the new id and the new
        secret: the id goes in the token's ``kid``.

        A key that was already rotated cannot be rotated again
        (failed_precondition, code ``playback_signing_key_already_rotated``):
        rotate its replacement. Sent with an Idempotency-Key, so an automatic
        retry after a lost response never rotates twice: it is refused with a
        :class:`~transcodely.ConflictError` (the new key exists, its secret is
        lost; rotate the new key, whose ``rotated_from`` is this id).
        """
        req = playback_pb2.RotatePlaybackSigningKeyRequest(id=id)
        if expire_previous_in is not None:
            req.expire_previous_in = expire_previous_in
        if name is not None:
            req.name = name
        return self._t.unary(
            _SERVICE, "Rotate", req, playback_pb2.RotatePlaybackSigningKeyResponse(), opts
        )

    def delete(self, id: str, opts: CallOptions | None = None) -> playback_pb2.PlaybackSigningKey:
        """Delete a key: it expires now, and every token it signed stops opening the player.

        A player page that is already open keeps playing until its stream URLs
        expire (the earlier of the token's ``exp`` and 6 hours after that page
        load). The key stays listed with status ``"expired"``; it is returned.
        """
        req = playback_pb2.DeletePlaybackSigningKeyRequest(id=id)
        return self._t.unary(
            _SERVICE, "Delete", req, playback_pb2.DeletePlaybackSigningKeyResponse(), opts
        ).key
