"""Command line interface: ``dial-gauge synth``, ``dial-gauge read`` and ``dial-gauge bench``.

Every command prints JSON on stdout.
Exit codes: 0 success, 1 file could not be written, 2 invalid input.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from .bench import run_benchmark
from .calibration import Calibration
from .reader import read_gauge
from .synth import render_gauge


def _add_calibration_args(parser: argparse.ArgumentParser) -> None:
    """Add the scale calibration options shared by all commands."""
    parser.add_argument(
        "--min-angle",
        type=float,
        default=-135.0,
        help="needle angle at scale minimum, degrees clockwise from 12 o'clock",
    )
    parser.add_argument(
        "--max-angle", type=float, default=135.0, help="needle angle at scale maximum"
    )
    parser.add_argument("--min-value", type=float, default=0.0, help="value at scale minimum")
    parser.add_argument("--max-value", type=float, default=100.0, help="value at scale maximum")
    parser.add_argument("--unit", default="", help="unit label")


def _calibration(args: argparse.Namespace) -> Calibration:
    """Build a Calibration from parsed command line arguments."""
    return Calibration(
        min_angle=args.min_angle,
        max_angle=args.max_angle,
        min_value=args.min_value,
        max_value=args.max_value,
        unit=args.unit,
    )


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with the synth, read and bench subcommands."""
    parser = argparse.ArgumentParser(
        prog="dial-gauge",
        description="Read analog dial gauges from images, render synthetic gauges, benchmark.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_synth = sub.add_parser("synth", help="render a synthetic gauge with known ground truth")
    _add_calibration_args(p_synth)
    p_synth.add_argument("--value", type=float, required=True, help="value to draw")
    p_synth.add_argument("--out", type=Path, required=True, help="output image path (PNG)")
    p_synth.add_argument("--size", type=int, default=400, help="square image side in pixels")
    p_synth.add_argument("--seed", type=int, default=0, help="noise seed")
    p_synth.add_argument("--noise", type=float, default=0.0, help="noise std in grey levels")
    p_synth.add_argument("--blur", type=float, default=0.0, help="Gaussian blur sigma in pixels")
    p_synth.add_argument("--lighting", type=float, default=0.0, help="uneven lighting in [0, 1)")

    p_read = sub.add_parser("read", help="read the value of a gauge in an image")
    _add_calibration_args(p_read)
    p_read.add_argument("image", type=Path, help="input image path")

    p_bench = sub.add_parser("bench", help="measure reading error on random synthetic gauges")
    _add_calibration_args(p_bench)
    p_bench.add_argument("--n", type=int, default=100, help="number of trials")
    p_bench.add_argument("--seed", type=int, default=0, help="scene generator seed")
    p_bench.add_argument("--size", type=int, default=400, help="square image side in pixels")
    p_bench.add_argument("--json", type=Path, default=None, help="also write the JSON here")
    return parser


def _cmd_synth(args: argparse.Namespace) -> int:
    """Render a synthetic gauge, write it as an image and print its ground truth."""
    image, truth = render_gauge(
        args.value,
        _calibration(args),
        size=args.size,
        seed=args.seed,
        noise_std=args.noise,
        blur_sigma=args.blur,
        lighting=args.lighting,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.out), image):
        print(f"error: could not write {args.out}", file=sys.stderr)
        return 1
    print(json.dumps(truth.to_dict(), indent=2))
    return 0


def _cmd_read(args: argparse.Namespace) -> int:
    """Read a gauge from an image file and print the reading as JSON."""
    image = cv2.imread(str(args.image), cv2.IMREAD_COLOR)
    if image is None:
        print(f"error: cannot read image {args.image}", file=sys.stderr)
        return 2
    reading = read_gauge(np.asarray(image, dtype=np.uint8), _calibration(args))
    print(json.dumps(reading.to_dict(), indent=2))
    return 0


def _cmd_bench(args: argparse.Namespace) -> int:
    """Run the benchmark, print the summary and optionally write it to a file."""
    result = run_benchmark(args.n, args.seed, _calibration(args), size=args.size)
    text = json.dumps(result.to_dict(), indent=2)
    print(text)
    if args.json is not None:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text + "\n", encoding="utf-8")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the CLI.

    Args:
        argv: Argument list without the program name. Defaults to ``sys.argv[1:]``.

    Returns:
        The process exit code.
    """
    args = build_parser().parse_args(argv)
    handlers: dict[str, Callable[[argparse.Namespace], int]] = {
        "synth": _cmd_synth,
        "read": _cmd_read,
        "bench": _cmd_bench,
    }
    try:
        return handlers[args.command](args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def run() -> None:
    """Console-script entry point."""
    raise SystemExit(main())
