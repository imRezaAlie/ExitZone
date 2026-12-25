from .ip_detector import IPDetector
from .api_providers import alternate_provider

class NetworkVerifier:
    """Checks agreement between independent geolocation providers.
    Agreement is not proof that traffic used any intended network route."""
    def __init__(self, settings):
        self.settings = settings

    def verify(self, first_result):
        if not self.settings.get("fallback_enabled", True):
            return {"consistent": False, "status": "Unverified",
                    "reason": "Independent provider verification is disabled"}
        # The primary detector is intentionally not treated as route proof.
        # Query the *other* provider so fallback results are never compared
        # against themselves.
        try:
            detector = IPDetector(self.settings)
            with detector._client() as client:
                second = alternate_provider(first_result.get("provider", "")).fetch(client)
            same_ip = first_result["ip"] == second["ip"]
            same_tz = first_result["timezone"] == second["timezone"]
            return {"consistent": same_ip and same_tz,
                    "status": "Consistent – Not Independently Verified" if same_ip and same_tz else "Unverified",
                    "reason": "" if same_ip and same_tz else "Providers returned different IP or timezone",
                    "second": second}
        except Exception as exc:
            return {"consistent": False, "status": "Unverified", "reason": str(exc)}
