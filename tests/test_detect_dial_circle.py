"""Hough dial detection on a clean synthetic gauge whose centre and radius are known."""

import cv2

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.detect import detect_dial
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_clean_dial_is_detected_near_true_centre_and_radius() -> None:
    image, truth = render_gauge(30.0, CAL, size=400)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    dial = detect_dial(gray)
    assert dial.found is True
    assert abs(dial.cx - 200.0) <= 3.0
    assert abs(dial.cy - 200.0) <= 3.0
    # true radius is 0.44 * 400 = 176 px
    assert abs(dial.radius - truth.radius) <= 6.0
