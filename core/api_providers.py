import ipaddress
import time

import httpx

class ProviderError(Exception):
    pass

class BaseProvider:
    name = "base"
    url = ""

    def fetch(self, client):
        try:
            response = client.get(self.url)
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "")
                delay = 1
                try:
                    delay = min(5, max(1, int(retry_after)))
                except ValueError:
                    pass
                time.sleep(delay)
                response = client.get(self.url)
            response.raise_for_status()
            data = response.json()
            return self.parse(data)
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise ProviderError(f"{self.name}: {exc}") from exc

    def validate_ip(self, value):
        ipaddress.ip_address(value)
        return value

class IPWhoIsProvider(BaseProvider):
    name = "ipwho.is"
    url = "https://ipwho.is/"
    def parse(self, data):
        if data.get("success") is not True:
            raise ProviderError("ipwho.is returned success=false")
        tz = data.get("timezone") or {}
        return {
            "ip": self.validate_ip(data["ip"]),
            "country": data.get("country") or "Unknown",
            "city": data.get("city") or "Unknown",
            "timezone": tz["id"],
            "provider": self.name
        }

class IPApiProvider(BaseProvider):
    name = "ipapi.co"
    url = "https://ipapi.co/json/"
    def parse(self, data):
        if data.get("error"):
            raise ProviderError(str(data.get("reason", "API error")))
        return {
            "ip": self.validate_ip(data["ip"]),
            "country": data.get("country_name") or "Unknown",
            "city": data.get("city") or "Unknown",
            "timezone": data["timezone"],
            "provider": self.name
        }

class ReallyFreeGeoIPProvider(BaseProvider):
    name = "reallyfreegeoip.org"
    url = "https://reallyfreegeoip.org/json/"
    def parse(self, data):
        return {
            "ip": self.validate_ip(data["ip"]),
            "country": data.get("country_name") or "Unknown",
            "city": data.get("city") or "Unknown",
            "timezone": data["time_zone"],
            "provider": self.name
        }

PROVIDERS = {
    "ipwhois": IPWhoIsProvider,
    "ipwho.is": IPWhoIsProvider,
    "ipapi": IPApiProvider,
    "ipapi.co": IPApiProvider,
    "reallyfreegeoip": ReallyFreeGeoIPProvider,
    "reallyfreegeoip.org": ReallyFreeGeoIPProvider,
}

def provider_for(name):
    """Return the configured primary provider (defaults to ipwho.is)."""
    cls = PROVIDERS.get(str(name or "").strip().lower(), IPWhoIsProvider)
    return cls()

def alternate_provider(name):
    """Return the provider independent of the named one."""
    cls = PROVIDERS.get(str(name or "").strip().lower(), IPWhoIsProvider)
    return (IPApiProvider if cls is IPWhoIsProvider else IPWhoIsProvider)()

def verification_providers(primary_name):
    """Return providers to try for independent verification, in order."""
    primary_cls = PROVIDERS.get(str(primary_name or "").strip().lower(), IPWhoIsProvider)
    order = [IPApiProvider, ReallyFreeGeoIPProvider, IPWhoIsProvider]
    return [cls() for cls in order if cls is not primary_cls]
