# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-12-10

### Added
- Linear dial calibration (`Calibration`) with angle-to-value and value-to-angle mapping,
  dead-zone clamping and wrap-around handling.
- Dial detection with Hough circles and an image-centre fallback.
- Needle angle estimation by ray sampling, with a contrast-based confidence factor.
- End-to-end `read_gauge` with confidence score.
- Synthetic gauge renderer (`render_gauge`) with exact ground truth, uneven lighting,
  blur and noise.
- Benchmark (`run_benchmark`) reporting reading error and time per image.
- Command line tool `dial-gauge` with `synth`, `read` and `bench` subcommands.
- Offline pytest suite, GitHub Actions workflow for lint, type check and tests.
