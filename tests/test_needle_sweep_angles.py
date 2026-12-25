"""Needle angle accuracy across the whole sweep, with hand-computed expected angles."""

import cv2
import pytest

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.needle import estimate_needle
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")

# value = (angle + 135) / 270 * 100 with angle in degrees, computed by hand
CASES = [
    (5.5555556, -120.0),
    (27.7777778, -60.0),
    (50.0, 0.0),
    (72.2222222, 60.0),
    (94.4444444, 120.0),
]


@pytest.mark.parametrize(("value", "expected_angle"), CASES)
def test_needle_angle_matches_hand_computed_angle(value: float, expected_angle: float) -> None:
    image, truth = render_gauge(value, CAL, size=400)
    assert truth.angle_deg == pytest.approx(expected_angle, abs=1e-4)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    estimate = estimate_needle(gray, 200.0, 200.0, 176.0)
    error = (estimate.angle_deg - expected_angle + 180.0) % 360.0 - 180.0
    assert abs(error) < 1.5
