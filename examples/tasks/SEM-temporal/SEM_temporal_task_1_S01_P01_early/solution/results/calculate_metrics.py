#!/usr/bin/env python3
"""Oracle calculate_metrics.py for SEM-temporal tasks."""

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
    parser.add_argument("--current-crack", type=Path, required=True)
    parser.add_argument("--current-pore", type=Path, required=True)
    parser.add_argument("--previous-crack", type=Path, required=True)
    parser.add_argument("--previous-pore", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    crack = read_binary_mask(args.current_crack)
    pore = read_binary_mask(args.current_pore)
    previous_crack = read_binary_mask(args.previous_crack)
    previous_pore = read_binary_mask(args.previous_pore)
    if len({a.shape for a in (crack, pore, previous_crack, previous_pore)}) != 1:
        raise SystemExit("all masks must share the same canvas size")
    joint = crack | pore
    previous_joint = previous_crack | previous_pore
    result = {
        "defect_area_ratio": float(joint.mean()),
        "crack_area_ratio": float(crack.mean()),
        "pore_area_ratio": float(pore.mean()),
        "new_defect_area_ratio": float((joint & ~previous_joint).mean()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
