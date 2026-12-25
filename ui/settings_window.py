from zoneinfo import available_timezones
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QSpinBox,
    QLineEdit, QCheckBox, QComboBox, QPushButton)

class SettingsWindow(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("ExitZone Settings")
        self.setMinimumWidth(460)
        s = config.settings
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.interval = QSpinBox(); self.interval.setRange(30, 3600); self.interval.setValue(s["polling_interval"])
        self.timeout = QSpinBox(); self.timeout.setRange(3, 30); self.timeout.setValue(s["request_timeout"])
        self.primary = QComboBox()
        self.primary.addItem("ipwho.is", "ipwho.is")
        self.primary.addItem("ipapi.co", "ipapi.co")
        idx = self.primary.findData("ipapi.co" if str(s.get("primary_provider", "")).lower() in ("ipapi", "ipapi.co") else "ipwho.is")
        self.primary.setCurrentIndex(idx)
        self.default_timezone = QComboBox()
        self.default_timezone.addItems(sorted(available_timezones()))
        self.default_timezone.setCurrentText(s["default_timezone"])
        self.http = QLineEdit(s.get("http_proxy", ""))
        self.https = QLineEdit(s.get("https_proxy", ""))
        self.socks = QLineEdit(s.get("socks_proxy", ""))
        self.fallback = QCheckBox("Enable independent fallback verification"); self.fallback.setChecked(s["fallback_enabled"])
        self.confirmations = QCheckBox("Require two consecutive confirmations"); self.confirmations.setChecked(s["require_two_confirmations"])
        self.notifications = QCheckBox("Desktop notifications"); self.notifications.setChecked(s["desktop_notifications"])
        self.restore = QCheckBox("Restore previous timezone on exit (guarded)"); self.restore.setChecked(s["restore_previous_timezone"])
        self.tray = QCheckBox("Minimize to system tray"); self.tray.setChecked(s["minimize_to_tray"])
        self.autostart = QCheckBox("Start monitoring on launch"); self.autostart.setChecked(s["start_monitoring_on_launch"])
        form.addRow("Polling interval (seconds)", self.interval)
        form.addRow("Request timeout (seconds)", self.timeout)
        form.addRow("Primary provider", self.primary)
        form.addRow("Default time zone", self.default_timezone)
        form.addRow("HTTP proxy", self.http); form.addRow("HTTPS proxy", self.https); form.addRow("SOCKS proxy", self.socks)
        for checkbox in (self.fallback, self.confirmations, self.notifications,
                         self.restore, self.tray, self.autostart):
            form.addRow(checkbox)
        layout.addLayout(form)
        save = QPushButton("Save Settings"); save.setObjectName("primary"); save.clicked.connect(self.save)
        layout.addWidget(save)
    def save(self):
        self.config.update({
            "polling_interval": self.interval.value(), "request_timeout": self.timeout.value(),
            "primary_provider": self.primary.currentData(),
            "default_timezone": self.default_timezone.currentText(),
            "http_proxy": self.http.text().strip(), "https_proxy": self.https.text().strip(),
            "socks_proxy": self.socks.text().strip(), "fallback_enabled": self.fallback.isChecked(),
            "require_two_confirmations": self.confirmations.isChecked(),
            "desktop_notifications": self.notifications.isChecked(),
            "restore_previous_timezone": self.restore.isChecked(), "minimize_to_tray": self.tray.isChecked(),
            "start_monitoring_on_launch": self.autostart.isChecked()
        })
        self.accept()
