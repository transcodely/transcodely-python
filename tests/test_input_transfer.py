"""Tests for ``Job.input_transfer``: how much of the source has been fetched."""

from __future__ import annotations

import json
from typing import Any

from transcodely import types
from transcodely._codec.json_codec import deserialize
from transcodely.v1 import job_pb2


def _job(**fields: Any) -> types.Job:
    payload = {"event": "progress", "job": {"id": "job_abc123def456", **fields}}
    return deserialize(json.dumps(payload).encode(), job_pb2.WatchJobResponse()).job


def test_decodes_bytes_fetched_and_source_size() -> None:
    job = _job(
        status="pending",
        input_transfer={"bytes_received": "5368709120", "total_bytes": "10737418240"},
    )
    assert isinstance(job.input_transfer, types.InputTransfer)
    assert job.input_transfer.bytes_received == 5368709120
    assert job.input_transfer.total_bytes == 10737418240


def test_unknown_source_size_is_absent_not_zero() -> None:
    job = _job(status="pending", input_transfer={"bytes_received": "2048"})
    assert job.input_transfer.bytes_received == 2048
    assert not job.input_transfer.HasField("total_bytes")


def test_absent_outside_the_fetch() -> None:
    assert not _job(status="processing").HasField("input_transfer")
