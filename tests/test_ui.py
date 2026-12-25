import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from core.config_manager import ConfigManager
from core.monitor import Monitor
from ui.main_window import MainWindow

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
