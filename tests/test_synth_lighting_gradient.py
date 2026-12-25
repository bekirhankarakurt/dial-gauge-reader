"""Uneven lighting darkens the left side of the image and leaves a uniform image without it."""

import numpy as np

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_lighting_makes_left_edge_darker_than_right_edge() -> None:
    image, _ = render_gauge(50.0, CAL, size=400, lighting=0.4)
    gray = image[..., 0].astype(float)
    # columns 0-19 and 380-399 lie outside the dial face, so only the background is measured
    left = gray[:, :20].mean()
    right = gray[:, 380:].mean()
    assert left < right - 30.0


def test_no_lighting_keeps_left_and_right_edges_equal() -> None:
    image, _ = render_gauge(50.0, CAL, size=400, lighting=0.0)
    gray = image[..., 0].astype(float)
    assert abs(gray[:, :20].mean() - gray[:, 380:].mean()) < 1.0
    assert np.all(gray >= 0) and np.all(gray <= 255)
