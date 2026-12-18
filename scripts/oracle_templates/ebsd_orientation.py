#!/usr/bin/env python3
"""Oracle calculate_metrics.py for EBSD-orientation tasks."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def read_binary_mask(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        array = np.asarray(image.convert("L"))
    return array > 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--high", type=Path, required=True)
    parser.add_argument("--elevated", type=Path, required=True)
    parser.add_argument("--valid-mask", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    high = read_binary_mask(args.high)
    elevated = read_binary_mask(args.elevated)
    valid = read_binary_mask(args.valid_mask) if args.valid_mask else np.ones_like(high)
    if not high.shape == elevated.shape == valid.shape:
        raise SystemExit("masks must share the same canvas size")
    denominator = int(valid.sum())
    if denominator == 0:
        raise SystemExit("valid region is empty")
    result = {
        "high_grain_area_ratio": float(np.count_nonzero(high & valid) / denominator),
        "elevated_grain_area_ratio": float(np.count_nonzero(elevated & valid) / denominator),
        "high_is_subset_of_elevated": bool(not np.any(high & ~elevated)),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
