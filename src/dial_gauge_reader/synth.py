"""Synthetic analog dial renderer with exact ground truth.

The renderer draws a dial with a fixed (rotation-free) face, a scale with major and minor
ticks, a rim, a hub and a needle. The needle angle is computed from the requested value
with the same ``Calibration`` the reader uses, so the ground truth is exact by
construction. Optional degradations are applied after drawing: uneven lighting (a left to
right gradient plus a mild vignette), Gaussian blur, and additive Gaussian noise.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import cv2
import numpy as np
from numpy.typing import NDArray

from .calibration import Calibration

BACKGROUND_GRAY = 190
FACE_GRAY = 235
INK_GRAY = 30
RIM_GRAY = 40
DIAL_RADIUS_FRACTION = 0.44
MAJOR_TICKS = 10
MINOR_PER_MAJOR = 5
_SHIFT = 4  # OpenCV sub-pixel drawing: coordinates are given in units of 1/16 pixel
_SCALE = 1 << _SHIFT


@dataclass(frozen=True)
class GaugeTruth:
    """Exact ground truth of a rendered gauge.

    Attributes:
        value: Gauge value that was drawn.
        angle_deg: Needle angle in degrees, clockwise from 12 o'clock, in [-180, 180).
        unit: Unit label of the calibration.
        center: Dial centre in pixels.
        radius: Dial face radius in pixels.
    """

    value: float
    angle_deg: float
    unit: str
    center: tuple[float, float]
    radius: float

    def to_dict(self) -> dict[str, Any]:
        """Return the ground truth as a plain dictionary."""
        return asdict(self)


def _polar(cx: float, cy: float, angle_deg: float, radius: float) -> tuple[float, float]:
    """Return the image point at ``radius`` along a clockwise-from-top angle."""
    rad = np.radians(angle_deg)
    return cx + radius * float(np.sin(rad)), cy - radius * float(np.cos(rad))


def _fixed(point: tuple[float, float]) -> tuple[int, int]:
    """Convert a sub-pixel point to OpenCV fixed-point coordinates."""
    return int(round(point[0] * _SCALE)), int(round(point[1] * _SCALE))


def render_gauge(
    value: float,
    calibration: Calibration,
    *,
    size: int = 400,
    seed: int = 0,
    noise_std: float = 0.0,
    blur_sigma: float = 0.0,
    lighting: float = 0.0,
) -> tuple[NDArray[np.uint8], GaugeTruth]:
    """Render a synthetic dial gauge showing ``value``.

    Args:
        value: Gauge value to draw. Must lie between the calibration minimum and maximum.
        calibration: Scale calibration that defines the needle angle for ``value``.
        size: Square image side in pixels, at least 64.
        seed: Seed for the noise generator.
        noise_std: Standard deviation of additive Gaussian noise in grey levels (0-255).
        blur_sigma: Standard deviation of the Gaussian blur in pixels (0 disables it).
        lighting: Strength of the uneven lighting in [0, 1). 0 gives uniform light.

    Returns:
        A tuple ``(image, truth)``. The image is BGR uint8 with shape (size, size, 3).

    Raises:
        ValueError: If the value is outside the scale or a parameter is out of range.
    """
    low = min(calibration.min_value, calibration.max_value)
    high = max(calibration.min_value, calibration.max_value)
    if not low <= value <= high:
        raise ValueError(f"value {value} outside the scale [{low}, {high}]")
    if size < 64:
        raise ValueError("size must be at least 64 pixels")
    if not 0.0 <= lighting < 1.0:
        raise ValueError("lighting must be in [0, 1)")

    angle = calibration.value_to_angle(value)
    cx = cy = size / 2.0
    radius = DIAL_RADIUS_FRACTION * size
    center = _fixed((cx, cy))

    canvas: Any = np.full((size, size), BACKGROUND_GRAY, dtype=np.uint8)
    cv2.circle(canvas, center, int(round(radius * _SCALE)), FACE_GRAY, -1, cv2.LINE_AA, _SHIFT)
    total_ticks = MAJOR_TICKS * MINOR_PER_MAJOR
    for index in range(total_ticks + 1):
        tick_angle = calibration.min_angle + calibration.sweep * index / total_ticks
        major = index % MINOR_PER_MAJOR == 0
        inner = (0.80 if major else 0.86) * radius
        outer = 0.92 * radius
        cv2.line(
            canvas,
            _fixed(_polar(cx, cy, tick_angle, inner)),
            _fixed(_polar(cx, cy, tick_angle, outer)),
            RIM_GRAY,
            3 if major else 1,
            cv2.LINE_AA,
            _SHIFT,
        )
    cv2.circle(canvas, center, int(round(radius * _SCALE)), RIM_GRAY, 4, cv2.LINE_AA, _SHIFT)
    tip = _polar(cx, cy, angle, 0.72 * radius)
    cv2.line(canvas, center, _fixed(tip), INK_GRAY, 5, cv2.LINE_AA, _SHIFT)
    cv2.circle(
        canvas, center, int(round(0.07 * radius * _SCALE)), INK_GRAY, -1, cv2.LINE_AA, _SHIFT
    )

    img: NDArray[Any] = canvas.astype(np.float32)
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    illumination = 1.0 - lighting * (1.0 - xs / size)
    r_norm = np.hypot(xs - cx, ys - cy) / (size / 2.0)
    illumination = illumination * (1.0 - 0.3 * lighting * r_norm**2)
    img = img * illumination.astype(np.float32)
    if blur_sigma > 0.0:
        img = cv2.GaussianBlur(img, (0, 0), blur_sigma)
    if noise_std > 0.0:
        rng = np.random.default_rng(seed)
        img = img + rng.normal(0.0, noise_std, size=img.shape).astype(np.float32)
    gray_u8 = np.clip(np.rint(img), 0, 255).astype(np.uint8)
    bgr = cv2.cvtColor(gray_u8, cv2.COLOR_GRAY2BGR)

    truth = GaugeTruth(
        value=float(value),
        angle_deg=float(angle),
        unit=calibration.unit,
        center=(cx, cy),
        radius=radius,
    )
    return np.asarray(bgr, dtype=np.uint8), truth
