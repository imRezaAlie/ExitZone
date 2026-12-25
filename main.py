import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from PySide6.QtWidgets import QApplication
from core.config_manager import ConfigManager
from core.monitor import Monitor
from ui.main_window import MainWindow
from core.version import APP_VERSION

def main():
    config_dir = Path.home()/".config/exitzone"
    config_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    config_dir.chmod(0o700)
    handler = RotatingFileHandler(config_dir/"exitzone.log", maxBytes=1_000_000,
                                 backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    app = QApplication(sys.argv)
    app.setApplicationName("ExitZone")
    app.setApplicationVersion(APP_VERSION)
    base = Path(__file__).resolve().parent
    config = ConfigManager()
    monitor = Monitor(config)
    window = MainWindow(config, monitor, base/"assets/exitzone.svg")
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
