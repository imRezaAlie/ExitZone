import httpx
from zoneinfo import ZoneInfo
from .api_providers import ProviderError, provider_for, alternate_provider

class IPDetector:
    def __init__(self, settings):
        self.settings = settings

    def _client(self):
        explicit_http = self.settings.get("http_proxy", "").strip()
        explicit_https = self.settings.get("https_proxy", "").strip()
        socks = self.settings.get("socks_proxy", "").strip()
        if socks or explicit_http or explicit_https:
            # Geolocation endpoints are HTTPS. Never let an explicitly configured
            # proxy silently degrade to a direct HTTPS connection.
            selected = socks or explicit_https or explicit_http
            return httpx.Client(timeout=self.settings.get("request_timeout", 8),
                                proxy=selected, trust_env=False)
        return httpx.Client(timeout=self.settings.get("request_timeout", 8),
                            trust_env=True)

    def _providers(self):
        primary = provider_for(self.settings.get("primary_provider"))
        providers = [primary]
        if self.settings.get("fallback_enabled", True):
            providers.append(alternate_provider(primary.name))
        return providers

    def detect(self):
        errors = []
        for provider in self._providers():
            try:
                with self._client() as client:
                    result = provider.fetch(client)
                ZoneInfo(result["timezone"])
                return result
            except Exception as exc:
                errors.append(str(exc))
        raise ProviderError("; ".join(errors) or "No provider available")

    def fetch_provider(self, name):
        """Fetch from a specific provider (used for independent verification)."""
        provider = provider_for(name)
        with self._client() as client:
            result = provider.fetch(client)
        ZoneInfo(result["timezone"])
        return result
