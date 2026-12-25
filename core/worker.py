from PySide6.QtCore import QObject, Signal, QRunnable
from .ip_detector import IPDetector
from .network_verifier import NetworkVerifier
from .timezone_manager import TimezoneManager

class WorkerSignals(QObject):
    finished = Signal(dict)
    failed = Signal(str)

class MonitorWorker(QRunnable):
    def __init__(self, settings, action="detect", timezone=None):
        super().__init__()
        self.settings = dict(settings)
        self.action = action
        self.timezone = timezone
        self.signals = WorkerSignals()

    def run(self):
        try:
            if self.action in ("set", "set_default"):
                manager = TimezoneManager()
                before = manager.current()
                changed = manager.set(self.timezone)
                self.signals.finished.emit({"action":self.action, "timezone":self.timezone,
                                            "changed":changed, "previous":before})
                return
            detector = IPDetector(self.settings)
            result = detector.detect()
            current = TimezoneManager().current()
            verification = {"consistent": True, "status": "Not Required", "reason": ""}
            if self.settings.get("auto_timezone") and result["timezone"] != current:
                verification = NetworkVerifier(self.settings).verify(result)
            self.signals.finished.emit({
                "action":"detect", "result":result, "current":current,
                "verification":verification
            })
        except Exception as exc:
            self.signals.failed.emit(str(exc))
