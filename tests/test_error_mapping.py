"""Tests for HTTP-status → typed exception mapping."""

from __future__ import annotations

import pytest

from transcodely._transport.error_mapping import (
    connection_error,
    map_http_error,
)
from transcodely.errors import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    ConflictError,
    InvalidRequestError,
    NotFoundError,
    PermissionError,
    PreconditionError,
    RateLimitError,
)


def _err(status: int, body=None, headers=None):  # type: ignore[no-untyped-def]
    return map_http_error(status=status, body=body or {}, headers=headers or {})


@pytest.mark.parametrize(
    "status,exc",
    [
        (401, AuthenticationError),
        (403, PermissionError),
        (404, NotFoundError),
        (409, ConflictError),
        (412, PreconditionError),
        (422, InvalidRequestError),
        (400, InvalidRequestError),  # generic 4xx
        (500, APIError),
        (502, APIError),
        (503, APIError),
    ],
)
def test_status_maps_to_typed_exception(status: int, exc: type[Exception]) -> None:
    err = _err(status)
    assert isinstance(err, exc)
    assert err.http_status == status


# A recorded billing_past_due refusal as it arrives on the wire.
_BILLING_PAST_DUE: dict[str, object] = {
    "code": "failed_precondition",
    "message": "billing past due: new jobs are paused until the overdue invoice is paid",
    "details": [
        {
            "type": "transcodely.v1.ErrorDetails",
            "value": "",
            "debug": {
                "code": "billing_past_due",
                "message": (
                    "billing past due: new jobs are paused until the overdue invoice is paid"
                ),
            },
        }
    ],
}


class TestFailedPrecondition:
    """The API (connect-go v1.18.1) sends failed_precondition as HTTP 400, never 412."""

    def test_failed_precondition_body_on_400_is_precondition_error(self) -> None:
        err = _err(400, body=_BILLING_PAST_DUE, headers={"x-request-id": "req_abc"})
        assert isinstance(err, PreconditionError)
        assert err.http_status == 400
        assert err.type == "failed_precondition"
        assert err.code == "billing_past_due"
        assert err.request_id == "req_abc"

    def test_failed_precondition_bytes_body_is_precondition_error(self) -> None:
        body = b'{"code": "failed_precondition", "message": "nothing outstanding"}'
        assert isinstance(_err(400, body=body), PreconditionError)

    def test_invalid_argument_body_on_400_stays_invalid_request(self) -> None:
        err = _err(400, body={"code": "invalid_argument", "message": "bad crf"})
        assert isinstance(err, InvalidRequestError)
        assert not isinstance(err, PreconditionError)


class TestRateLimitError:
    def test_429_maps_to_rate_limit_error(self) -> None:
        err = _err(429, headers={"retry-after": "5"})
        assert isinstance(err, RateLimitError)
        assert err.retry_after_ms == 5_000

    def test_no_retry_after_header(self) -> None:
        err = _err(429)
        assert isinstance(err, RateLimitError)
        assert err.retry_after_ms is None

    def test_negative_retry_after_clamped_to_zero(self) -> None:
        err = _err(429, headers={"retry-after": "-3"})
        assert isinstance(err, RateLimitError)
        assert err.retry_after_ms == 0

    def test_unparseable_retry_after_is_none(self) -> None:
        err = _err(429, headers={"retry-after": "not-a-number"})
        assert isinstance(err, RateLimitError)
        assert err.retry_after_ms is None


class TestPayloadExtraction:
    def test_propagates_server_code_message_type_and_field_violations(self) -> None:
        body = {
            "code": "invalid_argument",
            "message": "validation failed",
            "details": [
                {
                    "type": "transcodely.v1.ErrorDetails",
                    "debug": {
                        "code": "JOB_INPUT_URL_INVALID",
                        "field_violations": [
                            {"field": "input_url", "description": "must be a valid URL"}
                        ],
                    },
                }
            ],
        }
        err = _err(422, body=body)
        assert str(err) == "validation failed"
        assert err.code == "JOB_INPUT_URL_INVALID"
        assert err.type == "invalid_argument"
        assert len(err.errors) == 1
        assert err.errors[0].field == "input_url"
        assert err.errors[0].description == "must be a valid URL"

    def test_accepts_camel_case_field_violations_as_fallback(self) -> None:
        body = {
            "message": "v",
            "details": [
                {
                    "debug": {
                        "fieldViolations": [{"field": "x", "description": "y"}],
                    }
                }
            ],
        }
        err = _err(422, body=body)
        assert err.errors[0].field == "x"

    def test_reads_a_protovalidate_refusal_exactly_as_the_api_sends_it(self) -> None:
        # Every API validator (protovalidate schema, codec, feature) sends this
        # one envelope: HTTP 400 invalid_argument, an ErrorDetails detail whose
        # debug is protojson (camelCase), and violations reading "[<code>] <message>".
        field = "outputs[0].content_aware.auto_abr.min_variants"
        description = (
            "[parameter_out_of_range] value must be greater than or equal to 1 "
            "and less than or equal to 20"
        )
        body = {
            "code": "invalid_argument",
            "message": f"validation failed: {field}: value must be in range",
            "details": [
                {
                    "type": "transcodely.v1.ErrorDetails",
                    "value": "CghfdmFsaWRhdGlvbl9lcnJvcg",
                    "debug": {
                        "code": "validation_error",
                        "message": "validation failed: ...",
                        "fieldViolations": [{"field": field, "description": description}],
                    },
                }
            ],
        }
        err = _err(400, body=body, headers={"x-request-id": "req_v"})
        assert isinstance(err, InvalidRequestError)
        assert err.type == "invalid_argument"
        assert err.code == "validation_error"
        assert err.request_id == "req_v"
        assert [(v.field, v.description) for v in err.errors] == [(field, description)]

    def test_reads_error_details_by_type_skipping_a_foreign_detail(self) -> None:
        body = {
            "code": "invalid_argument",
            "message": "validation failed",
            "details": [
                {
                    "type": "google.rpc.RetryInfo",
                    "debug": {
                        "code": "not_ours",
                        "fieldViolations": [{"field": "x", "description": "y"}],
                    },
                },
                {
                    "type": "transcodely.v1.ErrorDetails",
                    "debug": {
                        "code": "validation_error",
                        "fieldViolations": [
                            {
                                "field": "input_url",
                                "description": "[parameter_required] value is required",
                            }
                        ],
                    },
                },
            ],
        }
        err = _err(400, body=body)
        assert err.code == "validation_error"
        assert [(v.field, v.description) for v in err.errors] == [
            ("input_url", "[parameter_required] value is required")
        ]

    def test_degrades_cleanly_when_no_detail_is_error_details(self) -> None:
        body = {
            "code": "invalid_argument",
            "message": "validation failed",
            "details": [
                {
                    "type": "google.rpc.RetryInfo",
                    "debug": {
                        "code": "not_ours",
                        "fieldViolations": [{"field": "x", "description": "y"}],
                    },
                },
                "not-an-object",
            ],
        }
        err = _err(400, body=body)
        assert isinstance(err, InvalidRequestError)
        assert str(err) == "validation failed"
        assert err.type == "invalid_argument"
        assert err.code is None
        assert err.errors == []

    def test_captures_request_id_from_headers(self) -> None:
        err = _err(500, headers={"x-request-id": "req_abc123"})
        assert err.request_id == "req_abc123"

    def test_parses_string_body_as_json(self) -> None:
        import json

        body = json.dumps({"message": "boom"})
        assert str(_err(500, body=body)) == "boom"

    def test_falls_back_to_message_text_when_string_body_is_not_json(self) -> None:
        assert str(_err(500, body="not json")) == "not json"

    def test_decodes_bytes_body(self) -> None:
        import json

        body = json.dumps({"message": "bytes worked"}).encode("utf-8")
        assert str(_err(500, body=body)) == "bytes worked"


class TestConnectionError:
    def test_wraps_an_exception_cause_and_surfaces_message(self) -> None:
        cause = OSError("ECONNREFUSED")
        err = connection_error(cause)
        assert isinstance(err, APIConnectionError)
        assert str(err) == "ECONNREFUSED"
        assert err.__cause__ is cause

    def test_uses_override_message_when_provided(self) -> None:
        err = connection_error(OSError("x"), "transient network glitch")
        assert str(err) == "transient network glitch"


class TestErrorCodeHeader:
    """The API stamps the stable code in the ``error-code`` response header;
    the body carries an ErrorDetails code only for some refusals."""

    def test_header_only_code_fills_err_code(self) -> None:
        err = _err(
            404,
            body={"code": "not_found", "message": "Import not found."},
            headers={"error-code": "import_not_found"},
        )
        assert isinstance(err, NotFoundError)
        assert err.code == "import_not_found"
        assert err.type == "not_found"

    def test_header_only_code_on_a_precondition(self) -> None:
        err = _err(
            400,
            body={"code": "failed_precondition", "message": "Upload missing."},
            headers={"error-code": "text_track_upload_missing"},
        )
        assert isinstance(err, PreconditionError)
        assert err.code == "text_track_upload_missing"

    def test_body_detail_code_wins_over_the_header(self) -> None:
        err = _err(
            400,
            body={
                "code": "invalid_argument",
                "message": "bad",
                "details": [
                    {
                        "type": "transcodely.v1.ErrorDetails",
                        "debug": {"code": "validation_error", "field_violations": []},
                    }
                ],
            },
            headers={"error-code": "invalid_argument"},
        )
        assert err.code == "validation_error"

    def test_no_header_and_no_detail_leaves_code_empty(self) -> None:
        assert _err(404, body={"code": "not_found", "message": "x"}).code is None
