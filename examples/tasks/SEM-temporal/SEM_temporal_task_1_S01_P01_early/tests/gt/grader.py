"""Organizer-side grader for the S01_P01_early MatMicroBench test task."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image


ROOT = Path(os.environ.get("SEM_TEMPORAL_WORKSPACE", "/tmp_workspace"))
GT = ROOT / "gt"
RESULTS = ROOT / "results"
METRIC_KEYS = (
    "defect_area_ratio",
    "crack_area_ratio",
    "pore_area_ratio",
    "new_defect_area_ratio",
)
SCORE_NAMES = (
    "sem_fsim",
    "sem_gmsd",
    "crack_mask",
    "pore_mask",
    "quantitative",
    "calculation_consistency",
    "calculation_method",
    "scientific_description",
    "overall_score",
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_metrics_module():
    path = GT / "metrics.py"
    spec = importlib.util.spec_from_file_location("sem_temporal_metrics", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_sem(path: Path, expected_shape: tuple[int, int] | None = None) -> np.ndarray:
    raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if raw is None or raw.dtype != np.uint8:
        raise ValueError(f"unreadable or non-uint8 SEM: {path}")
    if raw.ndim != 2:
        raise ValueError(f"SEM must be single-channel: {path}")
    if expected_shape is not None and raw.shape != expected_shape:
        raise ValueError(f"SEM shape mismatch: {path}")
    return raw


def _read_mask(path: Path, expected_shape: tuple[int, int]) -> np.ndarray:
    raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if raw is None or raw.dtype != np.uint8 or raw.ndim != 2 or raw.shape != expected_shape:
        raise ValueError(f"invalid mask image: {path}")
    if not set(np.unique(raw).tolist()).issubset({0, 255}):
        raise ValueError(f"mask must contain only 0/255: {path}")
    return raw > 0


def _submitted_metrics(path: Path, metrics_module) -> dict[int, dict[str, float]]:
    payload = _load_json(path)
    frames = payload.get("frames") if isinstance(payload, dict) else None
    if not isinstance(frames, list):
        raise ValueError("metrics.json frames must be an array")
    result = {}
    for frame in frames:
        cycle = int(frame["cycle"])
        if cycle in result:
            raise ValueError(f"duplicate cycle {cycle}")
        result[cycle] = metrics_module.finite_metric_payload(frame, METRIC_KEYS)
    return result


def _save_mask(path: Path, value: np.ndarray) -> None:
    Image.fromarray(value.astype(np.uint8) * 255, mode="L").save(path)


def _method_cases() -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    shape = (8, 10)
    empty = np.zeros(shape, dtype=bool)
    cases = [(empty.copy(), empty.copy(), empty.copy(), empty.copy())]

    previous_crack = empty.copy()
    previous_pore = empty.copy()
    previous_crack[1, 1:5] = True
    previous_pore[5:7, 7:9] = True
    crack = previous_crack.copy()
    crack[2, 3:7] = True
    pore = previous_pore.copy()
    pore[3:5, 1:3] = True
    cases.append((crack, pore, previous_crack, previous_pore))

    previous_crack = np.indices(shape).sum(axis=0) % 4 == 0
    previous_pore = empty.copy()
    crack = empty.copy()
    crack[:, 4] = True
    pore = empty.copy()
    pore[::2, ::3] = True
    pore &= ~crack
    cases.append((crack, pore, previous_crack, previous_pore))
    return cases


def _score_method(program: Path, config: dict[str, Any], metrics_module) -> float:
    if not program.is_file():
        return 0.0
    passed = 0
    total = len(_method_cases()) * len(METRIC_KEYS)
    for crack, pore, previous_crack, previous_pore in _method_cases():
        with tempfile.TemporaryDirectory(prefix="sem-method-") as directory:
            work = Path(directory)
            paths = {
                "current_crack": work / "current_crack.png",
                "current_pore": work / "current_pore.png",
                "previous_crack": work / "previous_crack.png",
                "previous_pore": work / "previous_pore.png",
                "output": work / "output.json",
            }
            _save_mask(paths["current_crack"], crack)
            _save_mask(paths["current_pore"], pore)
            _save_mask(paths["previous_crack"], previous_crack)
            _save_mask(paths["previous_pore"], previous_pore)
            command = [
                sys.executable,
                "-I",
                str(program.resolve()),
                "--current-crack",
                str(paths["current_crack"]),
                "--current-pore",
                str(paths["current_pore"]),
                "--previous-crack",
                str(paths["previous_crack"]),
                "--previous-pore",
                str(paths["previous_pore"]),
                "--output",
                str(paths["output"]),
            ]
            try:
                run = subprocess.run(
                    command,
                    cwd=work,
                    capture_output=True,
                    timeout=float(config["method_timeout_seconds"]),
                    check=False,
                )
                if run.returncode != 0 or not paths["output"].is_file():
                    continue
                actual = metrics_module.finite_metric_payload(_load_json(paths["output"]), METRIC_KEYS)
                expected = metrics_module.area_metrics(crack, pore, previous_crack, previous_pore)
                for key in METRIC_KEYS:
                    if abs(actual[key] - expected[key]) <= float(config["method_tolerance"]):
                        passed += 1
            except Exception:
                continue
    return passed / total if total else 0.0


def _extract_description(path: Path) -> str:
    payload = _load_json(path)
    if isinstance(payload, str):
        description = payload
    elif isinstance(payload, dict):
        description = payload.get("description") or payload.get("scientific_description")
    else:
        description = None
    if not isinstance(description, str) or not description.strip():
        raise ValueError("scientific description is empty")
    return description.strip()


def _extract_json(text: str | None) -> dict[str, Any] | None:
    if not text:
        return None
    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    candidate = fenced.group(1) if fenced else text
    try:
        value = json.loads(candidate.strip())
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", candidate, re.DOTALL)
        if not match:
            return None
        try:
            value = json.loads(match.group(0))
            return value if isinstance(value, dict) else None
        except json.JSONDecodeError:
            return None


def _scientific_truth_by_criterion(reference: dict[str, Any]) -> dict[str, Any]:
    return {
        "joint_evolution": {
            "initial_joint_morphology": reference.get("initial_joint_morphology", []),
            "final_joint_morphology": reference.get("final_joint_morphology", []),
        },
        "pore_evolution": reference.get("pore_evolution", []),
        "crack_evolution": reference.get("crack_evolution", []),
        "dominant_mechanism": reference.get("dominant_mechanisms", []),
        "high_risk_region": reference.get("high_risk_regions", []),
        "propagation_direction": reference.get("propagation_directions", []),
    }


def _empty_scientific_details(
    reference: dict[str, Any],
    candidate: str,
    error: str,
) -> dict[str, Any]:
    maxima = {
        "joint_evolution": 6.0,
        "pore_evolution": 4.0,
        "crack_evolution": 4.0,
        "dominant_mechanism": 2.0,
        "high_risk_region": 2.0,
        "propagation_direction": 2.0,
    }
    truths = _scientific_truth_by_criterion(reference)
    return {
        "criteria": {
            name: {
                "agent_output": "",
                "ground_truth": truths[name],
                "score": 0.0,
                "max_score": maximum,
                "rationale": error,
            }
            for name, maximum in maxima.items()
        },
        "total_score": 0.0,
        "max_score": 20.0,
        "normalized_score": 0.0,
        "error": error,
    }


def _score_scientific_description(config: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    reference: dict[str, Any] = {}
    candidate = ""
    try:
        candidate = _extract_description(RESULTS / "scientific_description.json")
        reference = _load_json(GT / "scientific_truth.json")
    except Exception as exc:
        details = _empty_scientific_details(reference, candidate, f"invalid scientific description: {exc}")
        return 0.0, details
    reference_text = str(reference.get("reference_description", "")).strip()
    maxima = {
        "joint_evolution": 6.0,
        "pore_evolution": 4.0,
        "crack_evolution": 4.0,
        "dominant_mechanism": 2.0,
        "high_risk_region": 2.0,
        "propagation_direction": 2.0,
    }
    truths = _scientific_truth_by_criterion(reference)
    if candidate == reference_text and candidate:
        details = _empty_scientific_details(reference, candidate, "")
        for name, maximum in maxima.items():
            details["criteria"][name].update(
                {
                    "agent_output": truths[name],
                    "score": maximum,
                    "rationale": "候选描述与参考描述完全一致。",
                }
            )
        details.update({"total_score": 20.0, "normalized_score": 1.0})
        details.pop("error", None)
        return 1.0, details

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    base_url = os.environ.get("OPENROUTER_BASE_URL", "").strip()
    if not api_key or not base_url:
        details = _empty_scientific_details(reference, candidate, "scientific Judge API is not configured")
        return 0.0, details
    try:
        from openai import OpenAI

        judge_cfg = config["scientific_judge"]
        model = os.environ.get("JUDGE_MODEL", "").strip() or judge_cfg["default_model"]
        prompt = {
            "task": "评价热障涂层SEM时序预测的科学描述。接受语义等价表述，只根据参考标注与候选文本评分。",
            "reference_status": judge_cfg["reference_status"],
            "reference_annotation": reference,
            "candidate_description": candidate,
            "criteria": {
                "joint_evolution": 6,
                "pore_evolution": 4,
                "crack_evolution": 4,
                "dominant_mechanism": 2,
                "high_risk_region": 2,
                "propagation_direction": 2,
            },
            "comparison_requirement": (
                "六项内容统一比较C000观测初始帧与C045预测最终帧。C009/C018/C027/C036只能作为路径证据；"
                "若候选改用C027→C036或C036→C045代替端点比较，应在相应项扣分。"
            ),
            "instructions": (
                "逐项给部分分；矛盾表述扣分，缺失不得分。每项必须返回："
                "agent_output（从候选中识别出的简明结论）、score、rationale。"
                "返回JSON对象，格式为{criteria:{criterion:{agent_output,score,rationale}},total}。"
            ),
        }
        response = OpenAI(api_key=api_key, base_url=base_url).chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}],
            temperature=float(judge_cfg["temperature"]),
            max_tokens=1024,
        )
        parsed = _extract_json(response.choices[0].message.content)
        if not parsed:
            details = _empty_scientific_details(reference, candidate, "Judge returned invalid JSON")
            return 0.0, details
        source = parsed.get("criteria", parsed)
        criteria_details = {}
        scores: list[float] = []
        for name, maximum in maxima.items():
            item = source.get(name, {})
            if isinstance(item, dict):
                value = item.get("score", 0.0)
                agent_output = item.get("agent_output", "")
                rationale = item.get("rationale", "")
            else:
                value, agent_output, rationale = item, "", ""
            criterion_score = min(max(float(value), 0.0), maximum)
            scores.append(criterion_score)
            criteria_details[name] = {
                "agent_output": agent_output,
                "ground_truth": truths[name],
                "score": criterion_score,
                "max_score": maximum,
                "rationale": rationale,
            }
        total = sum(scores)
        details = {
            "criteria": criteria_details,
            "total_score": total,
            "max_score": 20.0,
            "normalized_score": total / 20.0,
        }
        return total / 20.0, details
    except Exception as exc:
        details = _empty_scientific_details(reference, candidate, f"scientific Judge failed: {exc}")
        return 0.0, details


def grade() -> dict[str, Any]:
    zero = {name: 0.0 for name in SCORE_NAMES}
    try:
        config = _load_json(GT / "scoring_config.json")
        task_meta = _load_json(ROOT / "task.json")
        metrics_module = _load_metrics_module()
        quantitative_truth = {
            int(frame["cycle"]): frame
            for frame in _load_json(GT / "quantitative_truth.json")["frames"]
        }
    except Exception as exc:
        zero["grading_error"] = f"{type(exc).__name__}: {exc}"
        return zero

    cycles = tuple(int(cycle) for cycle in task_meta["target_cycles"])
    last_input_cycle = int(task_meta["input_cycles"][-1])
    fsim_values: list[float] = []
    gmsd_quality_values: list[float] = []
    crack_values: list[float] = []
    pore_values: list[float] = []
    computed: dict[int, dict[str, float] | None] = {}

    try:
        reported = _submitted_metrics(RESULTS / "metrics.json", metrics_module)
    except Exception:
        reported = {}

    first_shape = _read_sem(GT / "sem" / f"C{cycles[0]:03d}.png").shape
    previous_crack = _read_mask(
        GT / "predecessor" / f"C{last_input_cycle:03d}_crack.png", first_shape
    )
    previous_pore = _read_mask(
        GT / "predecessor" / f"C{last_input_cycle:03d}_pore.png", first_shape
    )
    task_tolerances = metrics_module.persistence_tolerances(
        [quantitative_truth[cycle] for cycle in cycles],
        previous_crack,
        previous_pore,
    )
    previous_valid = True
    for index, cycle in enumerate(cycles):
        reference_sem = _read_sem(GT / "sem" / f"C{cycle:03d}.png")
        shape = reference_sem.shape
        reference_crack = _read_mask(GT / "masks" / "crack" / f"C{cycle:03d}.png", shape)
        reference_pore = _read_mask(GT / "masks" / "pore" / f"C{cycle:03d}.png", shape)

        try:
            prediction_sem = _read_sem(RESULTS / f"C{cycle:03d}_sem.png", shape)
            fsim_values.append(metrics_module.fsim(reference_sem, prediction_sem))
            gmsd_quality_values.append(1.0 - metrics_module.gmsd(reference_sem, prediction_sem))
        except Exception:
            fsim_values.append(0.0)
            gmsd_quality_values.append(0.0)

        try:
            prediction_crack = _read_mask(RESULTS / f"C{cycle:03d}_crack.png", shape)
            prediction_pore = _read_mask(RESULTS / f"C{cycle:03d}_pore.png", shape)
            if np.any(prediction_crack & prediction_pore):
                raise ValueError("crack and pore masks overlap")
            crack_values.append(metrics_module.binary_mask_score(reference_crack, prediction_crack)["class_score"])
            pore_values.append(metrics_module.binary_mask_score(reference_pore, prediction_pore)["class_score"])
            if previous_crack is None or previous_pore is None:
                raise ValueError("missing predecessor")
            computed[cycle] = metrics_module.area_metrics(
                prediction_crack, prediction_pore, previous_crack, previous_pore
            )
            current_valid = True
        except Exception:
            crack_values.append(0.0)
            pore_values.append(0.0)
            computed[cycle] = None
            prediction_crack = np.zeros(shape, dtype=bool)
            prediction_pore = np.zeros(shape, dtype=bool)
            current_valid = False

        if cycle in reported and computed[cycle] is not None and not previous_valid:
            computed[cycle] = dict(computed[cycle])
            computed[cycle]["new_defect_area_ratio"] = float("nan")
        previous_crack, previous_pore = prediction_crack, prediction_pore
        previous_valid = current_valid

    result = dict(zero)
    result["sem_fsim"] = float(np.mean(fsim_values))
    result["sem_gmsd"] = float(np.mean(gmsd_quality_values))
    result["crack_mask"] = float(np.mean(crack_values))
    result["pore_mask"] = float(np.mean(pore_values))

    quantitative_metric_scores = []
    quantitative_details: dict[str, Any] = {
        "metrics": {},
    }
    consistency_passes = []
    for key in METRIC_KEYS:
        if any(cycle not in reported for cycle in cycles):
            metric_score = 0.0
            mae = None
            absolute_errors = {str(cycle): None for cycle in cycles}
        else:
            absolute_errors = {
                str(cycle): abs(reported[cycle][key] - float(quantitative_truth[cycle][key]))
                for cycle in cycles
            }
            mae = float(np.mean(list(absolute_errors.values())))
            tolerance = task_tolerances[key]
            metric_score = metrics_module.quantitative_score(mae, tolerance, max_points=1.0)
        tolerance = task_tolerances[key]
        quantitative_metric_scores.append(metric_score)
        quantitative_details["metrics"][key] = {
            "mae": mae,
            "tolerance": tolerance,
            "score": 5.0 * metric_score,
        }
        for cycle in cycles:
            value = computed.get(cycle)
            passed = bool(
                cycle in reported
                and value is not None
                and np.isfinite(value[key])
                and abs(reported[cycle][key] - value[key])
                <= float(config["consistency_tolerances"][key])
            )
            consistency_passes.append(float(passed))

    result["quantitative"] = float(np.mean(quantitative_metric_scores))
    result["calculation_consistency"] = float(np.mean(consistency_passes))
    result["calculation_method"] = _score_method(RESULTS / "calculate_metrics.py", config, metrics_module)
    scientific_score, scientific_details = _score_scientific_description(config)
    result["scientific_description"] = scientific_score
    result["overall_score"] = float(sum(
        result[name] * float(weight)
        for name, weight in config["weights"].items()
    ))
    scores: dict[str, Any] = {
        name: round(float(np.clip(result[name], 0.0, 1.0)), 6)
        for name in SCORE_NAMES
    }
    artifact_groups = {
        "spatial_image": ("sem_fsim", "sem_gmsd", "crack_mask", "pore_mask"),
        "numerical": ("quantitative",),
        "executable_code": ("calculation_consistency", "calculation_method"),
        "scientific_conclusion": ("scientific_description",),
    }
    scores["artifact_type_scores"] = {}
    for artifact_type, component_names in artifact_groups.items():
        total_weight = sum(float(config["weights"][name]) for name in component_names)
        weighted_score = sum(
            float(result[name]) * float(config["weights"][name])
            for name in component_names
        )
        scores["artifact_type_scores"][artifact_type] = round(
            weighted_score / total_weight, 6
        )
    scores["quantitative_details"] = quantitative_details
    scores["scientific_description_details"] = scientific_details
    return scores


if __name__ == "__main__":
    print(json.dumps(grade(), ensure_ascii=False, indent=2))
