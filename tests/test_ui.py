import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from core.config_manager import ConfigManager
from core.monitor import Monitor
from ui.main_window import MainWindow
from ui.settings_window import SettingsWindow
from core.version import APP_VERSION

DATA = {"ip": "1.1.1.1", "city": "Sydney", "country": "Australia", "timezone": "Australia/Sydney"}

def test_main_window_shows_real_verification_status(tmp_path):
    QApplication.instance() or QApplication([])
    config = ConfigManager(tmp_path/"settings.json")
    window = MainWindow(config, Monitor(config), "assets/exitzone.svg")
    window.update_data({**DATA, "verification": {"status": "Unverified"}})
    assert window.route.value.text() == "Unverified"
    window.update_data({**DATA, "verification": {"status": "Consistent – Not Independently Verified"}})
    assert window.route.value.text() == "Consistent – Not Independently Verified"
    window.close()

def test_main_window_shows_version_and_default_timezone(tmp_path):
    QApplication.instance() or QApplication([])
    config = ConfigManager(tmp_path/"settings.json")
    window = MainWindow(config, Monitor(config), "assets/exitzone.svg")
    assert window.version.text() == "v" + APP_VERSION
    assert window.detected.value.text() == "Asia/Tehran"
    window.update_data({**DATA, "timezone": "", "verification": {"status": "Unverified"}})
    assert window.detected.value.text() == "Asia/Tehran"
    window.update_data({**DATA, "verification": {"status": "Unverified"}})
    assert window.detected.value.text() == "Australia/Sydney"
    window.close()

def test_settings_window_saves_default_timezone(tmp_path):
    QApplication.instance() or QApplication([])
    config = ConfigManager(tmp_path/"settings.json")
    dialog = SettingsWindow(config)
    assert dialog.default_timezone.currentText() == "Asia/Tehran"
    dialog.default_timezone.setCurrentText("Europe/London")
    dialog.save()
    assert config.settings["default_timezone"] == "Europe/London"
    dialog.close()

def test_main_window_apply_default_timezone_button(tmp_path, monkeypatch):
    QApplication.instance() or QApplication([])
    config = ConfigManager(tmp_path/"settings.json")
    monitor = Monitor(config)
    launched = []
    monkeypatch.setattr(monitor, "_launch", lambda action, tz=None: launched.append((action, tz)))
    window = MainWindow(config, monitor, "assets/exitzone.svg")
    assert "Asia/Tehran" in window.default_btn.toolTip()
    window.default_btn.click()
    assert launched == [("set_default", "Asia/Tehran")]
    window.close()
