import subprocess
from zoneinfo import ZoneInfo, available_timezones
from .permissions import apply_timezone

class TimezoneManager:
    def current(self):
        result = subprocess.run(["/usr/bin/timedatectl", "show", "--property=Timezone", "--value"],
                                capture_output=True, text=True, timeout=5, check=True)
        return result.stdout.strip()

    @staticmethod
    def validate(timezone):
        if timezone not in available_timezones():
            raise ValueError("Timezone is not in the installed IANA database")
        ZoneInfo(timezone)
        return timezone

    def set(self, timezone):
        self.validate(timezone)
        before = self.current()
        if before == timezone:
            return False
        apply_timezone(timezone)
        after = self.current()
        if after != timezone:
            raise RuntimeError(f"Timezone verification failed; current value is {after}")
        return True
