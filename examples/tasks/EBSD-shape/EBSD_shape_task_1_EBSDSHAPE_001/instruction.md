You are an expert in EBSD microstructure analysis, image segmentation, and quantitative materials characterization. Work in a restricted, non-interactive environment and finish within the task timeout. Before finishing, verify that every required output exists and is readable. A task-local `EBSD_shape` Skill is injected; read it before analysis. It contains definitions, metric conventions, and output schema only, with no few-shot examples.

可见输入位于 `/tmp_workspace/`：

- `BC_image.png`：Band Contrast 图像；
- `Euler_image.png`：Euler 取向着色图；
- `IPF-X_image.png`、`IPF-Y_image.png`、`IPF-Z_image.png`：三个 IPF 方向图；
- `metadata.json`：有效 EBSD 区域、采样网格、像素比例和坐标约定；
- `task.json`：任务定义和输出约定。

不得查找、猜测或访问隐藏的 `tests/gt`、评分代码、真值掩膜、真值指标或科学标签。只能将提交文件写入 `/tmp_workspace/results/`。

## 必须提交

```text
/tmp_workspace/results/
├── coarse_grain_mask.png
├── elongated_grain_mask.png
├── metrics.json
├── calculate_metrics.py
└── scientific_description.json
```

## 分析要求

1. 只在 metadata 指定的有效 EBSD 成像区域内工作；不要加入标尺、文字、图例、仪器信息或其他非成像区域。
2. 输出两张独立的单通道 8-bit PNG 掩膜，像素只能是 0 或 255，尺寸必须与有效区域完全一致且像素级对齐：

   - `coarse_grain_mask.png`：等效直径严格大于有效完整晶粒 P95 的晶粒；
   - `elongated_grain_mask.png`：Aspect Ratio 严格大于 3.0 的晶粒。
3. `metrics.json` 必须为 JSON 对象，并至少包含：

```json
{
  "grain_count": 0,
  "equivalent_diameter_mean_um": 0.0,
  "equivalent_diameter_median_um": 0.0,
  "equivalent_diameter_p95_um": 0.0,
  "coarse_grain_count_ratio": 0.0,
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

   其中数量、直径、面积和平均 Aspect Ratio 只统计有效完整晶粒；粗晶数量比例是粗晶有效粒数除以有效粒数；面积比例的分母是完整有效 EBSD 画布像素数。主轴区间是 `[0,30]`、`[30,60]`、`[60,90]`、`[90,120]`、`[120,150]` 或 `[150,180]` 之一。
5. `calculate_metrics.py` 必须能独立执行，并严格支持：

```bash
python3 -I calculate_metrics.py \
  --coarse coarse_grain_mask.png \
  --elongated elongated_grain_mask.png \
  [--valid-mask valid_region_mask.png] \
  --output OUTPUT.json
```

   输出 `coarse_grain_area_ratio` 和 `elongated_grain_area_ratio`，分别为掩膜与有效区域交集像素数除以有效区域像素数。没有额外有效区域掩膜时，metadata 中的完整有效画布就是分母。
6. `scientific_description.json` 应包含结构化字段和 `description_text`，至少说明整体晶粒尺寸，等效直径 mean/median/P95，粗晶数量比例和面积比例，平均 Aspect Ratio，AR>3.0 拉长晶粒数量比例和面积比例，主轴集中方向及该区间数量/面积占比，粗晶/拉长晶粒空间区域、二者关系和组织异质性。描述中的数值应与自己的定性结论相互支持。不要声称观察到了未经图像支持的相变或性能数值。

提交前可在本地检查：

```bash
python3 -I calculate_metrics.py --coarse coarse_grain_mask.png --elongated elongated_grain_mask.png --output /tmp/metrics_from_masks.json
```
