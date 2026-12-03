"""Let one viewer watch a video (private ones included) with a playback token.

Two ways to get a token:

1. Ask the API to mint one: no secret on your side, one request per token.
2. Sign it locally with a playback signing key: no network call per token.
   Set TRANSCODELY_PLAYBACK_KEY_ID ("psk_...") and TRANSCODELY_PLAYBACK_SECRET
   ("pss_...", shown once when the key is created or rotated) to try it.

Run this on your server, never in a browser, and do not log tokens or secrets.

usage: python 08_playback_token.py <video_id> <viewer_id>
"""

import os
import sys

from transcodely import Transcodely, sign_playback_token


def main() -> None:
    if len(sys.argv) < 3:
        print("usage: python 08_playback_token.py <video_id> <viewer_id>", file=sys.stderr)
        sys.exit(1)
    video_id, viewer_id = sys.argv[1], sys.argv[2]

    # 1. Minted by the API.
    with Transcodely(api_key=os.environ["TRANSCODELY_API_KEY"]) as client:
        minted = client.videos.create_playback_token(
            video_id=video_id,
            viewer_id=viewer_id,  # your own opaque id, never an email or a name
            expires_in=4 * 3600,
        )
        print("player URL (API):  ", minted.player_url)
        print("expires at:        ", minted.expires_at.ToDatetime().isoformat())

    # 2. Signed locally.
    key_id = os.environ.get("TRANSCODELY_PLAYBACK_KEY_ID")
    secret = os.environ.get("TRANSCODELY_PLAYBACK_SECRET")
    if key_id and secret:
        token = sign_playback_token(
            key_id=key_id,
            secret=secret,
            video_id=video_id,
            viewer_id=viewer_id,
            expires_in=4 * 3600,
        )
        print("player URL (local):", f"https://play.transcodely.com/v/{video_id}?token={token}")
        print(f'<iframe src="https://play.transcodely.com/v/{video_id}?token={token}"></iframe>')


if __name__ == "__main__":
    main()
