# EBSD_shape Harbor 单样本测试任务

任务 ID：`EBSD_shape_task_1_EBSDSHAPE_001`，样本：`g01-7`。任务注入一个定义型 `EBSD_shape` Skill，说明有效晶粒、粗晶、AR>3.0、方向区间、指标和输出 schema；Skill 不包含 few-shot 示例。输入是五幅裁剪到有效 EBSD 区域的多模态图像和 `metadata.json`。当前隐藏科学描述真值采用数据准备阶段生成的 LLM 描述，状态为已经验证。

从 MatMicroBench 数据集根目录运行：

```bash
harbor run -p ./tasks/EBSD-shape \
  -i EBSD_shape_task_1_EBSDSHAPE_001 \
  -a terminus-2 \
  -m openai/gpt-5.4 \
  --agent-timeout-multiplier 3
```

提交结果必须写入容器内 `/tmp_workspace/results/`。验证器会检查两类 0/255 掩膜、`metrics.json`、可执行 `calculate_metrics.py` 和 `scientific_description.json`，并输出 `/logs/verifier/reward.json`。

`matmicrobench_score.json` 的结构与 SEM-static/SEM-temporal 保持一致，并提供四类归一化的 `artifact_type_scores`：

```json
{
  "artifact_type_scores": {
    "spatial_image": 0.0,
    "numerical": 0.0,
    "executable_code": 0.0,
    "scientific_conclusion": 0.0
  }
}
```

对应关系为：空间掩膜 A/24、数值指标 B/35、可执行计算代码 C/6、科学描述 D/35。科学描述 Judge 严格依据 `tests/gt/metrics.json` 和 `tests/gt/scientific_description.json`，不使用图像、掩膜或 overlay；D1–D4 下的全部子项逐项评分后汇总。D 类中的数值子项只检查要求的数值是否被提到，以及是否支持 Agent 自己的定性结论，不比较其与 GT 数值的接近程度，也不使用 `tau`；数值准确性由 B 类评分承担。`overall_score` 仍按 A+B+C+D 共 100 分计算。
