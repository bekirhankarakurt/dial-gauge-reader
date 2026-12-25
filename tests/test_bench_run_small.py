"""Small benchmark run: result shape, determinism and invalid input handling."""

import pytest

from dial_gauge_reader.bench import run_benchmark
from dial_gauge_reader.calibration import Calibration

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100, unit="bar")


def test_run_reports_requested_trial_count_and_span() -> None:
    result = run_benchmark(n=2, seed=0, calibration=CAL, size=300)
    assert result.n == 2
    assert result.span == pytest.approx(100.0)
    assert result.unit == "bar"
    assert 0.0 <= result.within_1pct <= 1.0
    assert result.mean_ms_per_image > 0.0


def test_same_seed_gives_same_error_statistics() -> None:
    a = run_benchmark(n=2, seed=4, calibration=CAL, size=300)
    b = run_benchmark(n=2, seed=4, calibration=CAL, size=300)
    assert a.mean_abs_error == pytest.approx(b.mean_abs_error)
    assert a.max_abs_error == pytest.approx(b.max_abs_error)


def test_zero_trials_is_rejected() -> None:
    with pytest.raises(ValueError):
        run_benchmark(n=0, seed=0, calibration=CAL)
