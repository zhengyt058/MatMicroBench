"""Execute an embedded MatMicroBench grader as a Harbor verifier."""

from __future__ import annotations

import json
import math
import runpy
import traceback
from pathlib import Path
from typing import Any

from transcript_loader import load_transcript, write_openclaw_compat_transcript


WORKSPACE = "/tmp_workspace"
TESTS_DIR = Path("/tests")
VERIFIER_LOG_DIR = Path("/logs/verifier")


def _numeric_rewards(scores: dict[str, Any]) -> dict[str, float]:
    rewards: dict[str, float] = {}
    for key, value in scores.items():
        if isinstance(value, bool):
            rewards[str(key)] = float(value)
        elif isinstance(value, (int, float)) and math.isfinite(float(value)):
            rewards[str(key)] = float(value)

    if "overall_score" not in rewards:
        numeric_values = list(rewards.values())
        rewards["overall_score"] = (
            sum(numeric_values) / len(numeric_values) if numeric_values else 0.0
        )
    return rewards


def _write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    VERIFIER_LOG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        namespace = runpy.run_path(str(TESTS_DIR / "checks.py"))
        grade = namespace.get("grade")
        if not callable(grade):
            raise TypeError("/tests/checks.py must define a callable grade()")

        transcript = load_transcript()
        write_openclaw_compat_transcript(transcript)
        scores = grade(
            transcript=transcript,
            workspace_path=WORKSPACE,
        )
        if not isinstance(scores, dict):
            raise TypeError(
                f"MatMicroBench grade() returned {type(scores).__name__}, expected dict"
            )

        _write_json(VERIFIER_LOG_DIR / "matmicrobench_score.json", scores)
        _write_json(VERIFIER_LOG_DIR / "reward.json", _numeric_rewards(scores))
        return 0
    except Exception as exc:
        traceback.print_exc()
        _write_json(
            VERIFIER_LOG_DIR / "matmicrobench_score.json",
            {"overall_score": 0.0, "error": str(exc)},
        )
        _write_json(VERIFIER_LOG_DIR / "reward.json", {"overall_score": 0.0})
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
