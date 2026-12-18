#!/usr/bin/env python3
"""Oracle calculate_metrics.py for SEM-static tasks."""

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
    parser.add_argument("--pore", type=Path, required=True)
    parser.add_argument("--crack", type=Path, required=True)
    parser.add_argument("--particle", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    masks = {
        "pore_area_ratio": read_binary_mask(args.pore),
        "crack_area_ratio": read_binary_mask(args.crack),
        "particle_area_ratio": read_binary_mask(args.particle),
    }
    if len({array.shape for array in masks.values()}) != 1:
        raise SystemExit("all masks must share the same canvas size")
    result = {key: float(np.count_nonzero(array) / array.size) for key, array in masks.items()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
