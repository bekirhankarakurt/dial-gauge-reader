"""Fallback geometry when no circle is present in a flat image."""

import numpy as np
import pytest

from dial_gauge_reader.detect import detect_dial, to_gray


def test_flat_image_uses_centre_fallback() -> None:
    gray = np.full((300, 300), 128, dtype=np.uint8)
    dial = detect_dial(gray)
    assert dial.found is False
    assert dial.cx == pytest.approx(150.0)
    assert dial.cy == pytest.approx(150.0)
    # 0.44 * 300 = 132
    assert dial.radius == pytest.approx(132.0)


def test_to_gray_rejects_unsupported_shape() -> None:
    with pytest.raises(ValueError):
        to_gray(np.zeros((10, 10, 2), dtype=np.uint8))


def test_to_gray_uses_bt601_weights_for_pure_blue() -> None:
    # OpenCV BGR2GRAY weight for blue is 0.114, so pure blue 255 gives 29.07 -> 29
    bgr = np.zeros((4, 4, 3), dtype=np.uint8)
    bgr[..., 0] = 255
    assert int(to_gray(bgr)[0, 0]) == 29
