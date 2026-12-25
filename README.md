# dial-gauge-reader

[![CI](https://github.com/bekirhankarakurt/dial-gauge-reader/actions/workflows/ci.yml/badge.svg)](https://github.com/bekirhankarakurt/dial-gauge-reader/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Reads analog dial gauges (pressure gauges, thermometers) from a photo. Useful for
maintenance logs, remote inspection and legacy equipment that has no digital output:
the reader finds the dial, measures the needle angle, converts it to a calibrated value
and reports a confidence score.

## Results

All numbers come from `dial-gauge bench` on synthetic gauges. Real photographs are not
evaluated yet.

| Metric (synthetic benchmark)                 | Value |
|----------------------------------------------|-------|
| Trials (`--n`, seed 0)                       | to be measured |
| Mean absolute reading error (scale units)    | to be measured |
| Median absolute reading error                | to be measured |
| 95th percentile absolute error               | to be measured |
| Fraction of readings within 1 percent of span | to be measured |
| Mean time per image on CPU                   | to be measured |

Reproduce with: `dial-gauge bench --n 200 --seed 0 --min-value 0 --max-value 100 --unit bar`

Demo image: `dial-gauge synth --value 42 --out docs/demo_gauge.png` renders a gauge with
known ground truth. The generated `docs/demo_gauge.png` is to be produced and committed.

## How it works

1. **Dial detection.** A Hough circle transform (OpenCV `HoughCircles`) on a median-blurred
   grey image finds the dial face. If nothing is found, the image centre with radius
   0.44 times the shorter side is used and the detection factor of the confidence is halved.
2. **Needle angle.** Rays are cast from the dial centre at 0.5 degree steps. For each ray the
   grey level is averaged over radii from 25 to 65 percent of the dial radius (this covers the
   needle and skips the hub and the ticks). The absolute deviation from the median level is
   smoothed over a 3.5 degree window; the peak is refined by a weighted circular mean.
3. **Calibration.** Angles are measured clockwise from 12 o'clock. With the scale from
   `min_angle` to `max_angle` (sweep `S`, taken clockwise), the value is
   `v = v_min + ((a - a_min) mod 360) / S * (v_max - v_min)`. Angles in the dead zone outside
   the sweep are clamped to the nearer end and flagged `in_range: false`.
4. **Confidence.** `confidence = detection_factor * needle_contrast * range_factor`, where
   `needle_contrast = (peak - floor) / peak` in [0, 1], `detection_factor` is 1.0 or 0.5 and
   `range_factor` is 1.0 or 0.5. This is a heuristic ranking score, not a calibrated probability.

Synthetic renderer: the needle angle is computed from the value with the same calibration, so
the ground truth is exact. Degradations are uneven lighting (left-to-right gradient and
vignette), Gaussian blur and additive Gaussian noise.

## Usage

```bash
pip install -e ".[dev]"

# Render a gauge with known truth (prints JSON ground truth)
dial-gauge synth --value 42 --out docs/demo_gauge.png --unit bar \
    --min-value 0 --max-value 100 --noise 3 --blur 0.8 --lighting 0.3

# Read a gauge (prints JSON reading)
dial-gauge read docs/demo_gauge.png --min-value 0 --max-value 100 --unit bar

# Benchmark reading error on random synthetic gauges (prints JSON summary)
dial-gauge bench --n 100 --seed 0 --min-value 0 --max-value 100 --unit bar --json bench.json
```

Output format of `read` (values are placeholders, not measurements):

```json
{
  "value": 0.0,
  "unit": "bar",
  "angle_deg": 0.0,
  "confidence": 0.0,
  "in_range": true,
  "dial_center": [0.0, 0.0],
  "dial_radius": 0.0,
  "dial_found": true
}
```

Calibration options (all commands): `--min-angle` (default -135), `--max-angle` (135),
`--min-value` (0), `--max-value` (100), `--unit`.

Python API:

```python
import cv2
from dial_gauge_reader import Calibration, read_gauge

cal = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")
reading = read_gauge(cv2.imread("gauge.jpg"), cal)
print(reading.value, reading.confidence)
```

## Project tree

```
dial-gauge-reader/
  TASK.txt
  pyproject.toml
  src/dial_gauge_reader/
    __init__.py      public API
    calibration.py   angle <-> value mapping
    detect.py        dial detection (Hough circles, fallback)
    needle.py        ray-sampled needle angle and contrast
    reader.py        end-to-end reading and confidence
    synth.py         synthetic renderer with exact ground truth
    bench.py         benchmark statistics
    cli.py           dial-gauge synth | read | bench
  tests/             pytest suite (offline, deterministic)
  docs/              generated demo images
```

## Testing

```bash
pytest -q
ruff check . && ruff format --check . && mypy src
```

Test runtime and lint results: to be measured.

## Roadmap

- Evaluate on real photographs with a documented, optional public dataset.
- Perspective correction for photos taken at an angle.
- Non-linear scales (logarithmic, square-root) in the calibration.
- Support for needles with a tail and for dual-needle gauges.

## References and credits

- Hough, P. V. C. (1962). Method and means for recognizing complex patterns. US Patent 3,069,654.
- Duda, R. O., and Hart, P. E. (1972). Use of the Hough transformation to detect lines and
  curves in pictures. Communications of the ACM, 15(1).
- OpenCV: `HoughCircles`, `remap`, `GaussianBlur`.
