#!/usr/bin/env python3
"""Generate Harbor oracle solutions (solution/solve.sh) from each task's tests/gt.

Usage:
    python scripts/build_oracle_solutions.py /path/to/MatMicroBench-data/tasks

The oracle submission reproduces the ground truth exactly, so every task should
score 1.0 with `harbor run -a oracle` without calling the scientific judge.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

TEMPLATES = Path(__file__).resolve().parent / "oracle_templates"

SOLVE_SH = """#!/usr/bin/env bash
set -euo pipefail
mkdir -p /tmp_workspace/results
cp -a /solution/results/. /tmp_workspace/results/
"""


def _write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _ratio(path: Path) -> float:
    with Image.open(path) as image:
        array = np.asarray(image.convert("L")) > 0
    return float(np.count_nonzero(array) / array.size)


def build_sem_static(task: Path, out: Path) -> None:
    gt = task / "tests" / "gt"
    names = {
        "pore_area_ratio": "pore_mask.png",
        "crack_area_ratio": "crack_mask.png",
        "particle_area_ratio": "semi_molten_particle_mask.png",
    }
    for filename in names.values():
        shutil.copy2(gt / filename, out / filename)
    with Image.open(task / "environment" / "sem_image.jpg") as raw:
        raw_size = list(raw.size)
    with Image.open(gt / "pore_mask.png") as mask:
        valid_size = list(mask.size)
    metrics = {"raw_image_size": raw_size, "valid_image_size": valid_size}
    metrics.update({key: _ratio(gt / filename) for key, filename in names.items()})
    _write_json(out / "metrics.json", metrics)
    shutil.copy2(gt / "scientific_label.json", out / "scientific_analysis.json")
    shutil.copy2(TEMPLATES / "sem_static.py", out / "calculate_metrics.py")


def build_sem_temporal(task: Path, out: Path) -> None:
    gt = task / "tests" / "gt"
    meta = json.loads((task / "environment" / "task.json").read_text(encoding="utf-8"))
    truth = {
        int(frame["cycle"]): frame
        for frame in json.loads((gt / "quantitative_truth.json").read_text(encoding="utf-8"))["frames"]
    }
    keys = ("defect_area_ratio", "crack_area_ratio", "pore_area_ratio", "new_defect_area_ratio")
    frames = []
    for cycle in (int(c) for c in meta["target_cycles"]):
        stem = f"C{cycle:03d}"
        shutil.copy2(gt / "sem" / f"{stem}.png", out / f"{stem}_sem.png")
        shutil.copy2(gt / "masks" / "crack" / f"{stem}.png", out / f"{stem}_crack.png")
        shutil.copy2(gt / "masks" / "pore" / f"{stem}.png", out / f"{stem}_pore.png")
        frames.append({"cycle": cycle, **{key: truth[cycle][key] for key in keys}})
    _write_json(out / "metrics.json", {"frames": frames})
    reference = json.loads((gt / "scientific_truth.json").read_text(encoding="utf-8"))
    _write_json(out / "scientific_description.json", {"description": reference["reference_description"]})
    shutil.copy2(TEMPLATES / "sem_temporal.py", out / "calculate_metrics.py")


def _build_ebsd(task: Path, out: Path, masks: tuple[str, ...], template: str) -> None:
    gt = task / "tests" / "gt"
    for name in masks:
        shutil.copy2(gt / f"{name}_grain_mask.png", out / f"{name}_grain_mask.png")
    shutil.copy2(gt / "metrics.json", out / "metrics.json")
    shutil.copy2(gt / "scientific_description.json", out / "scientific_description.json")
    shutil.copy2(TEMPLATES / template, out / "calculate_metrics.py")


def build_ebsd_shape(task: Path, out: Path) -> None:
    _build_ebsd(task, out, ("coarse", "elongated"), "ebsd_shape.py")


def build_ebsd_orientation(task: Path, out: Path) -> None:
    _build_ebsd(task, out, ("high", "elevated"), "ebsd_orientation.py")


BUILDERS = {
    "SEM-static": build_sem_static,
    "SEM-temporal": build_sem_temporal,
    "EBSD-shape": build_ebsd_shape,
    "EBSD-orientation": build_ebsd_orientation,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tasks_root", type=Path, help="directory containing the subset folders")
    args = parser.parse_args()

    count = 0
    for subset, builder in BUILDERS.items():
        for task in sorted((args.tasks_root / subset).iterdir()):
            if not (task / "task.toml").is_file():
                continue
            solution = task / "solution"
            if solution.exists():
                shutil.rmtree(solution)
            results = solution / "results"
            results.mkdir(parents=True)
            builder(task, results)
            solve = solution / "solve.sh"
            solve.write_text(SOLVE_SH, encoding="utf-8")
            solve.chmod(0o755)
            count += 1
    print(f"built oracle solutions for {count} tasks")


if __name__ == "__main__":
    main()
