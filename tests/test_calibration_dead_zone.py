"""Angles outside the sweep are clamped to the nearer scale end and flagged out of range."""

import pytest

from dial_gauge_reader.calibration import Calibration

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_angle_near_maximum_side_clamps_to_max() -> None:
    # 150 deg is 15 deg past the maximum at 135 and 75 deg from the minimum
    value, in_range = CAL.angle_to_value(150)
    assert in_range is False
    assert value == pytest.approx(100.0)


def test_angle_near_minimum_side_clamps_to_min() -> None:
    # -150 deg is 15 deg before the minimum at -135
    value, in_range = CAL.angle_to_value(-150)
    assert in_range is False
    assert value == pytest.approx(0.0)


def test_inside_sweep_is_in_range() -> None:
    assert CAL.angle_to_value(-100)[1] is True
