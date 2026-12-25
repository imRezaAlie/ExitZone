import pytest
from core.timezone_manager import TimezoneManager

def test_timezone_validation():
    assert TimezoneManager.validate("Europe/Berlin") == "Europe/Berlin"

def test_invalid_timezone():
    with pytest.raises(ValueError):
        TimezoneManager.validate("Not/A_Timezone")
