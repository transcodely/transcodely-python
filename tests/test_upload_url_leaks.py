"""Presigned storage URLs must never surface in what the SDK raises.

A presigned URL is a bearer credential: anyone holding it can write to the
object until it expires. httpx puts the request URL into some exception
messages, and every httpx request exception keeps the request (with its URL)
on ``.request``, so a naively chained exception leaks it through ``str()``,
``repr()``, ``__cause__`` / ``__context__`` and a printed traceback.
"""

from __future__ import annotations

import os
import traceback
import types
from collections.abc import Callable, Iterator

import httpx
import pytest

from transcodely import APIConnectionError, Transcodely, UploadError
from transcodely.resources import uploads as uploads_mod

SIGNATURE = "c0ffee5ec2e7deadbeef"
SIGNED_URL = (
    "https://storage.invalid/bucket/vid_a1b2c3d4e5f6g7/source.mp4"
    f"?X-Amz-Credential=AKIDEXAMPLE&X-Amz-Signature={SIGNATURE}"
)
VIDEO = {"id": "vid_a1b2c3d4e5f6g7", "status": "uploading"}

Storage = Callable[[httpx.Request], httpx.Response]


def _client(storage: Storage, *, follow_redirects: bool = False) -> tuple[Transcodely, list]:
    puts: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "storage.invalid":
            puts.append(request)
            return storage(request)
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "CreateUpload":
            return httpx.Response(200, json={"video": VIDEO, "upload_url": SIGNED_URL})
        raise AssertionError(f"unexpected RPC {method}")

    c = Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=0,
        http_client=httpx.Client(
            transport=httpx.MockTransport(handler), follow_redirects=follow_redirects
        ),
    )
    return c, puts


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(uploads_mod, "_backoff", lambda stop, seconds: stop.is_set())


def _chain(err: BaseException) -> Iterator[BaseException]:
    seen: set[int] = set()
    todo: list[BaseException] = [err]
    while todo:
        e = todo.pop()
        if id(e) in seen:
            continue
        seen.add(id(e))
        yield e
        for nxt in (e.__cause__, e.__context__):
            if nxt is not None:
                todo.append(nxt)


def _assert_no_url(err: BaseException) -> None:
    texts = ["".join(traceback.format_exception(err))]
    for e in _chain(err):
        texts += [str(e), repr(e), str(e.args)]
        # httpx exceptions keep the request, URL included, on `.request`.
        try:
            request = getattr(e, "request", None)
        except RuntimeError:
            request = None
        assert request is None, f"{type(e).__name__} still carries the request"
    for text in texts:
        assert SIGNATURE not in text, text
        assert "storage.invalid" not in text, text
        assert "X-Amz-" not in text, text
    _assert_no_signature_in_frame_locals(err)


def _sdk_frames(err: BaseException) -> Iterator[types.FrameType]:
    """Every SDK frame on the tracebacks reachable from ``err``."""
    for e in _chain(err):
        tb = e.__traceback__
        while tb is not None:
            if f"{os.sep}transcodely{os.sep}" in tb.tb_frame.f_code.co_filename and (
                f"{os.sep}tests{os.sep}" not in tb.tb_frame.f_code.co_filename
            ):
                yield tb.tb_frame
            tb = tb.tb_next


def _assert_no_signature_in_frame_locals(err: BaseException) -> None:
    # Error trackers (Sentry, ...) capture the repr of every local of every
    # frame on the traceback: a signed URL held in one leaks with the error.
    frames = list(_sdk_frames(err))
    assert frames, "expected SDK frames on the traceback"
    for frame in frames:
        for name, value in frame.f_locals.items():
            text = repr(value)
            assert SIGNATURE not in text, (
                f"{frame.f_code.co_name}() local {name!r} holds the signed URL: {text[:200]}"
            )


def test_connect_failure_leaks_no_url() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"could not connect to {request.url}", request=request)

    c, puts = _client(refuse)
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"abc", filename="x.mp4", max_retries=1)
    assert len(puts) == 2  # still retried
    _assert_no_url(info.value)
    assert "ConnectError" in str(info.value)
    assert isinstance(info.value.__cause__, httpx.ConnectError)


def test_timeout_leaks_no_url() -> None:
    def slow(request: httpx.Request) -> httpx.Response:
        raise httpx.WriteTimeout(f"timed out writing to {request.url}", request=request)

    c, _ = _client(slow)
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"abc", filename="x.mp4")
    _assert_no_url(info.value)
    assert isinstance(info.value.__cause__, httpx.TimeoutException)


def test_non_2xx_with_an_xml_body_leaks_no_url() -> None:
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?><Error><Code>SignatureDoesNotMatch</Code>'
        f"<Message>bad</Message><Resource>{SIGNED_URL}</Resource>"
        f"<StringToSign>{SIGNATURE}</StringToSign></Error>"
    )

    def reject(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400, content=xml.encode(), headers={"content-type": "application/xml"}
        )

    c, _ = _client(reject)
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"abc", filename="x.mp4")
    assert info.value.http_status == 400
    _assert_no_url(info.value)


@pytest.mark.parametrize("follow_redirects", [False, True])
def test_a_redirect_is_not_followed_and_leaks_no_url(follow_redirects: bool) -> None:
    def redirect(request: httpx.Request) -> httpx.Response:
        return httpx.Response(307, headers={"location": SIGNED_URL + "&hop=2"})

    # Even an API client configured to follow redirects must not carry the
    # bytes (or the signed URL) to wherever a storage endpoint points.
    c, puts = _client(redirect, follow_redirects=follow_redirects)
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"abc", filename="x.mp4")
    assert len(puts) == 1
    assert info.value.http_status == 307
    _assert_no_url(info.value)


def test_an_unexpected_httpx_error_is_wrapped_too() -> None:
    # Not a TransportError: before the fix it escaped put_file unwrapped.
    def broken(request: httpx.Request) -> httpx.Response:
        raise httpx.DecodingError(f"bad response from {request.url}", request=request)

    c, puts = _client(broken)
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"abc", filename="x.mp4", max_retries=2)
    assert len(puts) == 1  # not a transport failure: not retried
    _assert_no_url(info.value)


def test_api_connection_errors_leak_no_url() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(
            f"could not connect to {request.url}?X-Amz-Signature={SIGNATURE}", request=request
        )

    c = Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(refuse)),
    )
    with pytest.raises(APIConnectionError) as info:
        c.jobs.get("job_a1b2c3d4e5f6")
    _assert_no_url(info.value)
    assert "api.invalid" not in "".join(traceback.format_exception(info.value))
    assert isinstance(info.value.__cause__, httpx.ConnectError)


def test_multipart_part_failure_keeps_no_signed_url_in_frame_locals() -> None:
    size = uploads_mod.MIN_PART_SIZE * 2

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "storage.invalid":
            return httpx.Response(400, content=b"<Error><Code>AccessDenied</Code></Error>")
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "CreateMultipartUpload":
            parts = [
                {"part_number": n, "upload_url": f"{SIGNED_URL}&partNumber={n}"} for n in (1, 2)
            ]
            return httpx.Response(200, json={"video": VIDEO, "upload_id": "2~AbC", "parts": parts})
        if method == "AbortMultipartUpload":
            return httpx.Response(200, json={})
        raise AssertionError(f"unexpected RPC {method}")

    c = Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    with pytest.raises(UploadError) as info:
        c.uploads.put_file(b"\0" * size, filename="x.mp4", part_size=uploads_mod.MIN_PART_SIZE)
    assert info.value.http_status == 400
    _assert_no_url(info.value)


def test_stream_connection_errors_leak_no_url() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(
            f"could not connect to {request.url}?X-Amz-Signature={SIGNATURE}", request=request
        )

    c = Transcodely(
        api_key="ak_test",
        base_url="https://api.invalid",
        max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(refuse)),
    )
    with pytest.raises(APIConnectionError) as info:
        list(c.jobs.watch("job_a1b2c3d4e5f6", max_reconnects=0))
    _assert_no_url(info.value)
    assert "api.invalid" not in "".join(traceback.format_exception(info.value))
    assert isinstance(info.value.__cause__, httpx.ConnectError)
