"""Needle angle estimation along rays cast from the dial centre.

For each angle, the mean grey level along a ray is sampled over a band of radii that
covers the needle but excludes the hub (inner) and the scale ticks (outer). The
deviation from the median level is smoothed circularly and its peak is refined with a
weighted circular mean. The contrast of the peak is returned as a confidence proxy.

Angle convention: degrees clockwise from 12 o'clock, so a point at angle ``a`` and
radius ``r`` lies at ``(cx + r sin a, cy - r cos a)`` in image coordinates.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

from .detect import GrayImage

N_ANGLES = 720
STEP_DEG = 360.0 / N_ANGLES
SMOOTH_HALF = 3
REFINE_HALF = 6
R_MIN_FRAC = 0.25
R_MAX_FRAC = 0.65
N_RADII = 24


@dataclass(frozen=True)
class NeedleEstimate:
    """Result of needle estimation.

    Attributes:
        angle_deg: Needle angle in degrees, clockwise from 12 o'clock, in [0, 360).
        contrast: Peak prominence in [0, 1]. Zero means no structure was found.
    """

    angle_deg: float
    contrast: float


def ray_profile(gray: GrayImage, cx: float, cy: float, radius: float) -> NDArray[np.float64]:
    """Mean grey level along rays at every angle, averaged over a band of radii.

    Args:
        gray: Grayscale uint8 image.
        cx: Dial centre x in pixels.
        cy: Dial centre y in pixels.
        radius: Dial radius in pixels. The sampling band is a fraction of it.

    Returns:
        Array of shape (N_ANGLES,) with the mean grey level for each angle step.
    """
    angles = np.arange(N_ANGLES) * STEP_DEG
    rad = np.radians(angles)[np.newaxis, :]
    radii = np.linspace(R_MIN_FRAC * radius, R_MAX_FRAC * radius, N_RADII)[:, np.newaxis]
    map_x = (cx + radii * np.sin(rad)).astype(np.float32)
    map_y = (cy - radii * np.cos(rad)).astype(np.float32)
    samples = cv2.remap(gray, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    profile = np.asarray(samples, dtype=np.float64).mean(axis=0)
    return np.asarray(profile, dtype=np.float64)


def estimate_needle(gray: GrayImage, cx: float, cy: float, radius: float) -> NeedleEstimate:
    """Estimate the needle angle of a dial.

    Args:
        gray: Grayscale uint8 image containing the dial.
        cx: Dial centre x in pixels.
        cy: Dial centre y in pixels.
        radius: Dial radius in pixels.

    Returns:
        The needle angle and its contrast. For a blank image the contrast is 0.
    """
    profile = ray_profile(gray, cx, cy, radius)
    deviation = np.abs(profile - float(np.median(profile)))
    kernel = np.ones(2 * SMOOTH_HALF + 1) / (2 * SMOOTH_HALF + 1)
    padded = np.concatenate([deviation[-SMOOTH_HALF:], deviation, deviation[:SMOOTH_HALF]])
    smooth = np.convolve(padded, kernel, mode="valid")

    peak = int(np.argmax(smooth))
    peak_value = float(smooth[peak])
    floor = float(np.median(smooth))
    if peak_value <= 1e-9:
        return NeedleEstimate(angle_deg=0.0, contrast=0.0)
    contrast = float(np.clip((peak_value - floor) / peak_value, 0.0, 1.0))

    offsets = np.arange(-REFINE_HALF, REFINE_HALF + 1)
    indices = (peak + offsets) % N_ANGLES
    weights = np.clip(smooth[indices] - floor, 0.0, None)
    if float(weights.sum()) > 0.0:
        ang = np.radians(indices * STEP_DEG)
        mean = np.arctan2(
            float(np.sum(weights * np.sin(ang))), float(np.sum(weights * np.cos(ang)))
        )
        angle = float(np.degrees(mean) % 360.0)
    else:
        angle = peak * STEP_DEG
    return NeedleEstimate(angle_deg=angle, contrast=contrast)
