"""Benchmark: reading error and speed on random synthetic gauges.

Each trial draws a uniform random value on the scale, renders it with a random amount of
noise, blur and uneven lighting (all from one seeded generator), reads it back and records
the absolute error. The report contains error statistics in scale units, the fraction of
readings within 1 percent of the span, and the mean time per image.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .calibration import Calibration
from .reader import read_gauge
from .synth import render_gauge

TOLERANCE_FRACTION = 0.01


@dataclass(frozen=True)
class BenchResult:
    """Summary statistics of a benchmark run.

    Attributes:
        n: Number of rendered gauges.
        seed: Seed of the scene generator.
        unit: Unit label of the calibration.
        span: Scale span (max minus min value).
        mean_abs_error: Mean absolute reading error in scale units.
        median_abs_error: Median absolute reading error.
        p95_abs_error: 95th percentile of the absolute error.
        max_abs_error: Worst absolute error.
        within_1pct: Fraction of readings with error at most 1 percent of the span.
        mean_ms_per_image: Mean read time per image in milliseconds (read_gauge only).
    """

    n: int
    seed: int
    unit: str
    span: float
    mean_abs_error: float
    median_abs_error: float
    p95_abs_error: float
    max_abs_error: float
    within_1pct: float
    mean_ms_per_image: float

    def to_dict(self) -> dict[str, Any]:
        """Return the summary as a plain dictionary."""
        return asdict(self)


def summarize(
    abs_errors: NDArray[np.float64],
    times_ms: NDArray[np.float64],
    *,
    span: float,
    seed: int,
    unit: str,
) -> BenchResult:
    """Compute benchmark statistics from per-trial errors and timings.

    Args:
        abs_errors: Absolute reading errors, one per trial, in scale units.
        times_ms: Read time per trial in milliseconds.
        span: Scale span used for the tolerance check.
        seed: Seed that produced the trials.
        unit: Unit label.

    Returns:
        The summary statistics.
    """
    tolerance = TOLERANCE_FRACTION * span
    return BenchResult(
        n=int(abs_errors.size),
        seed=seed,
        unit=unit,
        span=float(span),
        mean_abs_error=float(np.mean(abs_errors)),
        median_abs_error=float(np.median(abs_errors)),
        p95_abs_error=float(np.percentile(abs_errors, 95)),
        max_abs_error=float(np.max(abs_errors)),
        within_1pct=float(np.mean(abs_errors <= tolerance)),
        mean_ms_per_image=float(np.mean(times_ms)),
    )


def run_benchmark(n: int, seed: int, calibration: Calibration, size: int = 400) -> BenchResult:
    """Render ``n`` random gauges with random degradations and measure reading error.

    Args:
        n: Number of trials, at least 1.
        seed: Seed of the scene generator. Same seed gives the same scenes.
        calibration: Scale calibration used both to render and to read.
        size: Square image side in pixels.

    Returns:
        The benchmark summary.

    Raises:
        ValueError: If ``n`` is less than 1.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    rng = np.random.default_rng(seed)
    low = min(calibration.min_value, calibration.max_value)
    high = max(calibration.min_value, calibration.max_value)
    errors: list[float] = []
    times: list[float] = []
    for _ in range(n):
        value = float(rng.uniform(low, high))
        noise_std = float(rng.uniform(0.0, 6.0))
        blur_sigma = float(rng.uniform(0.0, 1.5))
        lighting = float(rng.uniform(0.0, 0.4))
        scene_seed = int(rng.integers(0, 2**31 - 1))
        image, _ = render_gauge(
            value,
            calibration,
            size=size,
            seed=scene_seed,
            noise_std=noise_std,
            blur_sigma=blur_sigma,
            lighting=lighting,
        )
        start = time.perf_counter()
        reading = read_gauge(image, calibration)
        times.append((time.perf_counter() - start) * 1000.0)
        errors.append(abs(reading.value - value))
    return summarize(
        np.asarray(errors, dtype=np.float64),
        np.asarray(times, dtype=np.float64),
        span=high - low,
        seed=seed,
        unit=calibration.unit,
    )
