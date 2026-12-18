"""Harbor verifier entrypoint for EBSD_shape."""

from __future__ import annotations

import json
import math
import runpy
import traceback
from pathlib import Path


VERIFIER_LOG_DIR = Path("/logs/verifier")


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def numeric_rewards(scores: dict[str, object]) -> dict[str, float]:
    result: dict[str, float] = {}
    for key, value in scores.items():
        if isinstance(value, bool):
            result[key] = float(value)
        elif isinstance(value, (int, float)) and math.isfinite(float(value)):
            result[key] = float(value)
    return result


def main() -> int:
    try:
        namespace = runpy.run_path("/tests/checks.py")
        scores = namespace["grade"]()
        write_json(VERIFIER_LOG_DIR / "matmicrobench_score.json", scores)
        write_json(VERIFIER_LOG_DIR / "reward.json", numeric_rewards(scores))
    except Exception as exc:
        traceback.print_exc()
        write_json(VERIFIER_LOG_DIR / "matmicrobench_score.json", {"overall_score": 0.0, "grading_error": str(exc)})
        write_json(VERIFIER_LOG_DIR / "reward.json", {"overall_score": 0.0})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
