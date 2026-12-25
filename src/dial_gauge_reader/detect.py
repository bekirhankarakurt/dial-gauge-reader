"""Dial detection: locate the circular dial face with a Hough transform.

If no circle is found, the detector falls back to the image centre with a radius of
44 percent of the shorter image side, and reports ``found=False`` so that the reader can
lower its confidence.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

GrayImage = NDArray[np.uint8]
FALLBACK_RADIUS_FRACTION = 0.44


@dataclass(frozen=True)
class Dial:
    """Dial face geometry in pixels.

    Attributes:
        cx: Horizontal centre.
        cy: Vertical centre.
        radius: Radius of the dial face.
        found: True if a Hough circle was detected, False for the fallback.
    """

    cx: float
    cy: float
    radius: float
    found: bool


def to_gray(image: NDArray[np.uint8]) -> GrayImage:
    """Convert a grayscale, BGR or BGRA uint8 image to single-channel grayscale.

    Args:
        image: Image array with shape (H, W), (H, W, 3) or (H, W, 4).

    Returns:
        Grayscale uint8 array with shape (H, W).

    Raises:
        ValueError: If the shape is not one of the supported layouts.
    """
    if image.ndim == 2:
        return image.astype(np.uint8, copy=False)
    if image.ndim == 3 and image.shape[2] == 3:
        return np.asarray(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), dtype=np.uint8)
    if image.ndim == 3 and image.shape[2] == 4:
        return np.asarray(cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY), dtype=np.uint8)
    raise ValueError(f"unsupported image shape {image.shape}")


def detect_dial(gray: GrayImage) -> Dial:
    """Find the dial face as the strongest Hough circle.

    The search radius is limited to 25 to 50 percent of the shorter image side, which
    matches a gauge that fills most of a photo.

    Args:
        gray: Grayscale uint8 image.

    Returns:
        The detected dial, or the image-centre fallback with ``found=False``.
    """
    height, width = gray.shape[:2]
    min_dim = min(height, width)
    blurred = cv2.medianBlur(gray, 5)
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=min_dim / 2.0,
        param1=120.0,
        param2=40.0,
        minRadius=int(0.25 * min_dim),
        maxRadius=int(0.5 * min_dim),
    )
    if circles is not None and len(circles[0]) > 0:
        cx, cy, radius = circles[0][0]
        return Dial(float(cx), float(cy), float(radius), True)
    return Dial(width / 2.0, height / 2.0, FALLBACK_RADIUS_FRACTION * min_dim, False)
