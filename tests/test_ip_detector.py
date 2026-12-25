import pytest
from core.api_providers import (IPWhoIsProvider, IPApiProvider, ProviderError,
                                provider_for, alternate_provider)
from core.ip_detector import IPDetector

def test_ipwhois_parse():
    data = {"success": True, "ip": "1.1.1.1", "country": "Australia",
            "city": "Sydney", "timezone": {"id": "Australia/Sydney"}}
    assert IPWhoIsProvider().parse(data)["timezone"] == "Australia/Sydney"

def test_reject_bad_ip():
    data = {"success": True, "ip": "not-an-ip", "timezone": {"id": "UTC"}}
    with pytest.raises(Exception):
        IPWhoIsProvider().parse(data)

def test_ipapi_parse():
    data = {"ip":"8.8.8.8","country_name":"United States","city":"Mountain View","timezone":"America/Los_Angeles"}
    assert IPApiProvider().parse(data)["ip"] == "8.8.8.8"

def test_provider_registry():
    assert isinstance(provider_for("ipwhois"), IPWhoIsProvider)
    assert isinstance(provider_for("ipapi.co"), IPApiProvider)
    assert isinstance(provider_for(None), IPWhoIsProvider)
    assert isinstance(alternate_provider("ipwho.is"), IPApiProvider)
    assert isinstance(alternate_provider("ipapi.co"), IPWhoIsProvider)

def test_reallyfreegeoip_parse():
    from core.api_providers import ReallyFreeGeoIPProvider
    data = {"ip":"8.8.8.8","country_name":"United States","city":"Mountain View","time_zone":"America/Los_Angeles"}
    result = ReallyFreeGeoIPProvider().parse(data)
    assert result["ip"] == "8.8.8.8"
    assert result["timezone"] == "America/Los_Angeles"
    assert result["provider"] == "reallyfreegeoip.org"

def test_detector_provider_selection():
    primary_only = IPDetector({"primary_provider": "ipapi", "fallback_enabled": False})
    assert [p.name for p in primary_only._providers()] == ["ipapi.co"]
    both = IPDetector({"primary_provider": "ipapi.co", "fallback_enabled": True})
    assert [p.name for p in both._providers()] == ["ipapi.co", "ipwho.is"]

def test_detector_proxy_trust_env(monkeypatch):
    import core.ip_detector as module
    captured = []
    class DummyClient:
        def __init__(self, **kwargs):
            captured.append(kwargs)
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
    monkeypatch.setattr(module.httpx, "Client", DummyClient)
    IPDetector({})._client()
    assert captured[-1]["trust_env"] is True
    IPDetector({"http_proxy": "http://127.0.0.1:8080",
                "socks_proxy": "socks5://127.0.0.1:1080"})._client()
    assert captured[-1]["trust_env"] is False
    assert captured[-1]["proxy"] == "socks5://127.0.0.1:1080"
