from core.monitor import Monitor
from core.config_manager import ConfigManager

RESULT = {"ip": "1.1.1.1", "city": "Sydney", "country": "Australia",
          "timezone": "Australia/Sydney", "provider": "ipwho.is"}

def detect_payload(consistent=True):
    return {"action": "detect", "result": RESULT, "current": "UTC",
            "verification": {"consistent": consistent, "status": "Consistent – Not Independently Verified" if consistent else "Unverified", "reason": ""}}

def test_monitor_initial_state(tmp_path):
    monitor = Monitor(ConfigManager(tmp_path/"settings.json"))
    assert monitor.running is False
    assert monitor.candidate is None

def test_monitor_stop_clears_candidate(tmp_path):
    monitor = Monitor(ConfigManager(tmp_path/"settings.json"))
    monitor.candidate = "Australia/Sydney"
    monitor.stop()
    assert monitor.candidate is None

def test_monitor_requires_two_confirmations_by_default(tmp_path, monkeypatch):
    config = ConfigManager(tmp_path/"settings.json")
    config.update({"auto_timezone": True})
    monitor = Monitor(config)
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    emitted = []
    monitor.data.connect(emitted.append)
    monitor._finished(detect_payload())
    assert monitor.candidate == "Australia/Sydney"
    assert launched == []
    assert emitted[0]["verification"]["consistent"] is True
    monitor._finished(detect_payload())
    assert launched == [("set", "Australia/Sydney")]
    assert monitor.candidate is None

def test_monitor_single_confirmation_when_disabled(tmp_path, monkeypatch):
    config = ConfigManager(tmp_path/"settings.json")
    config.update({"auto_timezone": True, "require_two_confirmations": False})
    monitor = Monitor(config)
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    monitor._finished(detect_payload())
    assert launched == [("set", "Australia/Sydney")]

def test_monitor_blocks_unverified_route(tmp_path, monkeypatch):
    config = ConfigManager(tmp_path/"settings.json")
    config.update({"auto_timezone": True})
    monitor = Monitor(config)
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    monitor._finished(detect_payload(consistent=False))
    assert launched == []
    assert monitor.candidate is None
