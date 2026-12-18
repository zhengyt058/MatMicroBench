def grade(**kwargs) -> dict:
    import importlib.util
    from pathlib import Path

    names = (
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
    zero = {name: 0.0 for name in names}
    grader_path = Path("/tmp_workspace/gt/grader.py")
    if not grader_path.is_file():
        zero["grading_error"] = f"FileNotFoundError: {grader_path}"
        return zero
    try:
        spec = importlib.util.spec_from_file_location(
            "sem_temporal_hidden_grader", grader_path
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.grade()
        scores = {}
        for name in names:
            value = float(result.get(name, 0.0))
            scores[name] = max(0.0, min(1.0, value))
        for detail_name in (
            "artifact_type_scores",
            "quantitative_details",
            "scientific_description_details",
        ):
            if detail_name in result:
                scores[detail_name] = result[detail_name]
        if result.get("grading_error"):
            scores["grading_error"] = str(result["grading_error"])
        return scores
    except Exception as exc:
        zero["grading_error"] = f"{type(exc).__name__}: {exc}"
        return zero
