"""A small recording HTTP mock shared by the playback and viewer-progress tests."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import httpx

from transcodely import Transcodely

BASE = "https://example.invalid"

Answer = Any | Callable[[dict[str, Any]], Any]


class Recorder:
    """httpx handler that records requests and answers per RPC name.

    An answer is a JSON payload (answered 200) or an ``httpx.Response``, or a
    callable that takes the request body and returns either. A list of answers
    is consumed one per request.
    """

    def __init__(self, answers: dict[str, Answer | list[Answer]]) -> None:
        self._answers = answers
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        method = request.url.path.rsplit("/", 1)[-1]
        answer = self._answers[method]
        if isinstance(answer, list):
            answer = answer.pop(0)
        body = json.loads(request.content) if request.content else {}
        payload = answer(body) if callable(answer) else answer
        if isinstance(payload, httpx.Response):
            return payload
        return httpx.Response(200, json=payload)

    def path(self, i: int = -1) -> str:
        return self.requests[i].url.path

    def body(self, i: int = -1) -> dict[str, Any]:
        """The JSON body sent, minus zero values the codec always prints."""
        content = self.requests[i].content
        raw = json.loads(content) if content else {}
        assert_snake_case(raw)
        return without_zero_values(raw)


def assert_snake_case(value: Any) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            assert k == k.lower(), f"non snake_case key {k!r}"
            assert_snake_case(v)
    elif isinstance(value, list):
        for v in value:
            assert_snake_case(v)


def without_zero_values(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: without_zero_values(v) for k, v in value.items() if v != "" and v != []}
    if isinstance(value, list):
        return [without_zero_values(v) for v in value]
    return value


def client(rec: Recorder, *, max_retries: int = 0) -> Transcodely:
    return Transcodely(
        api_key="ak_test",
        base_url=BASE,
        max_retries=max_retries,
        http_client=httpx.Client(transport=httpx.MockTransport(rec)),
    )


def error(
    status: int, connect_code: str, message: str, error_code: str | None = None
) -> httpx.Response:
    headers = {"x-request-id": "req_test"}
    if error_code is not None:
        headers["error-code"] = error_code
    return httpx.Response(status, headers=headers, json={"code": connect_code, "message": message})
