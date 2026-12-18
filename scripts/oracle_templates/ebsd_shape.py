#!/usr/bin/env python3
"""Oracle calculate_metrics.py for EBSD-shape tasks."""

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
    parser.add_argument("--coarse", type=Path, required=True)
    parser.add_argument("--elongated", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    coarse = read_binary_mask(args.coarse)
    elongated = read_binary_mask(args.elongated)
    if coarse.shape != elongated.shape:
        raise SystemExit("masks must share the same canvas size")
    result = {
        "coarse_grain_area_ratio": float(coarse.mean()),
        "elongated_grain_area_ratio": float(elongated.mean()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
