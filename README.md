# transcodely

Official Python SDK for [Transcodely](https://www.transcodely.com) — encode video into
HLS, DASH and MP4 and write it to your own S3, GCS or R2 bucket, with DRM, signed
playback and deterministic output paths. Or let Transcodely host and deliver it.

```bash
pip install transcodely
```

## Quick start

```python
import os
from transcodely import Transcodely

with Transcodely(api_key=os.environ["TRANSCODELY_API_KEY"]) as client:
    job = client.jobs.create(
        input_url="https://example.com/source.mp4",
        managed=True,  # write outputs to Transcodely-managed storage
        outputs=[{
            "type": "hls",
            "video": [
                {"codec": "h264", "resolution": "1080p"},
                {"codec": "h264", "resolution": "720p"},
            ],
        }],
        # Optional: encode only a sub-range of the input. Applies job-wide and
        # reduces cost (billing keys off the produced output duration). Omit
        # "end_seconds" (or leave 0) to encode through to the end of the input.
        clip={"start_seconds": 2, "end_seconds": 7},
    )
    print(job.id)  # "job_a1b2c3d4e5f6"

    for event in client.jobs.watch(job.id):
        print(event.job.status, event.job.progress)
        if event.job.status == 4:  # JOB_STATUS_COMPLETED
            break
```

The simplified-string form (`"hls"`, `"h264"`, `"1080p"`) is what the API actually emits over the wire — the SDK round-trips it transparently to and from the proto enum integers.

## Read the output report

Every completed output carries a report of what the produced file actually
turned out to be — measured from the encoded file rather than copied from the
request — plus the verdict of comparing those measurements against what was
asked for.

```python
from transcodely.types import OutputReport

done = client.jobs.get(job.id)

for output in done.outputs:
    if not output.HasField("report"):
        continue  # not measured — never "nothing wrong"

    report: OutputReport = output.report
    print(
        output.id,
        report.video.codec,
        f"{report.video.width}x{report.video.height}",
        f"{report.duration_seconds}s",
    )

    if not report.verdict.matches_request:
        for m in report.verdict.mismatches:
            print(f"  {m.field}: asked for {m.expected}, got {m.actual}")
```

Check `output.HasField("report")` rather than truthiness: an absent report means
"not measured", which is not the same as a report that found nothing wrong.
Branch on `m.field` — it comes from a fixed vocabulary (`video.codec`,
`video.resolution`, `duration_seconds`, …) — rather than on the values beside
it. For an ABR ladder the facts describe the highest-resolution rendition, the
same one the verdict judges; per-rendition detail stays in `variant_results`.

An output encoded with per-title content-aware analysis also carries
`report.content_aware`: the VMAF target the search aimed at, the score it reached
on its samples, the CRF it chose, and — since API 5.23.0 — the whole curve the
search measured to get there: `seed_crf` (what the rung would have used without
the search), `met_target` (whether any probe reached the VMAF target), and
`probes` (every sample point, in order, each with `crf`, `vmaf`, and
`bitrate_kbps`). It describes the SEARCH, not the delivered file — every number
is measured on short samples cut from the source, and the delivered file is
never itself scored. Check `report.HasField("content_aware")`; an ordinary
output has none. `probes` and `met_target` are empty/absent for workers older
than 1.29.0, which ran the search but didn't report its curve.

A probe's `bitrate_kbps` is derived from a sample encoded **video-only** — the
search's cuts drop audio, subtitles and data — so it's the sample's video
bitrate, not a muxed file's rate. The only defensible saving is the ratio
between the `seed_crf` probe's bitrate and the `crf_chosen` probe's: same cut,
same settings, only the CRF differs. Comparing a probe's bitrate against the
delivered output's `average_bitrate_kbps` compares two different things.

`job.execution` reports timings (queue, probe, encode, upload), chunking and
retries. The machine fields on it (`instance_id`, `instance_type`,
`instance_location`, `vcpu_count`, `memory_mb`, the CPU and memory averages and
peaks, `boot_duration_ms`, `exit_code`, `exit_reason`) are no longer populated
and read as unset.

## AI captions

Add auto-generated captions to any output with a `generate` subtitle track. Leave `language` empty (or set `"auto"`) to auto-detect the spoken language, or pass an ISO 639-2 code to force one. Captions are included for hosted videos (`managed=True` or `input_video_id`); a job that writes to your own bucket pays EUR 0.01 per source minute at list price. The fee line is listed on `job.fees` either way, at 0 when included, and produced captions appear on `job.subtitle_results` with `auto_generated=True`.

```python
# Generate captions while transcoding a new source.
client.jobs.create(
    input_url="https://example.com/source.mp4",
    managed=True,
    outputs=[{
        "type": "hls",
        "video": [{"codec": "h264", "resolution": "1080p"}],
        "subtitle_tracks": [{"operation": "generate", "language": "auto"}],
    }],
)

# Retro-caption a video you've already hosted: reference it by input_video_id and
# request a single captions-only output (no video encode).
job = client.jobs.create(
    input_video_id="vid_a1b2c3d4e5f6g7",
    outputs=[{"subtitle_tracks": [{"operation": "generate"}]}],
)

for event in client.jobs.watch(job.id):  # ends when the job finishes
    job = event.job

for result in job.subtitle_results:
    print(result.language, result.auto_generated, result.url)
for fee in job.fees:
    print(fee.fee_type, fee.amount, fee.currency)  # "captions" 0.0 for a hosted video
```

## Transcripts and insights

Every `generate` track also writes the transcript as `json`, `txt` and `md`. Ask for the opt-in insights pass (summary, key points, chapters, questions, terms, highlights) on the same track:

```python
import urllib.request

from transcodely.types import InsightsStatus, TranscriptFormat

client.jobs.create(
    input_video_id="vid_a1b2c3d4e5f6g7",
    outputs=[{"subtitle_tracks": [{
        "operation": "generate",
        "transcript": {"style": "clean"},  # default; "literal" keeps fillers
        "insights": {"enabled": True, "hint": "conference talk for developers"},
    }]}],
)

# Hosted upload or URL ingest: pass auto_captions=True, auto_insights=True to
# videos.create_upload / create_multipart_upload / create_from_url instead
# (auto_insights requires auto_captions, which are included with hosting;
# insights cost EUR 0.05 per video + EUR 0.005 per source minute at list price).

# On a hosted video each rendition carries a short-lived signed_url, re-issued on
# every read, so fetch the video right before downloading.
video = client.videos.get("vid_a1b2c3d4e5f6g7")
for track in video.text_tracks:
    for r in track.transcript_renditions:
        if r.format == TranscriptFormat.TRANSCRIPT_FORMAT_TXT and r.signed_url:
            with urllib.request.urlopen(r.signed_url) as resp:
                print(resp.read().decode("utf-8"))

for ins in video.insights:
    if ins.status == InsightsStatus.INSIGHTS_STATUS_READY:
        print(ins.summary, list(ins.key_points))
        for ch in ins.chapters:
            print(ch.start_seconds, ch.title)

# Ready-to-paste JSON-LD, video-sitemap entry and HTML fragment for your own page.
kit = client.videos.get_seo_markup(
    video_id="vid_a1b2c3d4e5f6g7",
    watch_url="https://example.com/watch/42",
)
print(kit.json_ld, kit.sitemap_entry, kit.html_fragment)
```

Jobs carry the same data on `job.subtitle_results[i].transcript_renditions` and `job.insights`. The `job.insights.ready` and `job.insights.failed` webhook events tell you when an insights pass finishes.

A hosted video that already has AI captions can get insights without transcribing again (EUR 0.05 per video + EUR 0.005 per source minute at list price, charged only when ready):

```python
# language= is needed only when the video has several AI caption tracks.
ins = client.videos.generate_insights(id="vid_a1b2c3d4e5f6g7")
print(ins.id, ins.status)  # ins_..., 1 (INSIGHTS_STATUS_PENDING)
```

The entry also appears on `video.insights`. The `video.insights.ready` and `video.insights.failed` webhook events carry the entry itself as a `TranscriptInsights` in `event.data`.

## Highlight clips

A hosted video with ready insights can get short MP4 highlight clips cut around the quotes insights picked (default up to 5 clips of 8 to 60 seconds, padded 1.5 s each side). Each clip bills its rendered minutes at your encoding rate, with no processing fee:

```python
# `language` is needed only when the video has insights in several languages;
# every `config` field is optional.
highlights = client.videos.generate_highlights(
    id="vid_a1b2c3d4e5f6g7",
    config={"max_count": 3},
)
for h in highlights:
    print(h.id, h.start_seconds, h.end_seconds, h.status)  # hl_..., 1 (VIDEO_HIGHLIGHT_STATUS_PENDING)
```

Or ask for them at upload time with `highlights={"enabled": True}` next to `auto_insights=True` (on `videos.create_upload`, `videos.create_from_url` and the multipart create). The clips appear on `video.highlights`; once one is ready it carries a `playback_url` and a `poster_url`. The `video.highlights.ready` and `video.highlights.failed` webhook events fire once the whole set has finished and carry the `Video` in `event.data`.

Each clip is rendered by an ordinary clip job, tagged with `transcodely_kind`, `transcodely_highlight_id` and `transcodely_video_id` metadata. Metadata keys starting with `transcodely_` are reserved for the platform: a job or ingest rule that sets one is refused with `parameter_invalid` on `metadata.<key>`.

## Caption translation

A hosted video with AI captions can have them translated into other languages without transcribing again. One captions-only job writes, per target language, a caption track, its transcript renditions and (on HLS) a caption rendition in the manifest; ready insights in the source language are translated too unless `include_insights=False`. Billed as the `captions_translation` fee (EUR 0.02 per source minute per language, at least EUR 0.05 per language, delivered languages only):

```python
# `source_language` is needed only when the video has several AI caption tracks.
res = client.videos.translate_captions(
    id="vid_a1b2c3d4e5f6g7",
    target_languages=["ger", "spa"],  # ISO 639-2, up to 10
)
print(res.job_id, list(res.target_languages), res.estimated_fee_eur)
for f in res.in_flight:
    print("already translating:", f.language, f.job_id)  # not requested again
```

Or ask for it at upload time with `auto_translations=["ger"]` next to `auto_captions=True`, or on a captions job with `translations` on the `generate` subtitle track. Translated tracks carry `translated_from` (the source language); translated insights entries do too. Deployments without the feature refuse it with `parameter_unsupported`.

## Guide page

A public or unlisted hosted video with ready insights or a generated transcript can have a shareable guide page (player, insights and full transcript). `video.guide_page` is the video's own setting (`"default"` follows the app's `hosting_config.guide_pages_enabled`; `"on"` / `"off"` pin it), `video.guide_page_enabled` is the resulting effective value, and `video.guide_url` is set only when the page would render:

```python
video = client.videos.update(id="vid_a1b2c3d4e5f6g7", guide_page="on")
print(video.guide_page_enabled, video.guide_url)
```

`guide_page_enabled` is absent in `video.*` webhook payloads, which do not resolve the app default (`video.HasField("guide_page_enabled")` is `False` there): read `guide_page`, or fetch the video for the effective value and URL.

## Source retention

Original source files of hosted videos are temporary. Each one is deleted when
the app's retention window ends: 7 days after the video is ready by default, or
the app's `delete_source_after_days` (1 to 3650). Renditions and playback are
never affected. The video's `source_expires_at` says when its source will go,
and the `video.source_scheduled_for_deletion` webhook fires at least 72 hours
before.

To keep a source, retain it. A retained source is kept until you release it or
delete the video. It is billed as hosted storage at the standard storage rate
and appears on the invoice as "Retained source videos". Sources inside their
retention window are free.

```python
# At creation (also on videos.create_from_url, create_upload and the multipart create).
video = client.uploads.put_file("talk.mp4", source_pinned=True)

# Or later.
client.videos.update(id=video.id, source_pinned=True)
```

While a source is stored you can download the original file. The link is a
bearer link valid for one hour by default; do not log it, and ask again for a
fresh one. A source deleted by retention (or one that never lived in
Transcodely storage) raises `PreconditionError`.

```python
src = client.videos.get_source_download_url("vid_a1b2c3d4e5f6g7")
print(src.download_url, src.expires_at.ToDatetime(), src.size_bytes, src.content_type)
```

`UsageSummary` reports retained sources as their own pair,
`retained_source_gb_avg` and `retained_source_cost`. `storage_gb_avg` and
`storage_cost` cover the deliverables only.

## Authentication

```python
client = Transcodely(api_key=os.environ["TRANSCODELY_API_KEY"])
```

API keys are opaque `ak_`-prefixed secrets — pass the full value shown once at creation time.

API keys are created from the dashboard: `api_keys.create` called with an API key raises
`PermissionError`, so a leaked key cannot mint more. A call made with an API key can revoke
only that same key (`client.api_keys.revoke(<its own ak_ id>)`), to retire a leaked or
rotated key; revoking any other key raises `PermissionError`.

## Resources

```python
client.jobs            # create / get / list / cancel / confirm / watch / get_output_download_url
client.uploads         # put_file (upload a local file: single PUT or multipart, retries, progress)
client.videos          # wait_until_ready, upload helpers, multipart, create_from_url, get / list / update / delete / watch, get_stats / list_top_videos / get_seo_markup / generate_insights / generate_highlights / translate_captions
                       #   + get_playback_series / get_source_download_url / create_playback_token
                       #   + get_viewer_progress / list_viewer_progress / delete_viewer_data
                       #   + summarize_viewer_progress / create_progress_export / get_progress_export
client.playback_signing_keys  # create / list / rotate / delete
client.imports         # create / add_items / get / list / start / update / pause / resume / cancel / list_items
                       #   + preview / update_source_credentials / export_mapping (Vimeo import: not available yet)
client.presets         # create / get / get_by_slug / list / update / duplicate / archive
client.origins         # create / get / list / update / validate / archive
client.ingest_rules    # create / get / list / update / delete / list_events / test / replay_event
client.apps            # create / get / get_effective_limits / list / update / archive / enable_hosting / update_hosting_config
client.api_keys        # create / get / list / revoke
client.organizations   # create / get / list / update / check_slug
client.billing         # list_invoices / retrieve / retrieve_upcoming / retrieve_profile / create_billing_session / create_portal_session
                       #   + retrieve_budget / set_budget / clear_budget
                       #   + retrieve_outstanding_balance / settle_outstanding_balance
client.memberships     # list / get / update_role / remove
client.users           # get_me / get / list / update_me
client.health          # check
client.webhook_endpoints  # create / retrieve / update / delete / list / rotate_secret / send_test / list_deliveries / get_health
client.events          # retrieve / list / resend
client.webhooks        # construct_event / verify_signature (signature-verification helpers)
```

## Videos

### Upload a file

`client.uploads.put_file` uploads a local file and returns the hosted video. A file that fits
in one part (25 MiB by default) goes up as a single PUT; a larger one is sent as a multipart
upload with 4 parts in flight. Each part is retried on network errors, 5xx, 408 and 429 (4
retries, jittered backoff), and a part URL that expired is signed again. If the upload cannot
finish, it is aborted on the server before the error reaches you. Up to 5 GB.

```python
from transcodely import UploadProgress


def show(p: UploadProgress) -> None:
    print(f"{p.percent}% ({p.parts_completed}/{p.total_parts} parts)")


video = client.uploads.put_file(
    "./talk.mp4",              # a path, bytes, or a binary file object
    title="Conference talk",
    visibility="unlisted",
    on_progress=show,          # before the first part, then once per part
)
print(video.id, video.status)  # "vid_...", "processing"
```

The filename and content type come from the path. For `bytes`, or a file object without a
`name`, pass `filename=`; a file object that cannot seek also needs `size_bytes=`. `app_id=`
is optional with an API key (the key's app is used). The app's hosting is set up by its first
upload, so that one can take a few seconds longer. Tune the transfer with `part_size=`,
`concurrency=`, `max_retries=`, `retry_base_delay=` and `part_timeout=`.

Failures with the bytes raise `UploadError` (`http_status` is set when the storage endpoint
answered with an HTTP error); API refusals raise their usual error classes. If the response to
the create call is lost and the SDK's retry finds the video already created,
`UploadAlreadyCreatedError` carries its `video_id` (see [Idempotency](#idempotency)). If every
byte is stored but completing the upload keeps failing for a temporary reason,
`UploadIncompleteError` carries the ids to finish it later without sending the file again:

```python
from transcodely import UploadIncompleteError

try:
    video = client.uploads.put_file("talk.mp4")
except UploadIncompleteError as err:
    if err.upload_id is None:
        video = client.videos.complete_upload(id=err.video_id).video
    else:
        video = client.videos.complete_multipart_upload(
            id=err.video_id, upload_id=err.upload_id, parts=err.parts
        ).video
```

Error messages never contain the presigned upload URLs.

### Wait until a video is ready

```python
from transcodely import VideoFailedError, WaitTimeoutError

try:
    video = client.videos.wait_until_ready(video.id, timeout=1800)
    print(video.playback_url, video.embed_url)
except VideoFailedError as err:
    print(err)  # "video vid_... failed to process: <the video's error_message>"
except WaitTimeoutError:
    print("still processing; call wait_until_ready again to keep waiting")
```

It reads the video every 2 seconds (`poll_interval=`). `timeout` is in seconds (default
1800; `None` waits without limit). `VideoFailedError` is raised when the video is in `error`,
or `archived`, `deleted` or `uploaded` (an upload made with `processing="none"`, which is
never encoded); `err.video` is the last snapshot read. A timeout cancels nothing.
Call it once the upload has completed: a video still `uploading` is waiting for its bytes, so
waiting on it runs out the whole timeout.

### Upload without processing

An upload is encoded for playback as soon as it completes. Pass `processing="none"` to store
the file and encode nothing: the video settles in status `uploaded`, is not playable, and is
used as the input of jobs you create yourself (`input_video_id`). The options that shape the
automatic encode (`preset`, `auto_captions`, `highlights`, ...) are refused alongside it, and
the content type must be `video/*`, `audio/*` or `application/octet-stream`. The stored source
follows the app's source retention, capped at the platform's default (currently 7 days): it is
deleted after that unless you pin it (`source_pinned=True`), and a pinned source is billed as a
retained source.

```python
video = client.uploads.put_file("talk.mov", processing="none")
assert video.status == "uploaded"
# Then: client.jobs.create(input_video_id=video.id, outputs=[...])
```

### Download an output file

`jobs.get_output_download_url` returns a link, valid for one hour by default, that downloads one
completed single-file output (mp4, webm, mov, mkv) of a job writing to Transcodely storage. It is a bearer link: do
not log or share it. A refusal raises `PreconditionError` whose `code` is
`output_not_completed`, `output_not_single_file` (HLS, DASH and adaptive outputs are many
files), `output_not_managed` (the job writes to your own storage) or `output_deleted`.

```python
dl = client.jobs.get_output_download_url(job.id, job.outputs[0].id)
print(dl.download_url, dl.filename, dl.expires_at.ToDatetime())
```

### Video expiry

`expires_at` deletes the whole video at, or within about an hour after, that time (source,
renditions and every file jobs
wrote for it in Transcodely storage), exactly as `videos.delete` would, including the
`video.deleted` webhook. Outputs written to your own storage are never touched. It must be
between one hour and 3650 days ahead. Pass a `datetime` (naive is taken as UTC) or an RFC 3339
string to `uploads.put_file`, the upload calls or `videos.create_from_url`, and change or clear
it with `videos.update`:

```python
from datetime import datetime, timedelta, timezone

video = client.uploads.put_file("talk.mp4", expires_at=datetime.now(timezone.utc) + timedelta(days=30))
client.videos.update(id=video.id, clear_expires_at=True)
```

### One-call ingest from a URL

`create_from_url` skips the upload dance entirely: give it a publicly-reachable
`http(s)` URL and the worker fetches it at transcode time. Managed
hosting is turned on by the app's first upload or URL ingest.

```python
video = client.videos.create_from_url(
    app_id="app_default000",
    url="https://example.com/source.mp4",
    title="Product demo",
)
print(video.id, video.status)  # "processing" — no upload step

for event in client.videos.watch(video.id):
    if event.video.status == "ready":
        print(event.video.playback_url, event.video.embed_url)
        break
```

No `video.uploaded` event fires for URL ingest (no bytes are uploaded to the
API) — subscribe to `video.ready` / `video.failed` instead to know when it's
playable.

### List and search videos

```python
page = client.videos.list(
    query="intro",           # title, description or a tag contains it, ignoring case
    tags=["course-101"],     # carries every one of these tags (exact match)
    visibility="private",    # "public", "unlisted" or "private"
    order_by="title_asc",    # "created_at_desc" (default), "title_asc", "duration_desc", "size_desc"
)
for video in page.auto_paging_iter():
    print(video.id, video.title)

# Every job whose input is that hosted video (captions, translations, insights, clips).
for job in client.jobs.list(input_video_id="vid_a1b2c3d4e5f6g7").auto_paging_iter():
    print(job.id, job.status)
```

A saved cursor is valid only with the same filters and `order_by` it was issued for. Servers
older than the release that added `query`, `tags`, `visibility` and `order_by` ignore them and
return the list unfiltered, newest first. Each rendition reports the `quality_tier` it was
encoded and billed at (`"economy"`, `"standard"` or `"premium"`) when that was recorded.

### Playback analytics

`get_stats` returns a single video's playback stats — plays, watch time, and
unique viewers — aggregated per UTC day, plus range totals. `list_top_videos`
ranks an app's videos by plays over a date range. Both accept optional
`start_date` / `end_date` (`YYYY-MM-DD`, inclusive); stats are best-effort and
roll up hourly, so recent activity can lag by up to an hour.

```python
stats = client.videos.get_stats(
    video_id="vid_abc123def456",
    start_date="2026-07-01",
    end_date="2026-07-16",
)
for day in stats.daily:
    print(day.date, day.plays, day.watch_seconds, day.unique_viewers)
print("range totals:", stats.totals.plays, stats.totals.watch_seconds)

top = client.videos.list_top_videos(app_id="app_default000", limit=10)
for video in top.items:
    print(video.video_id, video.title, video.plays, video.watch_seconds)

# Daily totals across the whole app, one row per UTC day (zero-filled), at most 90 days.
series = client.videos.get_playback_series(start_date="2026-11-01", end_date="2026-11-30")
for day in series.daily:
    print(day.date, day.plays, day.unique_viewers)
```

## Protected playback

A **playback token** lets one viewer watch one video in the hosted player, including a private
video. Tokens are signed with one of your app's **playback signing keys**.

### Signing keys

```python
created = client.playback_signing_keys.create(name="Course site")
key_id = created.key.id      # "psk_..." — goes in every token's header
secret = created.secret      # "pss_..." — shown once, here only: store it now

for key in client.playback_signing_keys.list():
    print(key.id, key.status, key.secret_hint)  # "active" / "expiring" / "expired"

# Replace a key. The old one keeps verifying tokens for expire_previous_in
# seconds (default 86400); 0 stops it at once and revokes every token it signed.
rotated = client.playback_signing_keys.rotate(key_id, expire_previous_in=3600)
key_id, secret = rotated.key.id, rotated.secret  # new id AND new secret, shown once

client.playback_signing_keys.delete(rotated.previous.id)
```

The secret is shown **once**, in the response of `create` and of `rotate`; it cannot be
retrieved again. Those responses are protobuf messages whose `print()` shows every field,
the secret included, so do not log them. At most 5 keys that have not expired per app.

### Mint a token with the API

```python
minted = client.videos.create_playback_token(
    video_id="vid_a1b2c3d4e5f6g7",
    viewer_id="user_8841",            # your own opaque id, never an email or a name
    expires_in=14400,                 # 60 to 86400 seconds, default 14400
    overlay_text="ana@example.com",   # optional, drawn over the video
    max_resolution="1080p",           # optional cap
)
print(minted.player_url)  # https://play.transcodely.com/v/vid_...?token=ptk_...
```

Call it from your server, never from a browser. Tokens are not stored and cannot be revoked
one by one: rotate the key with `expire_previous_in=0` instead.

### Sign a token locally

No network call: sign with a key you created above.

```python
from transcodely import sign_playback_token

token = sign_playback_token(
    key_id="psk_a1b2c3d4e5f6g7",
    secret=os.environ["TRANSCODELY_PLAYBACK_SECRET"],  # "pss_...", used as-is
    video_id="vid_a1b2c3d4e5f6g7",
    viewer_id="user_8841",
    expires_in=14400,
)
iframe_src = f"https://play.transcodely.com/v/vid_a1b2c3d4e5f6g7?token={token}"
```

It produces exactly the token the API would sign from the same inputs, and refuses out-of-range
input with a `ValueError` that names the field and never contains the secret. The claims are
signed, not encrypted: anyone who sees the URL can read the viewer id and the overlay text.

### Embed domains

Limit which sites may embed the app's hosted player (up to 20 hostnames, `*.` for
subdomains). Any site may embed it while the list is empty, which is the default.

```python
client.apps.update_hosting_config(
    id="app_k1l2m3n4o5",
    hosting_config={"allowed_embed_domains": ["example.com", "*.example.com"]},
)
# An empty list leaves the setting unchanged; to empty it:
client.apps.update_hosting_config(id="app_k1l2m3n4o5", clear_allowed_embed_domains=True)
```

`cors_allowed_origins` works the same way: a non-empty list replaces it, and
`clear_cors_allowed_origins=True` empties it so only the player's own origin may fetch
from the CDN.

## Viewer progress

The hosted player records how far each viewer got, for pages opened with a playback token that
carries a `viewer_id`. `played_seconds` counts what was actually played (each part once), and
`percent_played` is its share of the video.

```python
p = client.videos.get_viewer_progress(video_id="vid_a1b2c3d4e5f6g7", viewer_id="user_8841")
print(p.position_seconds, p.played_seconds, p.percent_played, p.completed)

# One viewer's records, one video's, or every video carrying a tag (a course):
for record in client.videos.list_viewer_progress(tag="course-101").auto_paging_iter():
    print(record.viewer_id, record.video_id, record.percent_played)

summary = client.videos.summarize_viewer_progress(tag="course-101")
print(summary.viewer_count, summary.viewers_completed_all)

export = client.videos.create_progress_export(tag="course-101")  # CSV, built in the background
export = client.videos.get_progress_export(export.id)            # poll until status is 2 (PROGRESS_EXPORT_STATUS_READY)
print(export.status, export.download_url)                        # link valid for one hour

# Erasure request: delete every record of one viewer in the app.
deleted = client.videos.delete_viewer_data(viewer_id="user_8841")
print(deleted.deleted_count)
```

`get_viewer_progress` raises `NotFoundError` (code `viewer_progress_not_found`) when nothing
has been recorded yet. Progress counts what was played; it does not measure attention. The
`video.viewer.completed` webhook fires once when a record first becomes completed; its
`event.data` is the `ViewerProgress`.

## Free tier: shortened videos

While an organization has no usable payment method, a hosted video longer than the free tier's
output-duration limit is processed up to that length and carries `truncation`:

```python
video = client.videos.get("vid_a1b2c3d4e5f6g7")
if video.HasField("truncation"):
    t = video.truncation
    print(f"processed {t.encoded_duration_seconds}s of {t.source_duration_seconds}s")

limits = client.apps.get_effective_limits("app_k1l2m3n4o5")
if limits is not None and limits.free_tier:
    print("free tier, up to", limits.max_output_duration_seconds, "seconds per video")
```

Adding a payment method lifts the limit for videos uploaded afterwards; a shortened video stays
shortened. A `jobs.create` job that long is refused with `output_duration_limit_exceeded`
instead.

## Vimeo import: not available yet

The SDK carries `imports.preview`, `imports.update_source_credentials`, `imports.export_mapping`
and the `vimeo` import source because the API defines them, but Vimeo import is **not available
yet**: the API refuses every request with a `vimeo` source with `InvalidRequestError` (code
`parameter_unsupported`).

## Origins

An origin tells Transcodely where to read source media from and where to write outputs. Every origin belongs to a single provider; pass exactly one provider-config field (`s3`, `gcs`, `http`, or `r2`) on create.

### Create an S3 origin

```python
origin = client.origins.create(
    name="Production S3",
    permissions=["read", "write"],
    s3={
        "bucket": "my-bucket",
        "region": "us-east-1",
        "credentials": {
            "access_key_id": os.environ["S3_ACCESS_KEY"],
            "secret_access_key": os.environ["S3_SECRET_KEY"],
        },
        # "endpoint": "https://s3.custom.example.com",  # for MinIO, Wasabi, etc.
    },
)
```

### Create a GCS origin

```python
origin = client.origins.create(
    name="Production GCS",
    permissions=["read", "write"],
    gcs={
        "bucket": "my-gcs-bucket",
        "credentials": {
            "service_account_json": os.environ["GCS_SERVICE_ACCOUNT_JSON"],
        },
    },
)
```

### Create an HTTP origin

```python
origin = client.origins.create(
    name="Public CDN",
    permissions=["read"],  # HTTP origins are read-only
    http={
        "base_url": "https://media.example.com",
        "credentials": {
            "headers": {"Authorization": f"Bearer {os.environ['MEDIA_TOKEN']}"},
        },
    },
)
```

### Create an R2 origin

R2 supports two forms. With `account_id` (32-char hex) the endpoint is derived for you, optionally with a data-residency jurisdiction:

```python
origin = client.origins.create(
    name="Production R2",
    permissions=["read", "write"],
    r2={
        "bucket": "media",
        "account_id": os.environ["R2_ACCOUNT_ID"],
        "jurisdiction": "default",  # or "eu", "fedramp"
        "credentials": {
            "access_key_id": os.environ["R2_ACCESS_KEY"],
            "secret_access_key": os.environ["R2_SECRET_KEY"],
        },
    },
)
```

Or, with an explicit `endpoint` (custom domain bound to a bucket, or a jurisdiction not yet enumerated):

```python
r2 = {
    "bucket": "media",
    "endpoint": "https://media.example.com",
    "credentials": {
        "access_key_id": os.environ["R2_ACCESS_KEY"],
        "secret_access_key": os.environ["R2_SECRET_KEY"],
    },
}
```

Provide either `account_id` or `endpoint`, never both. `jurisdiction` only applies when `account_id` is set.

## Ingest rules

An ingest rule is a standing instruction on one readable origin: *when an object
matching these filters lands, create this job for it*. Your storage provider
posts its object-created events to the rule's endpoint, and no server of yours
is in the path. Amazon S3 via SNS, Google Cloud Storage via a Pub/Sub push
subscription, Supabase Storage via a database webhook, and a generic shape for
anything else are all recognised from the payload.

```python
created = client.ingest_rules.create(
    origin_id="ori_a1b2c3d4e5f6",
    name="Watch uploads/",
    filters={
        "prefix": "uploads/",
        "suffixes": [".mp4", ".mov"],
        "min_bytes": 1024,  # ignore the zero-byte placeholder some clients write first
    },
    action={
        "outputs": [{"preset": "hls_h264_1080p_standard"}],
        "managed": True,  # host and deliver the result; use output_origin_id for your own bucket
        "priority": "standard",
    },
)

print("point your bucket notifications at", created.rule.endpoint_url)
print("secret (shown once):", created.secret)
```

`created.secret` is the **only** time the inbound secret is readable — store it
wherever the event sender will read it from. A later `get` returns just
`secret_prefix` and `secret_hint`. Lost it? `update` with `rotate_secret=True`
issues a new one, and the previous one keeps working for 24 hours so the sender
can be changed without dropping an event.

Every delivery is recorded, whether or not it became a job:

```python
for event in client.ingest_rules.list_events(rule_id=created.rule.id).auto_paging_iter():
    print(event.id, event.object_key, event.status, event.reason)
```

A `skipped` event names why in `reason` — `filter_prefix`, `filter_suffix`,
`filter_content_type`, `filter_size`, `bucket_mismatch`, `rule_disabled`,
`duplicate`, or `reserved_object` (the test file Transcodely writes when it
validates the origin). A `failed` one carries the API error code that refused the job,
such as `limit_exceeded`. Narrow the log to either with the simplified status
string: `list_events(status="skipped")`.

Deduplication is permanent: an object is identified by (rule, bucket, key,
etag), so re-sending the event or re-uploading the same bytes produces nothing.
To give an object another pass — one that arrived while the rule was paused, or
was refused while the account was over its cap — replay it:

```python
from transcodely import StorageEventStatus

replayed = client.ingest_rules.replay_event("sev_a1b2c3d4e5f6g7")
print(replayed.id, "is back in", StorageEventStatus.Name(replayed.status))
```

Only `skipped` and `failed` events can be replayed. When an `update` switches a
paused rule back on, the response reports how large that backlog is in
`events_skipped_while_disabled`.

Before wiring the provider up, dry-run a key against the rule with
`client.ingest_rules.test(...)`: it reports whether the filters match and, when
they do, the exact job request the rule would submit. Nothing is stored.

## Billing

Billing settles a whole organization, so `client.billing` needs a dashboard session token for an
organization **owner** plus the organization it is for — an API key is scoped to one app and is
rejected outright:

```python
client = Transcodely("tk_session_token", organization_id="org_f6g7h8i9j0")

client.billing.retrieve_upcoming()  # what the current period has accrued
client.billing.list_invoices(limit=12)
```

Three numbers live here and they are not interchangeable:

| Call | What it answers | Enforces? |
|---|---|---|
| `billing.retrieve_upcoming()` | What the **current period** has accrued | No |
| `billing.retrieve_budget()` | Spend against the org's own monthly budget | No — emails only |
| `billing.retrieve_outstanding_balance()` | What is **unsettled**, incl. earlier periods | Yes, at the hard stop |
| `apps.set_spend_limit(app_id, eur)` | One app's monthly cap | Yes, at 100% |

Budgets notify; limits block:

```python
client.billing.set_budget(500.0)  # emails at 50% / 80% / 100%, restricts nothing
client.billing.clear_budget()  # turns the alerts off
```

The outstanding balance is the platform's own exposure control. Reminder emails go out at 80%,
100%, 125%, 150% and 175% of `threshold_cents` and restrict nothing; only at `hard_stop_cents`
(twice the threshold) are **new** jobs refused with code `outstanding_balance_exceeded` — queued
and running work still finishes and videos keep playing. Paying lifts the block on the next
request:

```python
balance = client.billing.retrieve_outstanding_balance()
if balance.blocked and balance.settlement_available:
    result = client.billing.settle_outstanding_balance()
    print(result.settlement.invoice_id, result.balance.outstanding_cents)  # → 0
```

To add or manage a payment method, send the customer wherever `create_billing_session()` says: a
portal `session` once billing setup is complete, or a hosted `checkout` (which saves a payment
method and completes setup in one step, charging nothing) before that:

```python
setup = client.billing.create_billing_session()
redirect_to = setup.checkout.url if setup.HasField("checkout") else setup.session.url
```

`create_portal_session()` is deprecated: it returns only the portal session, which is empty when the API
answered with a checkout.

`retrieve_profile().checkout_available` says whether a first-card checkout can be started right now
for an organization without a subscription; when it is false, `create_billing_session()` raises
`billing_setup_unavailable` for such an organization, so hide the button instead of offering one that
fails.

Check `settlement_available` before offering a "pay now" action: settlement raises
`PreconditionError` with code `settlement_unavailable` where the rail is switched off, and
`nothing_outstanding` when there is nothing to pay. Job creates refused for money reasons carry
`billing_past_due` (a statement is unpaid) or `outstanding_balance_exceeded` (too much unbilled
usage) — neither clears by retrying, so back-off is the wrong response to both.

## Your prices

`client.apps.get_pricing()` lists every chargeable item with the EUR rate your app pays,
whether your account has a custom rate for it, and the public list price. Leave `app_id`
out to price the API key's own app.

```python
pricing = client.apps.get_pricing()
for entry in pricing.entries:
    if entry.HasField("base_price"):
        print(f"{entry.group_label} / {entry.label}: {entry.base_price} {pricing.currency} ({entry.unit})", "custom" if entry.custom else "")
    if entry.HasField("multiplier"):
        print(f"{entry.group_label} / {entry.label}: x{entry.multiplier}", "custom" if entry.custom else "")
```

Prices are fixed when a job is created, so a price change applies to jobs created after it.

## Errors

All exceptions inherit from `TranscodelyError`:

```python
from transcodely import (
    Transcodely,
    TranscodelyError,
    InvalidRequestError,
    NotFoundError,
    RateLimitError,
)

try:
    client.jobs.create(input_url=..., outputs=[...])
except InvalidRequestError as err:
    for v in err.errors:
        print(f"{v.field}: {v.description}")
except RateLimitError as err:
    time.sleep((err.retry_after_ms or 1000) / 1000)
except TranscodelyError as err:
    print(f"[{err.request_id}] {err.code}: {err}")
```

Every validation refusal, whether the request schema, a codec check or a feature
rule caught it, comes back as an `InvalidRequestError` listing every bad field
at once. Each violation's `description` starts with that field's error code in
brackets, for example `[parameter_out_of_range] value must be ...`, and `code`
holds the error type, such as `validation_error`, `invalid_request_error`,
`codec_error` or `feature_error`. A refusal that names no field carries no
detail, so its `code` is the API's stable error code from the `error-code`
response header instead. `type` holds the Connect code, `invalid_argument`.

Every other refusal works the same way: `code` is the stable snake_case code,
such as `limit_exceeded`, `import_not_found` or `text_track_upload_missing`.
The SDK retries a 429 only when it is a rate limit; quota refusals such as
`limit_exceeded` and `queue_limit_exceeded` are raised as `RateLimitError` after
one request, since waiting does not clear them.

| Class | Status | When |
|---|---|---|
| `APIConnectionError` | — | Network / DNS / TLS failure |
| `APIError` | 5xx | Server-side error |
| `AuthenticationError` | 401 | Bad / missing / revoked key |
| `PermissionError` | 403 | Authenticated but forbidden |
| `NotFoundError` | 404 | Resource doesn't exist |
| `ConflictError` | 409 | Idempotency conflict, slug taken |
| `IdempotentReplayError` | 409 | A retried write already succeeded; carries `resource_ids` (a `ConflictError`) |
| `RateLimitError` | 429 | Carries `retry_after_ms` |
| `InvalidRequestError` | 400 | Carries `errors: list[FieldViolation]` |
| `PreconditionError` | 400 (`failed_precondition`) | Wrong state (e.g. job not cancelable, `billing_past_due`) |

Every error carries `request_id`, `code`, `http_status`, and `raw` for debugging.

Webhook verification raises `WebhookError` (or a subclass) — see [Webhooks](#webhooks).

## Pagination

```python
# One page
page = client.jobs.list(limit=50)
print(page.items, page.next_cursor)

# All items, automatically across pages
for job in client.jobs.list(limit=50).auto_paging_iter():
    print(job.id)

# Filters stay the same on every page
failed = client.jobs.list(statuses=["failed", "canceled"], metadata={"batch": "2026-12"})
for job in failed.auto_paging_iter():
    print(job.id, job.status)

# Resume a walk later from a saved cursor
page = client.jobs.list(cursor=saved_cursor)
```

Cursors (`page.next_cursor`) are opaque strings: store them and pass them back
unchanged as `cursor=`, with the same filters; never build or parse one. An empty
cursor (`None`) means the last page. `auto_paging_iter()` does this for you and stops
with an `APIError` instead of looping if the API ever hands the same cursor out twice.
Lists that take `offset=` apply it to the first page only; later pages follow the cursor.
`videos.list()` sends `page_size=20` when you give none. On every list, a page size of `0` (or
none) means the API's default.

## Idempotency

Writes carry an `Idempotency-Key` header. The SDK generates one per call and reuses
it across that call's automatic retries, so the API recognises a retry after a lost response
instead of running the write again (keys are honoured for API-key requests, for 24 hours). A few
writes are safe to repeat and get no key unless you pass one: the upload `complete_*` and `abort_*`
calls, `set_default_caption_style`, `origins.validate` and `create_playback_token`. To make a retry
from another process or after a restart safe as well, pass your own key with `CallOptions`, on any
write method:

```python
from transcodely import CallOptions

client.jobs.cancel("job_a1b2c3d4e5f6", opts=CallOptions(idempotency_key="cancel-asset-12345"))
```

What the API answers a retry with a key it has already seen:

- **Same key, same body, same API key, first call succeeded:** the first response, unchanged.
  `client.last_idempotent_replayed` is `True` after such a replay (read it right after the
  call; it is last-writer-wins when several threads share the client).
- **Same, but the first response carried a secret or a signed URL** (an upload URL, a
  playback token, a new API key or webhook secret, ...): the API does not store those, so it
  answers `IdempotentReplayError` (a `ConflictError`, HTTP 409) whose `resource_ids` names what
  the first call created, for example `{"video_id": "vid_..."}`. Fetch it by that id instead of
  creating it again. `uploads.put_file` turns this into `UploadAlreadyCreatedError` with
  `video_id` (and `upload_id`), so the video is never orphaned.
- **Same key from another API key of the same app:** `IdempotentReplayError` with empty
  `resource_ids`.
- **Same key with a different body or a different method:** `ConflictError`, a client bug.

`jobs.create` also takes `idempotency_key=`, sent in the request body, which the API uses to
de-duplicate jobs without a time limit: a repeat returns the first job. A key given only in
`CallOptions` is used there too:

```python
client.jobs.create(
    input_url="...",
    outputs=[...],
    idempotency_key="create-job-for-asset-12345",
)
```

## Streaming watch

```python
for event in client.jobs.watch(job.id):
    print(event.event, event.job.status, event.job.progress)
```

The SDK reconnects by itself when the connection drops or goes silent, on a 5xx and on a rate limit. Watch is read-only and re-emits a SNAPSHOT on every reconnect. `max_reconnects=` (default 5) limits the failures in a row, not the length of the watch: every received event resets the count. Silence counts as a dead connection after the client's `timeout`, but never less than 30 seconds; `opts=CallOptions(timeout=...)` sets it exactly. Errors have the same classes as everywhere else (`NotFoundError` for a missing job, `AuthenticationError` for a revoked key, ...). HEARTBEAT events are filtered by default.

## Webhooks

Verify a signed delivery and get back a typed `Event`. Pass the **raw** request body (bytes or str — do not re-serialize) and the `Transcodely-Signature` header:

```python
from transcodely import construct_event, WebhookSignatureError

try:
    event = construct_event(
        request.body,                       # raw bytes/str, exactly as received
        request.headers["transcodely-signature"],
        "whsec_...",                        # your endpoint's signing secret
    )
except WebhookSignatureError:
    return Response(status_code=400)

# `event.data` is the decoded resource (a Job, JobOutput, Video, or App).
if event.type == "job.succeeded":
    print("job done:", event.data.id)
elif event.type == "video.uploaded":
    print("new video:", event.data.id)
```

`construct_event` also accepts a **list** of secrets so deliveries keep verifying during a secret rotation's overlap window:

```python
event = construct_event(body, sig_header, ["whsec_previous", "whsec_current"])
```

Tuning and errors:

- `tolerance` (default `300` seconds) bounds clock skew / replay; widen or narrow it per call.
- `WebhookSignatureError` — header malformed or no signature matched.
- `WebhookTimestampError` — timestamp outside the tolerance window.
- `WebhookPayloadError` — body isn't valid JSON or doesn't match the event envelope.

All three inherit from `WebhookError`. `client.webhooks.construct_event(...)` is an alias for the module-level function.

Manage endpoints and replay events via the API:

```python
endpoint = client.webhook_endpoints.create(
    app_id="app_123",
    url="https://example.com/hooks/transcodely",
    enabled_events=["job.succeeded", "job.failed"],   # or ["*"] for all
)
print(endpoint.secret)   # shown only on create + rotate_secret — store it now

# The same typed Event, fetched from the API instead of an HTTP delivery:
event = client.events.retrieve("evt_123")
for event in client.events.list(app_id="app_123").auto_paging_iter():
    print(event.type, event.id)

client.events.resend("evt_123")   # re-queue delivery to all subscribed endpoints
```

The 27 event types are `job.created`, `job.succeeded`, `job.failed`, `job.canceled`, `job.progress`, `job.insights.ready`, `job.insights.failed`, `output.created`, `output.ready`, `output.failed`, `output.progress`, `video.uploaded`, `video.ready`, `video.failed`, `video.deleted`, `video.source_scheduled_for_deletion`, `video.insights.ready`, `video.insights.failed`, `video.highlights.ready`, `video.highlights.failed`, `video.viewer.completed`, `app.created`, `app.updated`, `app.spend_limit_warning`, `app.spend_limit_exceeded`, `import.completed` and `import.paused`. Subscribe to `"*"` to receive all of them (including ones added later). An unrecognized future type still verifies; its `event.data` is left as a plain `dict`. The two `app.spend_limit_*` events also carry a plain `dict` (`app_id`, `period_start`, `period_end`, `limit_eur`, `spent_eur`, `threshold_pct`, `currency`), not a resource snapshot. `video.insights.*` carry a `TranscriptInsights`, `import.*` an `Import`, and `video.viewer.completed` a `ViewerProgress` (de-duplicate on `data.video_id` + `data.viewer_id`).

## Configuration

```python
Transcodely(
    api_key,                    # required
    organization_id=None,       # org_..., needed by client.billing with a session token
    base_url=None,              # default: https://api.transcodely.com
    timeout=30.0,               # seconds
    max_retries=3,
    api_version=None,           # override the pinned API version
    default_headers=None,       # dict, sent on every request
    http_client=None,           # custom httpx.Client
    logger=None,                # callable(LogEvent)
)
```

### Per-call options

Every method that makes an API call (all except `uploads.put_file`) takes
`opts=CallOptions(...)` to override the client for one call:

```python
from transcodely import CallOptions

client.jobs.cancel(
    "job_a1b2c3d4e5f6",
    opts=CallOptions(
        idempotency_key="cancel-asset-12345",  # Idempotency-Key header (writes only)
        timeout=10.0,                          # seconds
        max_retries=0,
        api_version=None,                      # Transcodely-Version for this call
        headers={"x-trace-id": "abc"},
    ),
)
```

### Misspelled fields

A field name or enum word the API does not have (`visiblity="private"`, `"quality": "premum"`)
cannot be sent. The SDK leaves it out and emits a Python `UserWarning` naming it and, for an enum,
the words that would work. To turn that into an error in your tests, run them with
`python -W error::UserWarning`.

## Request IDs

```python
client.jobs.get("job_x")
print(client.last_request_id)  # "req_..."
```

Every API response carries the API's id for the request in its `X-Request-Id` header.
`client.last_request_id` is the id of the latest response (`None` when the request got no
response), and errors carry it as `err.request_id`. Treat it as an opaque string: log it and
quote it to support, but do not parse it. `last_request_id` and `last_idempotent_replayed`
are last-writer-wins: if several threads share the client (`uploads.put_file` itself calls
the API from worker threads to re-sign part URLs), they describe whichever request finished
last, so prefer `err.request_id` on a failed call.

## Versioning

The SDK follows semver, starting at `0.1.0`. Breaking changes are allowed on minor bumps until `1.0.0`. Each release pins a specific calendar-versioned API (`Transcodely.API_VERSION`) and sends `Transcodely-Version` on every request.

## License

[MIT](LICENSE).
