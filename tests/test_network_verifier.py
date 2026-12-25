from core.api_providers import IPWhoIsProvider, IPApiProvider, ReallyFreeGeoIPProvider
from core.network_verifier import NetworkVerifier

FIRST = {"ip": "1.1.1.1", "timezone": "Australia/Sydney", "provider": "ipwho.is"}
SECOND = {"ip": "1.1.1.1", "timezone": "Australia/Sydney", "provider": "ipapi.co"}
THIRD = {"ip": "1.1.1.1", "timezone": "Australia/Sydney", "provider": "reallyfreegeoip.org"}

def test_verification_requires_fallback():
    result = NetworkVerifier({"fallback_enabled": False}).verify(FIRST)
    assert result["consistent"] is False

def test_verification_uses_independent_provider(monkeypatch):
    monkeypatch.setattr(IPWhoIsProvider, "fetch", lambda self, client: FIRST)
    monkeypatch.setattr(IPApiProvider, "fetch", lambda self, client: SECOND)
    monkeypatch.setattr(ReallyFreeGeoIPProvider, "fetch", lambda self, client: THIRD)
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is True
    assert result["status"] == "Consistent – Not Independently Verified"

def test_verification_falls_back_when_first_independent_provider_rate_limited(monkeypatch):
    queried = []
    def ipapi_fetch(self, client):
        queried.append("ipapi.co")
        raise Exception("ipapi.co: Client error '429 Too Many Requests'")
    def reallyfree_fetch(self, client):
        queried.append("reallyfreegeoip.org")
        return THIRD
    monkeypatch.setattr(IPApiProvider, "fetch", ipapi_fetch)
    monkeypatch.setattr(ReallyFreeGeoIPProvider, "fetch", reallyfree_fetch)
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is True
    assert queried == ["ipapi.co", "reallyfreegeoip.org"]

def test_verification_blocks_disagreement(monkeypatch):
    monkeypatch.setattr(IPApiProvider, "fetch", lambda self, client: {**SECOND, "ip": "8.8.8.8"})
    monkeypatch.setattr(ReallyFreeGeoIPProvider, "fetch", lambda self, client: THIRD)
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is False
    assert result["status"] == "Unverified"

def test_verification_blocks_when_all_independent_providers_fail(monkeypatch):
    monkeypatch.setattr(IPApiProvider, "fetch", lambda self, client: (_ for _ in ()).throw(Exception("429")))
    monkeypatch.setattr(ReallyFreeGeoIPProvider, "fetch", lambda self, client: (_ for _ in ()).throw(Exception("timeout")))
    queried_primary = []
    def ipwhois_fetch(self, client):
        queried_primary.append("ipwho.is")
        return FIRST
    monkeypatch.setattr(IPWhoIsProvider, "fetch", ipwhois_fetch)
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is False
    assert result["status"] == "Unverified"
    assert queried_primary == []
