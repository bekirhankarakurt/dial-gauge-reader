"""CLI benchmark command writes a JSON summary with the requested trial count."""

import json
from pathlib import Path

import pytest

from dial_gauge_reader.cli import main


def test_bench_writes_json_summary(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "bench.json"
    code = main(["bench", "--n", "3", "--seed", "0", "--size", "300", "--json", str(out)])
    assert code == 0
    summary = json.loads(out.read_text(encoding="utf-8"))
    assert summary["n"] == 3
    assert summary["seed"] == 0
    assert json.loads(capsys.readouterr().out)["n"] == 3
