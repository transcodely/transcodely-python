"""Request dicts: unknown names and enum words warn, messages and datetimes convert."""

from __future__ import annotations

import warnings
from datetime import datetime, timezone
from typing import Any

import httpx
import pytest

from tests._wire import Recorder, client
from transcodely import HighlightsConfig
from transcodely.webhooks.types import RESOURCE_DECODERS

VIDEO = {"video": {"id": "vid_a1b2c3d4e5f6g7"}}
JOB = {"job": {"id": "job_a1b2c3d4e5f6"}}


def test_a_misspelled_field_warns_and_is_still_sent_without_it() -> None:
    rec = Recorder({"CreateFromUrl": VIDEO})
    with pytest.warns(UserWarning, match="visiblity") as caught:
        video = client(rec).videos.create_from_url(
            url="https://example.com/a.mp4", visiblity="private"
        )
    assert video.id == "vid_a1b2c3d4e5f6g7"
    assert "visiblity" not in rec.body()
    assert len(caught) == 1
    # Points at the caller's line, not into the SDK.
    assert caught[0].filename == __file__
    assert "CreateFromUrlRequest" in str(caught[0].message)
    # The value may be anything, a credential included: never repeat it.
    assert "private" not in str(caught[0].message)


def test_nested_fields_and_enum_words_are_named_by_path() -> None:
    rec = Recorder({"Create": JOB})
    with pytest.warns(UserWarning) as caught:
        client(rec).jobs.create(
            input_url="https://example.com/a.mp4",
            priority="urgent",
            outputs=[
                {"type": "mp4", "video": [{"codec": "h264", "quality": "premum"}]},
                {"type": "mp4", "vidoe": []},
            ],
        )
    text = "\n".join(str(w.message) for w in caught)
    assert "outputs[0].video[0].quality" in text
    assert "'premum'" in text
    assert "premium" in text  # the words that would have worked
    assert "outputs[1].vidoe" in text
    assert "priority" in text


def test_repeated_enum_words_are_checked() -> None:
    rec = Recorder({"Create": {"origin": {"id": "ori_a1b2c3d4e5f6"}}})
    with pytest.warns(UserWarning, match=r"permissions\[1\]"):
        client(rec).origins.create(name="x", permissions=["read", "wirte"])
    assert rec.body()["permissions"] == ["read"]


def test_correct_requests_do_not_warn() -> None:
    rec = Recorder({"Create": JOB, "CreateFromUrl": VIDEO})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        client(rec).jobs.create(
            input_url="https://example.com/a.mp4",
            priority="standard",
            metadata={"any_key": "any value"},
            outputs=[
                # Lowercase word, full proto name, number, and camelCase name.
                {"type": "mp4", "video": [{"codec": "h264", "quality": "premium"}]},
                {"type": "OUTPUT_FORMAT_MP4", "disableAudio": True},
                {"type": 1},
                {"type": "1"},
            ],
        )
        client(rec).videos.create_from_url(
            url="https://example.com/a.mp4",
            expires_at=datetime(2027, 1, 1, tzinfo=timezone.utc),
        )


def test_webhook_data_with_newer_fields_never_warns() -> None:
    decode = dict(RESOURCE_DECODERS)["job."]
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        job: Any = decode({"id": "job_1", "added_later": 1, "status": "a_future_status"})
    assert job.id == "job_1"


def test_a_message_is_accepted_wherever_a_dict_is() -> None:
    rec = Recorder({"GenerateHighlights": {"highlights": []}})
    client(rec).videos.generate_highlights(
        id="vid_a1b2c3d4e5f6g7", config=HighlightsConfig(max_count=3)
    )
    assert rec.body()["config"]["max_count"] == 3


def test_the_callers_dicts_are_not_modified() -> None:
    outputs = [{"type": "mp4", "video": [{"codec": "h264"}]}]
    rec = Recorder({"Create": lambda _b: httpx.Response(200, json=JOB)})
    client(rec).jobs.create(input_url="https://example.com/a.mp4", outputs=outputs)
    assert outputs == [{"type": "mp4", "video": [{"codec": "h264"}]}]
