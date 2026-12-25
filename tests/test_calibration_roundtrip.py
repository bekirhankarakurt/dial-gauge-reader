"""Round trip value -> angle -> value must return the original value."""

import pytest

from dial_gauge_reader.calibration import Calibration


@pytest.mark.parametrize("value", [0.0, 13.3, 50.0, 99.9, 100.0])
def test_roundtrip_standard_pressure_gauge(value: float) -> None:
    cal = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)
    back, in_range = cal.angle_to_value(cal.value_to_angle(value))
    assert in_range is True
    assert back == pytest.approx(value, abs=1e-9)


@pytest.mark.parametrize("value", [-20.0, -3.5, 20.0, 59.0])
def test_roundtrip_offset_scale(value: float) -> None:
    cal = Calibration(min_angle=-30, max_angle=210, min_value=-20, max_value=60)
    back, _ = cal.angle_to_value(cal.value_to_angle(value))
    assert back == pytest.approx(value, abs=1e-9)
