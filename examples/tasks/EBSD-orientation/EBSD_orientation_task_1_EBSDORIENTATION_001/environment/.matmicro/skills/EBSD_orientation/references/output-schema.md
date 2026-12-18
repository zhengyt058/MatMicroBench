# EBSD_orientation output schema

## `metrics.json`

```json
{
  "grain_count": 0,
  "high_grain_count_ratio": 0.0,
  "high_grain_area_ratio": 0.0,
  "elevated_grain_count_ratio": 0.0,
  "elevated_grain_area_ratio": 0.0
}
```

All ratios must be finite and in `[0,1]`. Additional finite metadata fields are allowed.

## `scientific_description.json`

```json
{
  "sample_id": "...",
  "orientation_difference_level": "较低/中等/较高/差异明显",
  "gos_distribution": "较均匀/存在少量高取向差晶粒/高低取向差混合明显",
  "high_gos_count_ratio": 0.0,
  "high_gos_area_ratio": 0.0,
  "elevated_gos_count_ratio": 0.0,
  "elevated_gos_area_ratio": 0.0,
  "high_gos_regions": ["左上/上部/右上/左侧/中心/右侧/左下/下部/右下/多区域分散"],
  "high_gos_spatial_pattern": "均匀分散/局部聚集/带状分布/多区域聚集/无明显规律",
  "ipf_color_behavior": "颜色基本均一/缓慢连续变化/明显颜色梯度或变化",
  "intragranular_orientation_change": "较小/中等/较明显",
  "heterogeneity_level": "无明显/较弱/中等/显著",
  "heterogeneity_evidence": ["..."],
  "description_text": "..."
}
```

The prose and structured fields must agree with each other and the submitted metrics. IPF color is indirect evidence for GOS, not an exact GOS measurement.
