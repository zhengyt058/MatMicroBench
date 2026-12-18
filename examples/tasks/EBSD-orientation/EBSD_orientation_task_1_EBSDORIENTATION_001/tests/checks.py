def grade(**kwargs) -> dict:
    import importlib.util
    from pathlib import Path

    names = (
        "mask_segmentation", "mask_size", "quantitative",
        "calculation_consistency", "calculation_method",
        "scientific_description", "overall_score",
    )
    zero = {name: 0.0 for name in names}
    path = Path("/tmp_workspace/gt/grader.py")
    if not path.is_file():
        zero["grading_error"] = f"missing hidden grader: {path}"
        return zero
    try:
        spec = importlib.util.spec_from_file_location("ebsd_orientation_hidden_grader", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.grade()
        output = {}
        for name in names:
            try:
                value = float(result.get(name, 0.0))
            except (TypeError, ValueError):
                value = 0.0
            output[name] = max(0.0, min(1.0, value))
        for detail in (
            "points", "artifact_type_scores", "mask_details",
            "quantitative_details", "metric_errors",
            "calculation_method_details", "scientific_description_details",
            "mask_policy", "valid_grain_rule", "threshold_rules",
        ):
            if detail in result:
                output[detail] = result[detail]
        return output
    except Exception as exc:
        zero["grading_error"] = f"{type(exc).__name__}: {exc}"
        return zero
