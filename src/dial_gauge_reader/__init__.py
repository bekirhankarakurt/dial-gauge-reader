"""Read analog dial gauges (pressure gauges, thermometers) from photos.

Pipeline: Hough dial detection, ray-sampled needle angle, linear calibration to a value,
and a heuristic confidence score. Includes a seeded synthetic renderer with exact ground
truth and a benchmark of reading error.
"""

from .bench import BenchResult, run_benchmark
from .calibration import Calibration
from .reader import GaugeReading, read_gauge
from .synth import GaugeTruth, render_gauge

__version__ = "0.1.0"

__all__ = [
    "BenchResult",
    "Calibration",
    "GaugeReading",
    "GaugeTruth",
    "__version__",
    "read_gauge",
    "render_gauge",
    "run_benchmark",
]
