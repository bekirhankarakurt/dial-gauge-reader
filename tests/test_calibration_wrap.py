"""Angles are wrapped modulo 360 degrees before mapping."""

import pytest

from dial_gauge_reader.calibration import Calibration

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_angle_225_is_the_same_as_minus_135() -> None:
    assert CAL.angle_to_value(225) == (0.0, True)


def test_angle_minus_495_wraps_to_minimum() -> None:
    # -495 + 360 = -135
    assert CAL.angle_to_value(-495) == (0.0, True)


def test_value_to_angle_is_normalised_to_minus_180_180() -> None:
    # value 100 gives 135 deg; a scale from 200 to 380 deg must give -170 deg for its start
    cal = Calibration(min_angle=200, max_angle=380, min_value=0, max_value=10)
    assert cal.value_to_angle(0) == pytest.approx(-160.0)
