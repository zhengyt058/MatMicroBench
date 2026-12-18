def grade(**kwargs) -> dict:
    import importlib.util
    from pathlib import Path

    names = (
        "mask_segmentation",
        "mask_size",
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
            "sem_static_hidden_grader", grader_path
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.grade()
        scores = {}
        for name in names:
            value = float(result.get(name, 0.0))
            scores[name] = max(0.0, min(1.0, value))
        for detail_name in (
            "points",
            "artifact_type_scores",
            "mask_details",
            "quantitative_details",
            "metric_errors",
            "calculation_method_details",
            "scientific_description_details",
            "mask_policy",
        ):
            if detail_name in result:
                scores[detail_name] = result[detail_name]
        return scores
    except Exception as exc:
        zero["grading_error"] = f"{type(exc).__name__}: {exc}"
        return zero
