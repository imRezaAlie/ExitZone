from core.permissions import apply_timezone, PermissionError
import pytest

def test_reject_bad_timezone_before_pkexec():
    with pytest.raises(PermissionError):
        apply_timezone("Europe/Berlin; touch /tmp/pwned")
