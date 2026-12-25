"""CLI round trip: synth writes an image and read recovers the value from it."""

import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from dial_gauge_reader.cli import main


def test_synth_writes_png_and_read_recovers_value(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "gauge.png"
    assert main(["synth", "--value", "40", "--out", str(out), "--size", "400"]) == 0
    assert out.exists()
    written = cv2.imread(str(out), cv2.IMREAD_COLOR)
    assert written is not None
    assert written.shape == (400, 400, 3)

    capsys.readouterr()
    assert main(["read", str(out), "--unit", "bar"]) == 0
    reading = json.loads(capsys.readouterr().out)
    # the default scale is 0..100 over -135..135 degrees, so 40 is 0.4 of the sweep
    assert abs(reading["value"] - 40.0) < 1.5
    assert reading["unit"] == "bar"


def test_synth_truth_is_printed_as_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "truth.png"
    assert main(["synth", "--value", "40", "--out", str(out)]) == 0
    truth = json.loads(capsys.readouterr().out)
    # 0.4 * 270 = 108; -135 + 108 = -27
    assert truth["angle_deg"] == pytest.approx(-27.0)
    assert np.isfinite(truth["radius"])
