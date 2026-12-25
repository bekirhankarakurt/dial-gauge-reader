"""End-to-end gauge reading: detect the dial, estimate the needle, map to a value.

The confidence score is a heuristic in [0, 1]:
    confidence = detection_factor * needle_contrast * range_factor
where detection_factor is 1.0 for a detected circle and 0.5 for the fallback, and
range_factor is 1.0 for an in-range reading and 0.5 for a dead-zone reading.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .calibration import Calibration
from .detect import detect_dial, to_gray
from .needle import estimate_needle


@dataclass(frozen=True)
class GaugeReading:
    """A gauge reading with the geometry it was derived from.

    Attributes:
        value: Calibrated gauge value.
        unit: Unit label from the calibration.
        angle_deg: Needle angle, clockwise from 12 o'clock, in [0, 360).
        confidence: Heuristic confidence in [0, 1].
        in_range: False if the needle lies in the dead zone outside the scale.
        dial_center: Detected (or fallback) dial centre in pixels.
        dial_radius: Detected (or fallback) dial radius in pixels.
        dial_found: True if the dial was detected by the Hough transform.
    """

    value: float
    unit: str
    angle_deg: float
    confidence: float
    in_range: bool
    dial_center: tuple[float, float]
    dial_radius: float
    dial_found: bool

    def to_dict(self) -> dict[str, Any]:
        """Return the reading as a plain dictionary for JSON output."""
        return asdict(self)


def read_gauge(image: NDArray[np.uint8], calibration: Calibration) -> GaugeReading:
    """Read a dial gauge from an image.

    Args:
        image: BGR, BGRA or grayscale uint8 image containing one dial gauge.
        calibration: Scale calibration used to convert the needle angle to a value.

    Returns:
        The calibrated reading with its confidence.
    """
    gray = to_gray(image)
    dial = detect_dial(gray)
    needle = estimate_needle(gray, dial.cx, dial.cy, dial.radius)
    value, in_range = calibration.angle_to_value(needle.angle_deg)
    detection_factor = 1.0 if dial.found else 0.5
    range_factor = 1.0 if in_range else 0.5
    confidence = detection_factor * needle.contrast * range_factor
    return GaugeReading(
        value=float(value),
        unit=calibration.unit,
        angle_deg=needle.angle_deg,
        confidence=float(confidence),
        in_range=in_range,
        dial_center=(dial.cx, dial.cy),
        dial_radius=dial.radius,
        dial_found=dial.found,
    )
