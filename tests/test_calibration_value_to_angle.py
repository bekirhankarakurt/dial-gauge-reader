"""Value-to-angle mapping checked against hand-computed angles."""

import pytest

from dial_gauge_reader.calibration import Calibration

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_minimum_and_maximum_values() -> None:
    assert CAL.value_to_angle(0) == pytest.approx(-135.0)
    assert CAL.value_to_angle(100) == pytest.approx(135.0)


def test_quarter_value_is_minus_67_5_degrees() -> None:
    # -135 + 0.25 * 270 = -67.5
    assert CAL.value_to_angle(25) == pytest.approx(-67.5)


def test_three_quarter_value_is_67_5_degrees() -> None:
    # -135 + 0.75 * 270 = 67.5
    assert CAL.value_to_angle(75) == pytest.approx(67.5)


def test_offset_scale_midpoint_is_90_degrees() -> None:
    # min -30 at value -20, max 210 at value 60; value 20 is halfway: -30 + 0.5 * 240 = 90
    cal = Calibration(min_angle=-30, max_angle=210, min_value=-20, max_value=60)
    assert cal.value_to_angle(20) == pytest.approx(90.0)
