"""Output image format of the renderer: shape, dtype and channel layout."""

import numpy as np
import pytest

from dial_gauge_reader.calibration import Calibration
from dial_gauge_reader.synth import render_gauge

CAL = Calibration(min_angle=-135, max_angle=135, min_value=0, max_value=100)


def test_shape_and_dtype() -> None:
    image, _ = render_gauge(10.0, CAL, size=320)
    assert image.shape == (320, 320, 3)
    assert image.dtype == np.uint8


def test_rendering_is_grayscale_replicated_to_three_channels() -> None:
    image, _ = render_gauge(60.0, CAL, size=256, noise_std=0.0)
    assert np.array_equal(image[..., 0], image[..., 1])
    assert np.array_equal(image[..., 1], image[..., 2])


def test_same_seed_gives_identical_noisy_image() -> None:
    a, _ = render_gauge(60.0, CAL, size=256, seed=7, noise_std=4.0)
    b, _ = render_gauge(60.0, CAL, size=256, seed=7, noise_std=4.0)
    assert np.array_equal(a, b)


def test_size_below_minimum_is_rejected() -> None:
    with pytest.raises(ValueError):
        render_gauge(10.0, CAL, size=32)
