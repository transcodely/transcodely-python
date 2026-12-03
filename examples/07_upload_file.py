"""Upload a local video file, then wait until it is ready to play.

usage: python 07_upload_file.py <path-to-video> [title]
"""

import os
import sys

from transcodely import Transcodely, UploadProgress, VideoFailedError, WaitTimeoutError


def show_progress(p: UploadProgress) -> None:
    print(f"\ruploading: {p.percent:3d}% ({p.parts_completed}/{p.total_parts} parts)", end="")


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: python 07_upload_file.py <path-to-video> [title]", file=sys.stderr)
        sys.exit(1)
    path = sys.argv[1]
    title = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(path)

    with Transcodely(api_key=os.environ["TRANSCODELY_API_KEY"]) as client:
        video = client.uploads.put_file(
            path,
            title=title,
            visibility="unlisted",
            on_progress=show_progress,
        )
        print(f"\nuploaded: {video.id} ({video.status})")

        try:
            video = client.videos.wait_until_ready(video.id, timeout=1800)
        except VideoFailedError as err:
            print(f"failed: {err}", file=sys.stderr)
            sys.exit(1)
        except WaitTimeoutError:
            print(f"still processing after 30 minutes: {video.id}", file=sys.stderr)
            sys.exit(2)

        print("ready")
        print("  playback:", video.playback_url)
        print("  embed:   ", video.embed_url)


if __name__ == "__main__":
    main()
