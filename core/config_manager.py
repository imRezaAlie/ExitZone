import os
import json
from pathlib import Path
from zoneinfo import available_timezones

DEFAULTS = {
    "polling_interval": 60, "request_timeout": 8,
    "primary_provider": "ipwhois", "fallback_enabled": True,
    "default_timezone": "Asia/Tehran",
    "http_proxy": "", "https_proxy": "", "socks_proxy": "",
    "auto_timezone": False, "require_two_confirmations": True,
    "minimize_to_tray": True, "start_monitoring_on_launch": False,
    "desktop_notifications": True, "restore_previous_timezone": False
}

class ConfigManager:
    def __init__(self, path=None):
        self.path = Path(path or Path.home()/".config/exitzone/settings.json")
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.settings = dict(DEFAULTS)
        self.load()

    def load(self):
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text())
                if isinstance(data, dict):
                    self.settings.update({k:v for k,v in data.items() if k in DEFAULTS})
            except (OSError, ValueError):
                pass
        self.validate()
        return self.settings

    def validate(self):
        try:
            self.settings["polling_interval"] = max(30, min(3600, int(self.settings["polling_interval"])))
        except (TypeError, ValueError):
            self.settings["polling_interval"] = 60
        try:
            self.settings["request_timeout"] = max(3, min(30, int(self.settings["request_timeout"])))
        except (TypeError, ValueError):
            self.settings["request_timeout"] = 8
        for key in ("auto_timezone", "fallback_enabled", "require_two_confirmations",
                    "minimize_to_tray", "start_monitoring_on_launch",
                    "desktop_notifications", "restore_previous_timezone"):
            self.settings[key] = bool(self.settings[key])
        tz = self.settings.get("default_timezone")
        if not isinstance(tz, str) or tz not in available_timezones():
            self.settings["default_timezone"] = DEFAULTS["default_timezone"]

    def save(self):
        self.validate()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.settings, indent=2))
        os.chmod(tmp, 0o600)
        tmp.replace(self.path)

    def update(self, values):
        self.settings.update({k:v for k,v in values.items() if k in DEFAULTS})
        self.save()
