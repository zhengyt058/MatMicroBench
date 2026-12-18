---
name: ebsd-orientation-difference-analysis
description: Analyze supplied IPF-X/Y/Z maps for relative intragranular orientation difference, High/Elevated GOS grain masks, quantitative ratios, and evidence-bounded scientific description. Use for EBSD_orientation tasks.
---
# EBSD grain orientation-difference analysis

Use this task-local skill for the `EBSD_orientation` task. It contains definitions, metric conventions, and output requirements only; it intentionally contains no few-shot examples.

## 1. Visible input and coordinates

Read `/tmp_workspace/task.json`, `/tmp_workspace/metadata.json`, the IPF-X/Y/Z maps and their color keys. The IPF maps are already cropped to the effective EBSD field. Preserve the top-left origin and pixel alignment. Do not add a footer, legend or caption to either output mask.

## 2. Grain validity and GOS classes

- **Valid grain**: complete, non-border, in the current dataset, Excel `Major [µm] != -1`, with valid area, center and GOS. The source Excel is not visible; this defines the frozen target.
- **Elevated orientation difference**: valid grain with `GOS >= sample P75`.
- **High orientation difference**: valid grain with `GOS >= sample P95`.

Both percentile thresholds are computed separately per sample and are inclusive. Every High grain is therefore also Elevated. GOS is a quantitative proxy for intragranular orientation spread. Within a grain, an approximately uniform IPF color suggests smaller orientation change, a continuous gradient suggests moderate change, and pronounced/multidirectional color changes may support larger change. This evidence is indirect and must not be represented as an exact visual measurement of GOS.

## 3. Metrics

- `grain_count`: valid complete grain count;
- `high_grain_count_ratio`: High valid-grain count divided by valid-grain count;
- `high_grain_area_ratio`: High-mask pixels divided by effective canvas pixels;
- `elevated_grain_count_ratio`: Elevated valid-grain count divided by valid-grain count;
- `elevated_grain_area_ratio`: Elevated-mask pixels divided by effective canvas pixels.

Use the full effective canvas as the area denominator, not a foreground union or bounding box.

## 4. Required output

Write exactly these files under `/tmp_workspace/results/`:

```text
high_grain_mask.png
elevated_grain_mask.png
metrics.json
calculate_metrics.py
scientific_description.json
```

Masks must be single-channel 8-bit PNG, contain only 0 and 255, match the effective dimensions, and remain aligned. High must be a subset of Elevated. `calculate_metrics.py` must support:

```bash
python3 -I calculate_metrics.py --high high_grain_mask.png --elevated elevated_grain_mask.png [--valid-mask valid_region_mask.png] --output OUTPUT.json
```

Follow `references/output-schema.md` for JSON fields. Do not invent phase transformations, texture strength, processing history, or mechanical performance.

## 5. Scientific description

Explicitly cover D1 overall orientation-spread level, P75/P95 count and area ratios, and GOS distribution; D2 High-GOS region and spatial pattern; D3 IPF color behavior and the inferred intragranular change, clearly labelled indirect; D4 heterogeneity level, evidence and conclusion boundary. Numeric accuracy is scored in B; the description Judge checks that required values are present and internally support the candidate's own qualitative conclusion.

## 6. Final checks

Verify mask mode, values, dimensions, High-subset relation, readable JSON, and that the submitted program reproduces both reported area ratios, including with an optional valid-region mask.
