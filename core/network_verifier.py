from .ip_detector import IPDetector
from .api_providers import verification_providers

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
        # Try independent providers in order so a rate-limited provider does not
        # block verification when another independent provider is available.
        errors = []
        primary_name = first_result.get("provider", "")
        for provider in verification_providers(primary_name):
            try:
                detector = IPDetector(self.settings)
                second = detector.fetch_provider(provider.name)
                same_ip = first_result["ip"] == second["ip"]
                same_tz = first_result["timezone"] == second["timezone"]
                return {
                    "consistent": same_ip and same_tz,
                    "status": "Consistent – Not Independently Verified" if same_ip and same_tz else "Unverified",
                    "reason": "" if same_ip and same_tz else "Providers returned different IP or timezone",
                    "second": second,
                }
            except Exception as exc:
                errors.append(str(exc))

        return {
            "consistent": False,
            "status": "Unverified",
            "reason": "Independent verification unavailable: " + ("; ".join(errors) if errors else "no provider succeeded"),
        }
