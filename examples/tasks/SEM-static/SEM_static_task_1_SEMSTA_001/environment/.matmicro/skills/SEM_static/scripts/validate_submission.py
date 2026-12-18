#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


root = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp_workspace/results")
errors = []
names = ["pore_mask.png", "crack_mask.png", "semi_molten_particle_mask.png"]
sizes = []
for name in names:
    path = root / name
    if not path.is_file():
        errors.append(f"missing:{name}")
        continue
    try:
        with Image.open(path) as image:
            array = np.asarray(image)
            sizes.append(image.size)
            if image.mode != "L" or array.ndim != 2:
                errors.append(f"not_single_channel_L:{name}")
            elif not set(np.unique(array).tolist()).issubset({0, 255}):
                errors.append(f"not_binary_0_255:{name}")
    except Exception as exc:
        errors.append(f"unreadable:{name}:{type(exc).__name__}")
if sizes and len(set(sizes)) != 1:
    errors.append(f"mask_size_mismatch:{sizes}")
for name in ("metrics.json", "calculate_metrics.py", "scientific_analysis.json"):
    if not (root / name).is_file():
        errors.append(f"missing:{name}")
for name in ("metrics.json", "scientific_analysis.json"):
    path = root / name
    if path.is_file():
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(value, dict):
                errors.append(f"not_json_object:{name}")
        except Exception as exc:
            errors.append(f"invalid_json:{name}:{type(exc).__name__}")
print(json.dumps({"valid": not errors, "errors": errors}, ensure_ascii=False, indent=2))
raise SystemExit(1 if errors else 0)
