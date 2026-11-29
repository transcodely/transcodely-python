"""Auto-surfaced fields from api 5.52: embed domains, effective limits,
video truncation, billing checkout, sign-up attribution."""

from __future__ import annotations

import inspect

import pytest

from tests._wire import Recorder, client, error
from transcodely import APIError, types
from transcodely._transport import transport as transport_mod
from transcodely.resources.apps import Apps
from transcodely.v1 import app_pb2, common_pb2, video_pb2

_APP = {"id": "app_k1l2m3n4o5", "name": "Courses"}


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(transport_mod.time, "sleep", lambda _s: None)


def test_update_hosting_config_sends_allowed_embed_domains() -> None:
    rec = Recorder({"UpdateHostingConfig": {"app": _APP}})
    client(rec).apps.update_hosting_config(
        id="app_k1l2m3n4o5",
        hosting_config={"allowed_embed_domains": ["example.com", "*.example.com"]},
    )
    body = rec.body()
    assert rec.path() == "/transcodely.v1.AppService/UpdateHostingConfig"
    assert body["hosting_config"]["allowed_embed_domains"] == ["example.com", "*.example.com"]
    assert body["clear_allowed_embed_domains"] is False


def test_update_hosting_config_sends_clear_allowed_embed_domains() -> None:
    rec = Recorder({"UpdateHostingConfig": {"app": _APP}})
    client(rec).apps.update_hosting_config(id="app_k1l2m3n4o5", clear_allowed_embed_domains=True)
    body = rec.body()
    assert body["clear_allowed_embed_domains"] is True
    # No hosting_config at all, so no other hosting setting is touched.
    assert "hosting_config" not in body


def test_hosting_config_decodes_allowed_embed_domains() -> None:
    rec = Recorder(
        {"Get": {"app": {**_APP, "hosting_config": {"allowed_embed_domains": ["example.com"]}}}}
    )
    app = client(rec).apps.get("app_k1l2m3n4o5")
    assert list(app.hosting_config.allowed_embed_domains) == ["example.com"]


def test_get_effective_limits_reads_them_from_get_app() -> None:
    rec = Recorder(
        {
            "Get": {
                "app": _APP,
                "effective_limits": {
                    "max_output_duration_seconds": 300,
                    "allowed_quality_tiers": ["economy", "standard"],
                    "free_tier": True,
                },
            }
        }
    )
    limits = client(rec).apps.get_effective_limits("app_k1l2m3n4o5")
    assert rec.path() == "/transcodely.v1.AppService/Get"
    assert rec.body() == {"id": "app_k1l2m3n4o5"}
    assert isinstance(limits, app_pb2.AppEffectiveLimits)
    assert limits.max_output_duration_seconds == 300
    assert list(limits.allowed_quality_tiers) == [
        common_pb2.QUALITY_TIER_ECONOMY,
        common_pb2.QUALITY_TIER_STANDARD,
    ]
    assert limits.free_tier is True


def test_get_effective_limits_is_none_when_absent() -> None:
    rec = Recorder({"Get": {"app": _APP}})
    assert client(rec).apps.get_effective_limits("app_k1l2m3n4o5") is None


def test_get_effective_limits_takes_id_and_opts() -> None:
    assert list(inspect.signature(Apps.get_effective_limits).parameters) == ["self", "id", "opts"]


def test_video_truncation_decodes() -> None:
    rec = Recorder(
        {
            "Get": {
                "video": {
                    "id": "vid_a1b2c3d4e5f6g7",
                    "truncation": {
                        "reason": "free_tier_limit",
                        "source_duration_seconds": 1800.5,
                        "encoded_duration_seconds": 300,
                    },
                }
            }
        }
    )
    v = client(rec).videos.get("vid_a1b2c3d4e5f6g7")
    assert v.HasField("truncation")
    assert v.truncation.reason == video_pb2.VIDEO_TRUNCATION_REASON_FREE_TIER_LIMIT
    assert v.truncation.source_duration_seconds == pytest.approx(1800.5)
    assert v.truncation.encoded_duration_seconds == 300


def test_whole_video_has_no_truncation() -> None:
    rec = Recorder({"Get": {"video": {"id": "vid_a1b2c3d4e5f6g7"}}})
    assert not client(rec).videos.get("vid_a1b2c3d4e5f6g7").HasField("truncation")


def test_create_billing_session_returns_the_checkout() -> None:
    rec = Recorder(
        {
            "CreateBillingPortalSession": {
                "checkout": {
                    "object": "billing_checkout_session",
                    "url": "https://checkout.example/abc",
                    "expires_at": "2026-12-01T10:00:00Z",
                }
            }
        }
    )
    c = client(rec)
    res = c.billing.create_billing_session()
    assert res.HasField("checkout")
    assert not res.HasField("session")
    assert res.checkout.url == "https://checkout.example/abc"
    # The older method still returns the (now empty) session, as documented.
    assert c.billing.create_portal_session().url == ""


def test_create_billing_session_returns_the_portal_session() -> None:
    rec = Recorder({"CreateBillingPortalSession": {"session": {"url": "https://portal.example/s"}}})
    res = client(rec).billing.create_billing_session()
    assert res.HasField("session")
    assert res.session.url == "https://portal.example/s"


def test_billing_setup_unavailable_surfaces_after_retries() -> None:
    refusal = error(503, "unavailable", "We could not finish", "billing_setup_unavailable")
    rec = Recorder({"CreateBillingPortalSession": [refusal, refusal]})
    with pytest.raises(APIError) as info:
        client(rec, max_retries=1).billing.create_billing_session()
    assert info.value.code == "billing_setup_unavailable"
    assert len(rec.requests) == 2


def test_organization_create_passes_signup_attribution() -> None:
    rec = Recorder({"Create": {"organization": {"id": "org_f6g7h8i9j0"}}})
    client(rec).organizations.create(
        name="Acme", slug="acme", signup_attribution={"utm_source": "newsletter"}
    )
    assert rec.body()["signup_attribution"] == {"utm_source": "newsletter"}


def test_new_types_are_re_exported() -> None:
    for name in (
        "AppEffectiveLimits",
        "VideoTruncation",
        "VideoTruncationReason",
        "BillingCheckoutSession",
        "SignupAttribution",
        "VimeoImportSource",
    ):
        assert name in types.__all__, name
        assert getattr(types, name) is not None
