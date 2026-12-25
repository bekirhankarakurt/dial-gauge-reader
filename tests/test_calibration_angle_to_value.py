"""Angle-to-value mapping checked against hand-computed values for a 270 degree scale."""

import pytest

from dial_gauge_reader.calibration import Calibration


def test_scale_ends_map_to_min_and_max_values() -> None:
    cal = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)
    assert cal.angle_to_value(-135) == (0.0, True)
    value, in_range = cal.angle_to_value(135)
    assert in_range is True
    assert value == pytest.approx(100.0)


def test_midpoint_at_twelve_oclock_is_half_scale() -> None:
    # sweep 270 deg, angle 0 is 135 deg from the start: 135 / 270 = 0.5
    cal = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)
    assert cal.angle_to_value(0.0)[0] == pytest.approx(50.0)


def test_three_quarter_point_is_75() -> None:
    # angle 67.5 is 202.5 deg from the start: 202.5 / 270 = 0.75
    cal = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)
    assert cal.angle_to_value(67.5)[0] == pytest.approx(75.0)


def test_offset_scale_with_negative_minimum() -> None:
    # sweep 240 deg from -30 to 210; angle 0 is 30 deg in: 30/240 = 0.125
    # value = -20 + 0.125 * 80 = -10
    cal = Calibration(min_angle=-30, max_angle=210, min_value=-20, max_value=60)
    assert cal.angle_to_value(0.0)[0] == pytest.approx(-10.0)
