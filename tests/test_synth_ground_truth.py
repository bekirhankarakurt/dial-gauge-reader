"""Ground truth returned by the renderer, checked against hand-computed values."""

import pytest

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")


def test_truth_fields_for_value_30() -> None:
    _, truth = render_gauge(30.0, CAL, size=400)
    # 0.3 * 270 = 81; -135 + 81 = -54
    assert truth.value == 30.0
    assert truth.angle_deg == pytest.approx(-54.0)
    assert truth.unit == "bar"
    assert truth.center == (200.0, 200.0)
    assert truth.radius == pytest.approx(176.0)


def test_truth_angle_is_consistent_with_calibration() -> None:
    _, truth = render_gauge(88.0, CAL, size=400)
    assert CAL.angle_to_value(truth.angle_deg) == pytest.approx((88.0, True))


def test_value_outside_scale_is_rejected() -> None:
    with pytest.raises(ValueError):
        render_gauge(150.0, CAL)
