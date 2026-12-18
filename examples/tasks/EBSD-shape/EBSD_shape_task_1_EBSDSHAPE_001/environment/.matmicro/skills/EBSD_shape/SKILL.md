---
name: ebsd-shape-grain-analysis
description: Analyze the supplied multimodal EBSD maps for valid-grain size, shape, axis orientation, coarse-grain and elongated-grain masks, quantitative metrics, and evidence-bounded scientific description. Use for EBSD_shape tasks.
---
# EBSD grain-shape analysis

Use this task-local skill for the EBSD_shape task. It contains definitions,
metric conventions, and output requirements only; it intentionally contains no
few-shot examples.

## 1. Visible input and coordinate convention

Read `/tmp_workspace/task.json`, `/tmp_workspace/metadata.json`, and all five
visible maps: `BC_image.png`, `Euler_image.png`, `IPF-X_image.png`,
`IPF-Y_image.png`, and `IPF-Z_image.png`. The maps are already cropped to the
effective EBSD field. Preserve the top-left origin, x-right/y-down image
coordinates, and the pixel alignment across modalities. Do not add a footer,
legend, scale bar, or caption to either mask.

The principal grain axis is unoriented: fold its angle into `[0°, 180°)` and
classify it into exactly one of the half-open intervals
`[0,30)`, `[30,60)`, `[60,90)`, `[90,120)`, `[120,150)`, or `[150,180)`.

## 2. Grain validity and class definitions

- **Valid grain**: a complete, non-border grain whose Excel `Major [µm]` is
  not `-1`, with valid numeric geometry and a valid center. The source Excel
  table is not provided to the agent, but this is the frozen benchmark rule.
  A `Major [µm] == -1` morphology-invalid small grain must be excluded from
  every statistic and both masks.
- **Coarse grain**: a valid grain whose equivalent-circle diameter is strictly
  greater than the P95 of equivalent diameter over valid grains in this sample.
- **Elongated grain**: a valid grain whose Aspect Ratio is strictly greater
  than `3.0` (`AR > 3.0`, not `>= 3.0`).

Do not infer validity from apparent pixel size alone and do not reintroduce
invalid small grains into counts, size, area, Aspect Ratio, orientation, or
mask pixels.

## 3. Metric conventions

Calculate grain-level statistics over valid complete grains only:

- `grain_count`: number of valid grains;
- equivalent diameter mean, median, and P95 in µm;
- grain area mean, median, and P95 in µm²;
- `mean_aspect_ratio`: arithmetic mean Aspect Ratio;
- `coarse_grain_count_ratio`: coarse valid-grain count divided by valid-grain
  count;
- `coarse_grain_area_ratio`: coarse-mask foreground pixels divided by the
  complete effective EBSD canvas pixels;
- `elongated_grain_count_ratio`: elongated valid-grain count divided by valid
  grain count;
- `elongated_grain_area_ratio`: elongated-mask foreground pixels divided by the
  complete effective EBSD canvas pixels;
- `dominant_axis_interval_deg`: interval with the largest valid-grain count
  (use the six intervals above), plus its count and area ratios.

The P95 threshold is descriptive: the coarse class uses strict `diameter > P95`. Mask area ratios use the full effective canvas as denominator, not a
bounding box or only the union of grain pixels. The coarse and elongated masks
are independent semantic masks; overlap is allowed and must not be removed.

## 4. Required output files

Write exactly these files under `/tmp_workspace/results/`:

```text
coarse_grain_mask.png
elongated_grain_mask.png
metrics.json
calculate_metrics.py
scientific_description.json
```

Both masks must be single-channel 8-bit PNG (`L` mode), contain only `0` and
`255`, have the exact effective-field dimensions from `metadata.json`, and be
pixel aligned. `calculate_metrics.py` must support:

```bash
python3 -I calculate_metrics.py \
  --coarse coarse_grain_mask.png \
  --elongated elongated_grain_mask.png \
  [--valid-mask valid_region_mask.png] \
  --output OUTPUT.json
```

`metrics.json` must be a JSON object with the keys shown in the task
instruction. `scientific_description.json` must follow the schema in
`references/output-schema.md`; include `description_text` and cover size,
coarse-grain distribution, mean Aspect Ratio, AR>3.0 fractions, principal-axis
direction and strength, representative coarse/elongated regions, their spatial
relation, and heterogeneity. Base claims on the maps and metrics, and do not
invent phase, texture-strength, process, or mechanical-property conclusions.

## 5. Scientific-description scoring fields

The hidden scientific Judge compares the candidate description only with the
frozen GT metrics and GT labels. It scores four groups: D1 overall grain size
and morphology (14 points), D2 principal-axis direction (5 points), D3
representative morphology regions (9 points), and D4 spatial aggregation and
heterogeneity (7 points). Include the numerical values and categorical
conclusions explicitly in `scientific_description.json`, especially coarse
count/area ratios, diameter mean/median/P95, mean Aspect Ratio, AR>3.0
count/area ratios, axis interval and ratios, region labels, and heterogeneity
evidence. Use the schema in `references/output-schema.md`.

The detailed labels used by the Judge are: D1 size level (3), diameter
statistics (1), coarse count/area ratios (1), size-distribution conclusion (4),
mean Aspect Ratio (1), AR>3.0 count/area ratios (1), and overall shape (3).
D2 is dominant interval (1), interval count/area ratios (1), and directionality
strength (3). D3 is coarse regions (3), elongated regions (3), and their
relation—independent, locally overlapping, or jointly clustered (3). D4 is
heterogeneity level (3) and evidence category—local coarse enrichment,
elongated bands, mixed fine/coarse sizes, or broadly uniform distribution (4).

For the numeric-description subitems (diameter statistics, coarse ratios, mean
Aspect Ratio, AR>3.0 ratios, and dominant-axis ratios), the Judge checks only
whether the requested values are stated and whether they are internally
consistent with the Agent's own qualitative conclusion. It must not score how
close those values are to the GT or apply `tau` in D; numeric accuracy is scored
only by the B quantitative metrics. Categorical conclusions and region labels
are still compared semantically with the frozen GT description.

## 6. Final checks

Before finishing, verify mask mode, binary values, dimensions, metric JSON
readability, and that the metric program reproduces both submitted area
ratios. Keep the two masks independent, including where coarse and elongated
grains overlap.
