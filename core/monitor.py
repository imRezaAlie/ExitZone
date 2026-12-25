import logging
from PySide6.QtCore import QObject, QTimer, Signal, QThreadPool
from .worker import MonitorWorker
from .timezone_manager import TimezoneManager

log = logging.getLogger("exitzone")

class Monitor(QObject):
    status = Signal(str)
    data = Signal(dict)
    event = Signal(str)
    running_changed = Signal(bool)

    def __init__(self, config):
        super().__init__()
        self.config = config
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check)
        self.pool = QThreadPool.globalInstance()
        self.running = False
        self.candidate = None
        self.previous_timezone = None
        self.last_applied = None
        self.busy = False
        self.pending_action = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.running_changed.emit(True)
        self.event.emit("Monitoring started")
        self.check()
        self.timer.start(int(self.config.settings["polling_interval"]) * 1000)

    def stop(self):
        self.timer.stop()
        self.running = False
        # A pending candidate must not carry over into a later monitoring session.
        self.candidate = None
        self.running_changed.emit(False)
        self.event.emit("Monitoring stopped")
        if (self.config.settings.get("restore_previous_timezone")
                and self.previous_timezone and self.last_applied):
            try:
                if self.busy:
                    self.event.emit("Timezone restore skipped: a check is still running")
                elif TimezoneManager().current() == self.last_applied:
                    self._launch("set", self.previous_timezone)
            except Exception as exc:
                self.event.emit("Could not restore previous timezone: " + str(exc))

    def check(self):
        if self.busy:
            return
        self.status.emit("Checking")
        self._launch("detect")

    def apply_default_timezone(self):
        """Manually apply the configured default timezone (never applied automatically)."""
        timezone = self.config.settings["default_timezone"]
        try:
            TimezoneManager.validate(timezone)
        except ValueError as exc:
            self.status.emit("Default time zone unavailable")
            self.event.emit("Default time zone not applied: " + str(exc))
            return
        if self.busy:
            self.status.emit("Busy – try again after the current check")
            self.event.emit("Default time zone not applied: another operation is running")
            return
        self.status.emit("Applying " + timezone)
        self._launch("set_default", timezone)

    def _launch(self, action, timezone=None):
        self.busy = True
        self.pending_action = action
        worker = MonitorWorker(self.config.settings, action, timezone)
        worker.signals.finished.connect(self._finished)
        worker.signals.failed.connect(self._failed)
        self.pool.start(worker)

    def _finished(self, payload):
        action = payload.get("action")
        if action in ("set", "set_default"):
            self.busy = False
            if payload.get("changed"):
                self.previous_timezone = self.previous_timezone or payload.get("previous")
                self.last_applied = payload["timezone"]
                self.event.emit("System timezone updated to " + payload["timezone"])
                self.status.emit("Time Zone Updated")
            elif action == "set_default":
                self.status.emit("Default time zone already active")
            else:
                self.status.emit("Synchronized")
            return

        result = payload["result"]
        self.data.emit({**result, "verification": payload.get("verification", {})})
        self.event.emit(f"Detected {result['timezone']} from {result['provider']}")
        current = payload["current"]
        if not self.config.settings.get("auto_timezone"):
            self.busy = False
            self.status.emit("Detection complete – Auto Timezone OFF")
            return
        if result["timezone"] == current:
            self.candidate = None
            self.busy = False
            self.status.emit("Synchronized")
            return
        verification = payload["verification"]
        if not verification.get("consistent"):
            self.candidate = None
            self.busy = False
            self.status.emit("Route Unverified")
            self.event.emit("Automatic change blocked: " + verification.get("reason", "Verification failed"))
            return
        if verification.get("warning"):
            self.event.emit("Verification warning: " + verification["warning"])
        timezone = result["timezone"]
        if (self.config.settings.get("require_two_confirmations", True)
                and self.candidate != timezone):
            self.candidate = timezone
            self.busy = False
            self.status.emit("Awaiting second confirmation")
            self.event.emit("First confirmation received for " + timezone)
            return
        self.previous_timezone = self.previous_timezone or current
        self.candidate = None
        self._launch("set", timezone)

    def _failed(self, message):
        self.busy = False
        log.error("Monitoring operation failed: %s", message)
        if self.pending_action in ("set", "set_default"):
            self.status.emit("Timezone change failed")
            self.event.emit("Timezone change failed: " + message)
        else:
            self.status.emit("API Unavailable")
            self.event.emit("Check failed: " + message)
