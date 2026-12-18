#!/usr/bin/env python3
"""Reference implementation of the required SEMSTA calculate_metrics.py CLI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def read_binary_mask(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.mode != "L":
            raise ValueError(f"Mask must be single-channel mode L: {path} (mode={image.mode})")
        array = np.asarray(image)
    values = set(np.unique(array).tolist())
    if not values.issubset({0, 255}):
        raise ValueError(f"Mask must contain only 0 and 255: {path} (values={sorted(values)[:20]})")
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
    shapes = {array.shape for array in masks.values()}
    if len(shapes) != 1:
        raise ValueError(f"All three masks must have the same canvas size: {sorted(shapes)}")
    result = {
        key: float(np.count_nonzero(array) / array.size)
        for key, array in masks.items()
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
