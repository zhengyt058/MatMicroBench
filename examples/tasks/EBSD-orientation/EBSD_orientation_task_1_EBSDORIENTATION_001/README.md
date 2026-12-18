# EBSD_orientation Harbor 单样本任务

任务 ID：`EBSD_orientation_task_1_EBSDORIENTATION_001`，样本：`g01-7`。
输入为同一有效 EBSD 区域的 IPF-X/Y/Z 图及对应 color key。Agent 需要输出
GOS 相对等级的 High（样本内 `GOS >= P95`）和 Elevated（样本内
`GOS >= P75`）晶粒掩膜、五项定量指标、面积比例复现代码和科学描述。

从 MatMicroBench 数据集根目录运行：

```bash
harbor run -p ./tasks/EBSD-orientation \
  -i EBSD_orientation_task_1_EBSDORIENTATION_001 \
  -a terminus-2 \
  -m openai/gpt-5.4 \
  --agent-timeout-multiplier 3
```

提交必须写入容器内 `/tmp_workspace/results/`。验证器按 A 空间 24 分、B 数值
35 分、C 可执行代码 6 分、D 科学描述 35 分评分，并写出
`/logs/verifier/reward.json` 和 `matmicrobench_score.json`。

隐藏科学描述真值是当前数据准备阶段生成的候选描述，状态为已经验证。
