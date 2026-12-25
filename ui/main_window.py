from datetime import datetime, timezone
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QCheckBox, QListWidget, QGridLayout, QSystemTrayIcon)
from .widgets import InfoCard
from .settings_window import SettingsWindow
from .tray import Tray
from .styles import STYLE
from core.notification_manager import notify
from core.timezone_manager import TimezoneManager
from core.version import APP_VERSION

class MainWindow(QMainWindow):
    def __init__(self, config, monitor, icon_path):
        super().__init__()
        self.config, self.monitor, self.icon_path = config, monitor, icon_path
        self.setWindowTitle("ExitZone – Smart Timezone Sync")
        self.resize(960, 700)
        self.setStyleSheet(STYLE)
        central = QWidget(); self.setCentralWidget(central)
        root = QVBoxLayout(central)
        header = QHBoxLayout()
        title = QLabel("ExitZone"); title.setObjectName("title")
        subtitle = QLabel("SMART TIMEZONE SYNC"); subtitle.setObjectName("muted")
        self.version = QLabel("v" + APP_VERSION); self.version.setObjectName("version")
        header.addWidget(title); header.addWidget(subtitle); header.addWidget(self.version); header.addStretch()
        self.auto = QCheckBox("AUTO TIMEZONE")
        self.auto.setChecked(config.settings["auto_timezone"])
        self.auto.stateChanged.connect(self.toggle_auto)
        header.addWidget(self.auto); root.addLayout(header)
        self.status = QLabel("Ready – route is not independently verified")
        self.status.setObjectName("muted"); root.addWidget(self.status)
        grid = QGridLayout()
        self.ip = InfoCard("PUBLIC IP")
        self.location = InfoCard("EXIT LOCATION")
        self.detected = InfoCard("DETECTED TIME ZONE", config.settings["default_timezone"])
        self.route = InfoCard("ROUTE VERIFICATION", "Unverified")
        self.system = InfoCard("SYSTEM TIME ZONE")
        self.localtime = InfoCard("LOCAL TIME")
        for i, card in enumerate((self.ip, self.location, self.detected, self.route, self.system, self.localtime)):
            grid.addWidget(card, i//3, i%3)
        root.addLayout(grid)
        buttons = QHBoxLayout()
        self.check_btn = QPushButton("Check Now"); self.check_btn.clicked.connect(monitor.check)
        self.start_btn = QPushButton("Start Monitoring"); self.start_btn.clicked.connect(monitor.start)
        self.stop_btn = QPushButton("Stop Monitoring"); self.stop_btn.clicked.connect(monitor.stop)
        self.default_btn = QPushButton("Apply Default Time Zone")
        self.default_btn.clicked.connect(monitor.apply_default_timezone)
        self.update_default_button()
        settings_btn = QPushButton("Settings"); settings_btn.clicked.connect(self.open_settings)
        for b in (self.check_btn, self.start_btn, self.stop_btn, self.default_btn, settings_btn):
            buttons.addWidget(b)
        root.addLayout(buttons)
        root.addWidget(QLabel("ACTIVITY HISTORY"))
        self.history = QListWidget(); root.addWidget(self.history, 1)
        self.tray = Tray(icon_path, self, monitor)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()
        monitor.status.connect(self.status.setText)
        monitor.data.connect(self.update_data)
        monitor.event.connect(self.add_event)
        self.clock = QTimer(self); self.clock.timeout.connect(self.update_clock); self.clock.start(1000)
        self.update_clock()
        if config.settings["start_monitoring_on_launch"] or config.settings["auto_timezone"]:
            monitor.start()

    def update_data(self, data):
        self.ip.set_value(data["ip"])
        self.location.set_value(data["city"] + ", " + data["country"])
        self.detected.set_value(data.get("timezone") or self.config.settings["default_timezone"])
        status = data.get("verification", {}).get("status")
        self.route.set_value(
            "Consistent – Not Independently Verified"
            if status == "Consistent – Not Independently Verified" else "Unverified"
        )
    def update_clock(self):
        try: self.system.set_value(TimezoneManager().current())
        except Exception: self.system.set_value("Unavailable")
        self.localtime.set_value(datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S") +
                                  "\nUTC " + datetime.now(timezone.utc).strftime("%H:%M:%S"))
    def update_default_button(self):
        tz = self.config.settings["default_timezone"]
        self.default_btn.setToolTip(f"Apply {tz} as the system timezone (requires authorization)")

    def add_event(self, text):
        self.history.insertItem(0, datetime.now().strftime("%H:%M:%S  ") + text)
        while self.history.count() > 100: self.history.takeItem(100)
        if self.config.settings.get("desktop_notifications") and any(
            text.startswith(prefix) for prefix in (
                "System timezone updated", "Automatic change blocked", "Check failed",
                "Timezone change failed"
            )
        ):
            notify(self.tray, "ExitZone", text)
    def toggle_auto(self, state):
        self.config.update({"auto_timezone": bool(state)})
        if state: self.monitor.start()
        else: self.monitor.stop()
    def enable_auto(self):
        self.auto.setChecked(True)
    def disable_auto(self):
        self.auto.setChecked(False)
    def open_settings(self):
        if SettingsWindow(self.config, self).exec():
            self.monitor.timer.setInterval(self.config.settings["polling_interval"]*1000)
            self.update_default_button()
    def closeEvent(self, event):
        if (self.config.settings["minimize_to_tray"]
                and QSystemTrayIcon.isSystemTrayAvailable()):
            self.hide(); event.ignore()
        else:
            self.quit_app(); event.accept()
    def quit_app(self):
        self.monitor.stop()
        self.tray.hide()
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
