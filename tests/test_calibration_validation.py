"""Calibration construction rules, sweep computation and dictionary round trip."""

import pytest

from dial_gauge_reader.calibration import Calibration


def test_equal_min_and_max_values_are_rejected() -> None:
    with pytest.raises(ValueError):
        Calibration(min_value=5.0, max_value=5.0)


def test_sweep_of_standard_gauge_is_270() -> None:
    assert Calibration(min_angle=-135, max_angle=135).sweep == pytest.approx(270.0)


def test_sweep_wraps_clockwise_across_zero() -> None:
    # from 150 deg clockwise to 30 deg: 30 - 150 = -120, plus 360 = 240
    assert Calibration(min_angle=150, max_angle=30).sweep == pytest.approx(240.0)


def test_dict_roundtrip_preserves_fields() -> None:
    cal = Calibration(min_angle=-30, max_angle=210, min_value=-20, max_value=60, unit="C")
    restored = Calibration.from_dict(cal.to_dict())
    assert restored == cal
    assert restored.unit == "C"
