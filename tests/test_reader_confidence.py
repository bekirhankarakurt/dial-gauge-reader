"""Confidence score: high for a clear needle, exactly zero for an image without a needle."""

import numpy as np

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.reader import read_gauge
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_clean_gauge_has_high_confidence() -> None:
    image, _ = render_gauge(40.0, CAL, size=400)
    assert read_gauge(image, CAL).confidence > 0.5


def test_flat_image_has_zero_confidence() -> None:
    flat = np.full((400, 400, 3), 128, dtype=np.uint8)
    reading = read_gauge(flat, CAL)
    assert reading.dial_found is False
    assert reading.confidence == 0.0


def test_clean_gauge_scores_higher_than_noisy_gauge() -> None:
    clean, _ = render_gauge(40.0, CAL, size=400)
    noisy, _ = render_gauge(40.0, CAL, size=400, seed=3, noise_std=40.0)
    assert read_gauge(clean, CAL).confidence > read_gauge(noisy, CAL).confidence
