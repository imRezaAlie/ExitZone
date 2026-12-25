from core.api_providers import IPWhoIsProvider, IPApiProvider
from core.network_verifier import NetworkVerifier

FIRST = {"ip": "1.1.1.1", "timezone": "Australia/Sydney", "provider": "ipwho.is"}
SECOND = {"ip": "1.1.1.1", "timezone": "Australia/Sydney", "provider": "ipapi.co"}

def test_verification_requires_fallback():
    result = NetworkVerifier({"fallback_enabled": False}).verify(FIRST)
    assert result["consistent"] is False

def test_verification_uses_independent_provider(monkeypatch):
    monkeypatch.setattr(IPWhoIsProvider, "fetch", lambda self, client: FIRST)
    monkeypatch.setattr(IPApiProvider, "fetch", lambda self, client: SECOND)
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is True
    assert result["status"] == "Consistent – Not Independently Verified"

def test_verification_queries_other_provider_after_fallback(monkeypatch):
    queried = []
    def ipapi_fetch(self, client):
        queried.append("ipapi.co")
        return SECOND
    def ipwhois_fetch(self, client):
        queried.append("ipwho.is")
        return FIRST
    monkeypatch.setattr(IPApiProvider, "fetch", ipapi_fetch)
    monkeypatch.setattr(IPWhoIsProvider, "fetch", ipwhois_fetch)
    result = NetworkVerifier({"fallback_enabled": True}).verify(SECOND)
    assert result["consistent"] is True
    assert queried == ["ipwho.is"]

def test_verification_blocks_disagreement(monkeypatch):
    monkeypatch.setattr(IPApiProvider, "fetch", lambda self, client: {**SECOND, "ip": "8.8.8.8"})
    result = NetworkVerifier({"fallback_enabled": True}).verify(FIRST)
    assert result["consistent"] is False
    assert result["status"] == "Unverified"
