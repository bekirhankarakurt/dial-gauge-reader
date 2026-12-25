"""CLI error handling: unreadable image and out-of-scale value both exit with code 2."""

from pathlib import Path

import pytest

from dial_gauge_reader.cli import main


def test_missing_image_exits_with_code_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["read", str(tmp_path / "missing.png")]) == 2
    assert "cannot read image" in capsys.readouterr().err


def test_value_outside_scale_exits_with_code_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["synth", "--value", "150", "--out", str(tmp_path / "x.png")]) == 2
    assert "outside the scale" in capsys.readouterr().err
