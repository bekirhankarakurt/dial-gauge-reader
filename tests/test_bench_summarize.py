"""Benchmark statistics checked against hand-computed values for errors 0, 1, 2, 3."""

import numpy as np
import pytest

from dial_gauge_reader.bench import summarize


def test_summary_statistics_for_known_errors() -> None:
    errors = np.array([0.0, 1.0, 2.0, 3.0])
    times = np.array([1.0, 2.0, 3.0, 4.0])
    result = summarize(errors, times, span=100.0, seed=5, unit="bar")
    assert result.n == 4
    assert result.seed == 5
    assert result.mean_abs_error == pytest.approx(1.5)
    assert result.median_abs_error == pytest.approx(1.5)
    # linear interpolation: position 0.95 * 3 = 2.85 between 2 and 3
    assert result.p95_abs_error == pytest.approx(2.85)
    assert result.max_abs_error == pytest.approx(3.0)
    # tolerance is 1 percent of 100 = 1.0; errors 0 and 1 qualify
    assert result.within_1pct == pytest.approx(0.5)
    assert result.mean_ms_per_image == pytest.approx(2.5)
