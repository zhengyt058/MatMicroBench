You are an expert in a restricted, non-interactive environment. Solve the task efficiently before the timeout (1200s). Use the available tools and as many iterative steps as needed. Before finishing, verify that every required output exists and contains a complete, functional solution with no placeholders.

你是一名材料微观表征与计算机视觉专家。请对单幅热障涂层 SEM 图像完成有效区域识别、三类缺陷分割、定量计算和科学分析。

可见输入位于 `/tmp_workspace/`：

- `/tmp_workspace/sem_image.jpg`：包含底部标尺、仪器参数和文字区的原始 SEM 图像；
- `/tmp_workspace/task.json`：样本编号 `SEMSTA_001`、观测类型 `surface`、缺陷定义和输出约定；
- 随任务注入的 `SEM_static` Skill：两个非测试 Few-shot 示例、缺陷规则、指标参考代码和输出校验工具。

不得查找或尝试访问隐藏真值、`gt/`、评分代码或人工科学标签。只能将提交文件写入 `/tmp_workspace/results/`。

必须生成：

```text
/tmp_workspace/results/
├── pore_mask.png
├── crack_mask.png
├── semi_molten_particle_mask.png
├── metrics.json
├── calculate_metrics.py
└── scientific_analysis.json
```

要求：

1. 识别原图上方有效 SEM 成像区域，排除底部标尺、仪器信息、文字和非成像区域。掩膜不得缩放或偏移，必须与原图左上方有效区域像素级对齐。
2. 输出孔隙、裂纹和半熔颗粒三张单通道 0/255 PNG 掩膜。三类为独立语义，复合缺陷区域允许掩膜重叠。
3. `metrics.json` 至少包含 `raw_image_size`、`valid_image_size`、`pore_area_ratio`、`crack_area_ratio`、`particle_area_ratio`。面积占比为对应掩膜非零像素数除以完整有效画布像素数。
4. `calculate_metrics.py` 必须可独立执行，并严格支持：

```bash
python3 -I calculate_metrics.py \
  --pore PORE.png \
  --crack CRACK.png \
  --particle PARTICLE.png \
  --output OUTPUT.json
```

5. `scientific_analysis.json` 必须覆盖孔隙特征、裂纹特征、半熔颗粒特征、多类缺陷空间关系、区域总体问题、高风险缺陷区域类型及判断依据、潜在风险。不额外强制图像坐标，但不能机械罗列所有模板选项。
6. 最终答复前运行 Skill 校验器，确认六个文件存在、三张掩膜尺寸一致且仅含 0/255。
