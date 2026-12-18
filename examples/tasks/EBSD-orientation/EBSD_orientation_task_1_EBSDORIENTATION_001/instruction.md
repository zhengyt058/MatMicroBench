You are an expert in EBSD orientation mapping, grain segmentation, and quantitative materials characterization. Work in a restricted, non-interactive environment and finish within the task timeout. Before finishing, verify that every required output exists and is readable. A task-local `EBSD_orientation` Skill is injected; read it before analysis. It contains definitions, metric conventions, and output schema only, with no few-shot examples.

可见输入位于 `/tmp_workspace/`：

- `IPF-X_image.png`、`IPF-Y_image.png`、`IPF-Z_image.png`：同一有效区域的三个 IPF 方向图；
- `IPF-X_color_key.png`、`IPF-Y_color_key.png`、`IPF-Z_color_key.png`：对应方向的三角色标；
- `metadata.json`：有效区域、采样网格、像素比例和坐标约定；
- `task.json`：任务定义和输出约定。

不得查找、猜测或访问隐藏的 `tests/gt`、评分代码、真值掩膜、真值指标或科学标签。只能将提交文件写入 `/tmp_workspace/results/`。

## 必须提交

```text
/tmp_workspace/results/
├── high_grain_mask.png
├── elevated_grain_mask.png
├── metrics.json
├── calculate_metrics.py
└── scientific_description.json
```

## 分析要求

1. 只在 metadata 指定的有效 EBSD 成像区域内工作；不得加入标尺、文字、图例或仪器信息。
2. 输出两张独立的单通道 8-bit PNG 掩膜，像素只能是 0 或 255，尺寸必须与有效区域完全一致且像素级对齐：
   - `high_grain_mask.png`：有效完整晶粒中取向差达到样本内 P95 的晶粒（`GOS >= P95`）；
   - `elevated_grain_mask.png`：有效完整晶粒中取向差达到样本内 P75 的晶粒（`GOS >= P75`）。
   High 必须是 Elevated 的子集。IPF 颜色只是 GOS 的视觉间接证据，不能代替原始取向数据计算的 GOS。
3. `metrics.json` 必须是 JSON 对象，并至少包含：

```json
{
  "grain_count": 0,
  "high_grain_count_ratio": 0.0,
  "high_grain_area_ratio": 0.0,
  "elevated_grain_count_ratio": 0.0,
  "elevated_grain_area_ratio": 0.0
}
```

   数量比例以有效完整晶粒数为分母；面积比例以完整有效 EBSD 画布像素数为分母。
4. `calculate_metrics.py` 必须能独立执行，并严格支持：

```bash
python3 -I calculate_metrics.py \
  --high high_grain_mask.png \
  --elevated elevated_grain_mask.png \
  [--valid-mask valid_region_mask.png] \
  --output OUTPUT.json
```

   代码必须复现两类面积比例，检查尺寸一致性和 High 是否为 Elevated 子集，并正确处理空掩膜。
5. `scientific_description.json` 必须包含结构化字段和 `description_text`，至少说明整体取向展宽等级、P75/P95 数量与面积比例、High 晶粒主要区域和聚集模式、三幅 IPF 图的颜色变化间接证据、晶内取向变化及异质性。不要声称观察到未经输入支持的相变、织构强度、工艺参数或性能数值。

提交前请自行执行 `calculate_metrics.py` 并检查两个掩膜的模式、二值性、尺寸和子集关系。
