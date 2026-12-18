# EBSD_shape output schema

## Directory

```text
/tmp_workspace/results/
├── coarse_grain_mask.png
├── elongated_grain_mask.png
├── metrics.json
├── calculate_metrics.py
└── scientific_description.json
```

## `metrics.json`

The JSON root is an object. It must contain the following fields:

```json
{
  "grain_count": 0,
  "equivalent_diameter_mean_um": 0.0,
  "equivalent_diameter_median_um": 0.0,
  "equivalent_diameter_p95_um": 0.0,
  "coarse_grain_count_ratio": 0.0,
  "coarse_grain_count": 0,
  "grain_area_mean_um2": 0.0,
  "grain_area_median_um2": 0.0,
  "grain_area_p95_um2": 0.0,
  "coarse_grain_area_ratio": 0.0,
  "mean_aspect_ratio": 0.0,
  "elongated_grain_count_ratio": 0.0,
  "elongated_grain_area_ratio": 0.0,
  "dominant_axis_interval_deg": [0, 30],
  "dominant_axis_count_ratio": 0.0,
  "dominant_axis_area_ratio": 0.0
}
```

Additional finite metadata fields are allowed. Ratios are in `[0,1]`; the
interval must be one of the six half-open intervals defined in the skill.

## `scientific_description.json`

```json
{
  "sample_id": "...",
  "grain_size_level": "细/中等/粗/混合",
  "grain_size_distribution": "较均匀/存在少量粗晶尾部/粗细晶混合明显",
  "grain_shape": "等轴/拉长/混合",
  "equivalent_diameter_mean_um": 0.0,
  "equivalent_diameter_median_um": 0.0,
  "equivalent_diameter_p95_um": 0.0,
  "coarse_grain_count": 0,
  "coarse_grain_count_ratio": 0.0,
  "coarse_grain_area_ratio": 0.0,
  "mean_aspect_ratio": 0.0,
  "elongated_grain_count_ratio": 0.0,
  "elongated_grain_area_ratio": 0.0,
  "dominant_axis_direction": [120, 150],
  "dominant_axis_count_ratio": 0.0,
  "dominant_axis_area_ratio": 0.0,
  "directionality_strength": "...",
  "coarse_grain_regions": ["..."],
  "elongated_grain_regions": ["..."],
  "coarse_elongated_relation": "相互独立/局部重叠/共同聚集",
  "heterogeneity_level": "无明显/较弱/中等/显著",
  "heterogeneity_evidence": ["..."],
  "description_text": "..."
}
```

The structured fields and prose must be consistent with the submitted masks
and reported metrics. Do not include few-shot examples in the submission.

科学描述中的数值字段（直径统计、粗晶比例、平均 Aspect Ratio、AR>3.0 比例、
主轴方向比例）在 D 类科学描述评分中只检查是否提到以及是否支持自身定性结论；
数值与真值的准确性只在 B 类数值指标中评分，D 类不得重复使用 `tau` 扣分。
