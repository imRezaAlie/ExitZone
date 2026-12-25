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

def test_apply_default_timezone_launches_manual_set(tmp_path, monkeypatch):
    config = ConfigManager(tmp_path/"settings.json")
    config.update({"default_timezone": "Europe/London"})
    monitor = Monitor(config)
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    statuses = []
    monitor.status.connect(statuses.append)
    monitor.apply_default_timezone()
    assert launched == [("set_default", "Europe/London")]
    assert statuses == ["Applying Europe/London"]

def test_apply_default_timezone_blocked_while_busy(tmp_path, monkeypatch):
    config = ConfigManager(tmp_path/"settings.json")
    monitor = Monitor(config)
    monitor.busy = True
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    monitor.apply_default_timezone()
    assert launched == []

def test_manual_set_finished_records_previous_timezone(tmp_path):
    config = ConfigManager(tmp_path/"settings.json")
    monitor = Monitor(config)
    monitor.busy = True
    monitor.pending_action = "set_default"
    events = []
    monitor.event.connect(events.append)
    monitor._finished({"action": "set_default", "timezone": "Asia/Tehran",
                       "changed": True, "previous": "UTC"})
    assert monitor.busy is False
    assert monitor.last_applied == "Asia/Tehran"
    assert monitor.previous_timezone == "UTC"
    assert "System timezone updated to Asia/Tehran" in events

def test_manual_set_finished_when_already_active(tmp_path):
    config = ConfigManager(tmp_path/"settings.json")
    monitor = Monitor(config)
    monitor.busy = True
    monitor.pending_action = "set_default"
    statuses = []
    monitor.status.connect(statuses.append)
    monitor._finished({"action": "set_default", "timezone": "Asia/Tehran",
                       "changed": False, "previous": "Asia/Tehran"})
    assert statuses == ["Default time zone already active"]

def test_manual_set_failure_emits_timezone_error(tmp_path):
    config = ConfigManager(tmp_path/"settings.json")
    monitor = Monitor(config)
    monitor.busy = True
    monitor.pending_action = "set_default"
    events = []
    monitor.event.connect(events.append)
    monitor._failed("Authorization cancelled")
    assert monitor.busy is False
    assert "Timezone change failed: Authorization cancelled" in events

def test_worker_set_default_reports_previous_timezone(monkeypatch):
    from core import worker as worker_module
    seen = []
    class FakeManager:
        def current(self):
            return "UTC" if not seen else "Asia/Tehran"
        def set(self, timezone):
            seen.append(timezone)
            return True
    monkeypatch.setattr(worker_module, "TimezoneManager", FakeManager)
    worker = worker_module.MonitorWorker({}, "set_default", "Asia/Tehran")
    payloads = []
    worker.signals.finished.connect(payloads.append)
    worker.run()
    assert seen == ["Asia/Tehran"]
    assert payloads == [{"action": "set_default", "timezone": "Asia/Tehran",
                         "changed": True, "previous": "UTC"}]
