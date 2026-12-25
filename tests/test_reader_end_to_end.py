"""End-to-end reading of a clean synthetic gauge against its known value."""

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.reader import read_gauge
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")


def test_clean_gauge_value_70_is_read_within_one_unit() -> None:
    image, _ = render_gauge(70.0, CAL, size=400)
    reading = read_gauge(image, CAL)
    assert abs(reading.value - 70.0) < 1.0
    assert reading.in_range is True
    assert reading.unit == "bar"
    assert reading.dial_found is True


def test_clean_gauge_value_0_is_read_near_scale_minimum() -> None:
    image, _ = render_gauge(0.0, CAL, size=400)
    reading = read_gauge(image, CAL)
    assert abs(reading.value - 0.0) < 1.5
