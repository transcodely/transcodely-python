"""The codec works on every protobuf runtime the package allows."""

from __future__ import annotations

from typing import Any

import pytest

from transcodely._codec import json_codec
from transcodely.v1 import common_pb2, job_pb2


class _OldField:
    """A field descriptor as protobuf before 6.31 exposes it: no ``is_repeated``."""

    def __init__(self, field: Any) -> None:
        self._field = field

    def __getattr__(self, name: str) -> Any:
        if name == "is_repeated":
            raise AttributeError("'FieldDescriptor' object has no attribute 'is_repeated'")
        if name == "label":
            repeated = "outputs", "statuses"
            return 3 if self._field.name in repeated else 1
        return getattr(self._field, name)


@pytest.mark.parametrize(
    ("message", "name", "repeated"),
    [
        (job_pb2.CreateJobRequest, "outputs", True),
        (job_pb2.CreateJobRequest, "priority", False),
        (job_pb2.ListJobsRequest, "statuses", True),
    ],
)
def test_repeated_fields_are_recognised_without_is_repeated(
    message: Any, name: str, repeated: bool
) -> None:
    field = message.DESCRIPTOR.fields_by_name[name]
    assert json_codec.is_repeated_field(field) is repeated
    assert json_codec.is_repeated_field(_OldField(field)) is repeated


def test_a_request_with_nested_enums_round_trips() -> None:
    req = job_pb2.CreateJobRequest(input_url="https://example.com/a.mp4")
    req.outputs.add().type = common_pb2.OUTPUT_FORMAT_HLS
    wire = json_codec.serialize(req)
    assert b'"hls"' in wire
    assert json_codec.deserialize(wire, job_pb2.CreateJobRequest()) == req
