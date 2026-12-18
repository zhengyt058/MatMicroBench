# SEM_static output schema

## Directory

```text
/tmp_workspace/results/
├── pore_mask.png
├── crack_mask.png
├── semi_molten_particle_mask.png
├── metrics.json
├── calculate_metrics.py
└── scientific_analysis.json
```

## `metrics.json`

All ratios are finite numbers in `[0,1]`:

```json
{
  "raw_image_size": [1536, 1103],
  "valid_image_size": [1536, 1024],
  "pore_area_ratio": 0.032614,
  "crack_area_ratio": 0.006218,
  "particle_area_ratio": 0.041307
}
```

## `calculate_metrics.py`

Required invocation:

```bash
python3 -I calculate_metrics.py \
  --pore pore_mask.png \
  --crack crack_mask.png \
  --particle semi_molten_particle_mask.png \
  --output recomputed_metrics.json
```

The output JSON contains `pore_area_ratio`, `crack_area_ratio`, and `particle_area_ratio`.

## `scientific_analysis.json`

```json
{
  "pore_features": {
    "distribution": "...",
    "concentration_region": "...",
    "evidence": "..."
  },
  "crack_features": {
    "morphology": "...",
    "direction": "...",
    "evidence": "..."
  },
  "particle_features": {
    "distribution": "...",
    "surrounding_defect_enrichment": "存在或不存在",
    "evidence": "..."
  },
  "defect_relationship": {
    "description": "...",
    "evidence": "..."
  },
  "regional_problem": "...",
  "high_risk_region": {
    "types": ["..."],
    "reason": "..."
  },
  "potential_risk": ["..."]
}
```
