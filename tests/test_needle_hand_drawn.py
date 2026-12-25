"""Needle estimation on a hand-drawn line whose angle is known by construction."""

import cv2
import numpy as np

from dial_gauge_reader.needle import estimate_needle


def _draw_needle(angle_deg: float, size: int = 400, radius: float = 176.0) -> np.ndarray:
    """Draw a dark needle from the centre at a clockwise-from-top angle."""
    img = np.full((size, size), 200, dtype=np.uint8)
    c = size / 2.0
    rad = np.radians(angle_deg)
    tip = (int(round(c + 0.7 * radius * np.sin(rad))), int(round(c - 0.7 * radius * np.cos(rad))))
    cv2.line(img, (int(c), int(c)), tip, 30, 5)
    return img


def test_needle_pointing_right_is_90_degrees() -> None:
    gray = _draw_needle(90.0)
    estimate = estimate_needle(gray, 200.0, 200.0, 176.0)
    assert abs(estimate.angle_deg - 90.0) < 1.0
    assert estimate.contrast > 0.5


def test_needle_pointing_down_is_180_degrees() -> None:
    gray = _draw_needle(180.0)
    estimate = estimate_needle(gray, 200.0, 200.0, 176.0)
    assert abs(estimate.angle_deg - 180.0) < 1.0
