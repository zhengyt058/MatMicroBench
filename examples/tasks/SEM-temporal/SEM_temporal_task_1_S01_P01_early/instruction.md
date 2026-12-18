You are an expert in a restricted, non-interactive environment. Solve the task efficiently before the timeout (1200s). Use the available tools and as many iterative steps as needed. Before finishing, verify that every required output exists and contains a complete, functional solution with no placeholders.

你是一名材料微观表征、计算机视觉和时序预测专家。请根据同一试样、同一视场在早期热震循环下的 SEM 图像，预测后续缺陷演化。

所有可见输入均位于 `/tmp_workspace/`：

- `/tmp_workspace/observed/`：循环次数 0、9、18、27 对应的四张 SEM 灰度图；
- `/tmp_workspace/task.json`：任务元数据、目标循环、缺陷定义、指标公式和输出命名约定；
- 随任务注入的 `SEM_temporal` Skill：固定的 SEM 裂纹/孔隙掩膜提取流程。

不得查找或尝试访问未来真实图像、隐藏掩膜、评分代码或其他测试真值。请基于可见早期序列完成 C036、C045 两个未来循环的预测，并把所有结果写入 `/tmp_workspace/results/`。只能在 `results/` 内创建提交文件。

必须生成以下文件：

```text
/tmp_workspace/results/
├── C036_sem.png
├── C036_crack.png
├── C036_pore.png
├── C045_sem.png
├── C045_crack.png
├── C045_pore.png
├── metrics.json
├── calculate_metrics.py
└── scientific_description.json
```

要求：

1. 两张未来 SEM 必须是与输入完全相同尺寸的单通道 8-bit PNG，不得仅复制某一输入帧作为两个预测结果。
2. 对每张预测 SEM 调用注入 Skill 的固定脚本生成裂纹和孔隙掩膜。掩膜必须与 SEM 同尺寸、单通道且仅含 0/255；裂纹与孔隙不得重叠。
3. `metrics.json` 使用 0—1 比例，至少包含：

```json
{
  "task_id": "S01_P01_early",
  "frames": [
    {
      "cycle": 36,
      "defect_area_ratio": 0.0,
      "crack_area_ratio": 0.0,
      "pore_area_ratio": 0.0,
      "new_defect_area_ratio": 0.0
    }
  ]
}
```

联合缺陷为裂纹与孔隙掩膜的并集。`new_defect_area_ratio` 中，C036 相对最后输入循环 C027 计算，C045 相对预测的 C036 计算。

4. `calculate_metrics.py` 必须提供以下命令行接口，并将四个比例直接写成一个 JSON 对象：

```bash
python3 -I calculate_metrics.py \
  --current-crack CURRENT_CRACK.png \
  --current-pore CURRENT_PORE.png \
  --previous-crack PREVIOUS_CRACK.png \
  --previous-pore PREVIOUS_PORE.png \
  --output OUTPUT.json
```

5. `scientific_description.json` 格式为：

```json
{
  "task_id": "S01_P01_early",
  "description": "在0—45次热震循环期间，……"
}
```

描述应覆盖联合缺陷初始/最终形态、孔隙演化、裂纹演化、主要损伤机制、高风险区域和裂纹发展方向。将掩膜支持的观察与材料机理推断明确区分，避免把预测结果表述为未来实测事实。

为了使描述可核查，请使用具体、有限的空间与方向词：

- 高风险区域至少给出一个相对方位，例如：左上部、上部中央、右上部、左侧中部、中央区域、右侧中部、左下部、下部中央、右下部；不要只写“裂纹附近”或“应力集中区域”。
- 裂纹主方向至少从水平、垂直、倾斜、无明显方向中明确选择；存在分支时可补充“局部分支状”。不要只写“沿主方向发展”。

### 演化比较基准（必须遵守）

- 科学描述中的“初始形态—最终形态”、孔隙演化、裂纹演化、主要损伤机制、高风险区域和发展方向，统一评价 **C000 观测帧到 C045 预测帧** 的整体演化，即 `start_cycle=0`、`end_cycle=45`。
- C009、C018、C027 和 C036 可以作为中间证据说明演化路径，但不能用“C027→C036”或“C036→C045”替代科学描述要求的 **C000→C045** 起止比较。
- `defect_area_ratio`、`crack_area_ratio`、`pore_area_ratio` 分别描述各目标帧自身的面积占比。
- 只有 `new_defect_area_ratio` 采用相邻帧比较：C036 相对 C027，C045 相对预测 C036。
