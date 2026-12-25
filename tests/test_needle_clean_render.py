"""Needle angle recovered from a clean synthetic render, compared with the exact ground truth."""

import cv2

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.needle import estimate_needle
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")


def test_clean_render_midscale_needle_is_accurate() -> None:
    image, truth = render_gauge(50.0, CAL, size=400)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    estimate = estimate_needle(gray, truth.center[0], truth.center[1], truth.radius)
    # ground truth angle for value 50 is 0 degrees (12 o'clock)
    error = (estimate.angle_deg - truth.angle_deg + 180.0) % 360.0 - 180.0
    assert abs(error) < 1.0
    assert estimate.contrast > 0.5
