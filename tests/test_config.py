import json
import os
from core.config_manager import ConfigManager

def test_config_defaults_and_save(tmp_path):
    c = ConfigManager(tmp_path/"settings.json")
    assert c.settings["polling_interval"] == 60
    c.update({"polling_interval": 120})
    assert json.loads((tmp_path/"settings.json").read_text())["polling_interval"] == 120
    assert (os.stat(tmp_path/"settings.json").st_mode & 0o777) == 0o600

def test_config_clamps_interval(tmp_path):
    c = ConfigManager(tmp_path/"settings.json")
    c.update({"polling_interval": 1})
    assert c.settings["polling_interval"] == 30

def test_config_ignores_unknown_and_invalid(tmp_path):
    path = tmp_path/"settings.json"
    path.write_text("{not valid json")
    c = ConfigManager(path)
    assert c.settings["request_timeout"] == 8
    c.update({"unknown_key": "x", "request_timeout": 999})
    assert "unknown_key" not in c.settings
    assert c.settings["request_timeout"] == 30

def test_config_default_timezone_is_tehran_and_validated(tmp_path):
    path = tmp_path/"settings.json"
    c = ConfigManager(path)
    assert c.settings["default_timezone"] == "Asia/Tehran"
    c.update({"default_timezone": "Not/AZone"})
    assert c.settings["default_timezone"] == "Asia/Tehran"
    c.update({"default_timezone": "Europe/London"})
    assert ConfigManager(path).settings["default_timezone"] == "Europe/London"
