import shutil
import subprocess

class PermissionError(Exception):
    pass

def apply_timezone(timezone):
    if not shutil.which("pkexec"):
        raise PermissionError("pkexec is not installed")
    if not timezone or "/" not in timezone or any(c in timezone for c in " ;|&`$\\"):
        raise PermissionError("Invalid timezone identifier")
    try:
        result = subprocess.run(
            ["pkexec", "/usr/bin/timedatectl", "set-timezone", timezone],
            capture_output=True, text=True, timeout=60, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PermissionError(str(exc)) from exc
    if result.returncode != 0:
        message = result.stderr.strip() or "Authorization cancelled or operation failed"
        raise PermissionError(message)
