# MatMicroBench: Towards Realistic Agentic Materials Microstructure Characterization

> **Can an AI agent carry out real materials-microstructure analysis, end-to-end?**

[![Dataset](https://img.shields.io/badge/🤗%20Dataset-MatMicroBench-yellow)](https://huggingface.co/datasets/lututu/MatMicroBench)
[![Harbor](https://img.shields.io/badge/format-Harbor-blue)](https://github.com/harbor-framework/harbor)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

This is the official repository of the paper *MatMicroBench: Towards Realistic Agentic Materials Microstructure Characterization* (paper link coming soon). It contains the evaluation code, agent wrappers, examples, and full results. The benchmark data is hosted on [Hugging Face](https://huggingface.co/datasets/lututu/MatMicroBench).

**MatMicroBench** evaluates agents on realistic microstructural characterization. Agents work on **experimentally acquired SEM and EBSD data** and complete long-horizon scientific analyses with multiple interdependent outputs. Each task requires the agent to produce four kinds of artifacts — spatial evidence, executable code, numerical results, and scientific conclusions — so performance can be diagnosed across four capabilities: **Observe**, **Model**, **Measure**, and **Reason**.

The benchmark contains **64 instances** built from controlled laboratory experiments on 36 specimens, across four complementary tasks. Under a fixed harness, even the strongest model reaches only **53.38** overall, and no model leads on all four tasks.

### Four capabilities, four artifacts

| Capability | What it means | Artifact the agent submits | How it is scored |
| --- | --- | --- | --- |
| **C1 · Observe** | Identify, localize, and relate relevant microstructural evidence | Pixel-aligned binary masks of defects or grains (and predicted SEM images for SEM-T) | Dice / IoU, image similarity (FSIM, GMSD) |
| **C2 · Model** | Turn analysis rules into correct, executable procedures | A standalone `calculate_metrics.py` | Consistency with the submitted masks and re-execution on hidden probe inputs |
| **C3 · Measure** | Produce accurate quantitative characteristics | `metrics.json` with area fractions, grain-size, shape, and orientation statistics | Tolerance-scaled error against expert measurements |
| **C4 · Reason** | Integrate evidence and measurements into scientific conclusions | A structured scientific description | Item-by-item LLM judge against an expert conclusion list |

### What sets it apart

- **Experiment-grounded data.** All data come from controlled laboratory experiments rather than published figures or public databases. Materials experts prepared 36 specimens across different processing conditions and compositions.
- **Expert references for every artifact.** Experts annotated masks in Label Studio, defined the calculation rules, computed the reference measurements, and wrote item-level scientific conclusions.
- **Beyond question answering.** Tasks are open-ended, multi-step workflows. An agent cannot pass by writing a fluent report without doing the measurements, or the other way round.
- **Reproducible and isolated.** Every task is a [Harbor](https://github.com/harbor-framework/harbor) task running in its own Docker container. References and grading code are injected only after the agent finishes.
- **Verified grading.** Every task ships an oracle solution (`solution/solve.sh`) that reproduces the references and scores exactly 1.0, so the graders can be checked end-to-end.

---

## Leaderboard

All 15 models are evaluated with the **Terminus-2** harness. Each task category is averaged over its instances, and **Overall** is the equal-weight average of the four task categories. Time and cost are per-instance averages, macro-averaged over tasks. **NTR** is the percentage of runs that finish within the one-hour limit.

| Rank | Model | Org | Overall | SEM-S | SEM-T | EBSD-S | EBSD-O | Time (min) | Cost ($) | NTR (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🥇 | **Claude Opus 5** | Anthropic | **53.38** | **58.74** | 65.26 | **49.02** | 40.50 | 22.12 | 1.79 | 100.00 |
| 🥈 | GPT-5.6 Sol | OpenAI | 53.33 | 55.42 | **66.45** | 47.08 | 44.38 | 4.74 | 0.57 | 100.00 |
| 🥉 | GPT-5.5 | OpenAI | 52.96 | 51.00 | 65.44 | 46.64 | **48.74** | 5.05 | 0.69 | 100.00 |
| 4 | Gemini 3.7 Flash | Google DeepMind | 49.04 | 48.90 | 63.52 | 44.10 | 39.64 | 13.61 | 0.95 | 100.00 |
| 5 | Kimi K3 | Moonshot AI | 48.82 | 53.34 | 59.69 | 42.66 | 39.60 | 27.83 | 0.68 | 96.46 |
| 6 | Claude Sonnet 4.6 | Anthropic | 48.32 | 47.82 | 59.77 | 41.35 | 44.32 | 6.72 | 0.50 | 100.00 |
| 7 | DeepSeek V4 Pro | DeepSeek | 47.66 | 46.79 | 60.46 | 36.50 | 46.88 | 16.26 | 0.42 | 100.00 |
| 8 | GPT-5.4 | OpenAI | 46.68 | 42.62 | 60.76 | 40.04 | 43.30 | 3.92 | 0.40 | 98.96 |
| 9 | MiniMax M3 | MiniMax | 46.46 | 42.32 | 63.74 | 37.50 | 42.29 | 14.20 | 0.53 | 100.00 |
| 10 | Gemini 3.1 Pro | Google DeepMind | 45.84 | 43.82 | 57.59 | 36.18 | 45.76 | 5.26 | 0.47 | 100.00 |
| 11 | Grok 4.5 | xAI | 39.63 | 52.75 | 64.18 | 22.87 | 18.72 | 15.64 | 1.29 | 92.50 |
| 12 | Grok 4.3 | xAI | 35.85 | 35.46 | 49.20 | 27.38 | 31.36 | 2.78 | 1.00 | 98.75 |
| 13 | GLM 5.3 | Zhipu AI | 34.86 | 33.11 | 64.55 | 35.63 | 6.13 | 47.17 | 1.47 | 55.21 |
| 14 | Step 3.5 Flash | StepFun | 28.55 | 30.19 | 34.10 | 26.47 | 23.45 | 39.44 | 0.06 | 68.13 |
| 15 | Qwen3.8-Max | Alibaba Cloud | 20.77 | 38.99 | 44.10 | 0.00 | 0.00 | 55.79 | 0.93 | 30.42 |

No model leads on all four tasks. Low-ranked models mostly fail because they do not finish within the time limit. For example, Qwen3.8-Max does not complete any EBSD instance within one hour.

### Capability scores

Normalized capability scores (0–100), averaged over the four tasks in the same way as Overall. Most models write working analysis code (Model), but strong code execution does not translate into accurate masks, measurements, or conclusions.

| Model | C1 Observe | C2 Model | C3 Measure | C4 Reason |
| --- | --- | --- | --- | --- |
| Claude Opus 5 | 42.59 | 92.50 | 45.75 | **59.09** |
| GPT-5.6 Sol | **44.80** | 92.50 | 45.02 | 56.16 |
| GPT-5.5 | 41.27 | 95.00 | 43.13 | 58.72 |
| Gemini 3.7 Flash | 44.66 | 88.34 | **46.79** | 44.49 |
| Kimi K3 | 39.71 | 92.29 | 43.72 | 50.17 |
| Claude Sonnet 4.6 | 39.16 | **98.34** | 42.20 | 46.60 |
| DeepSeek V4 Pro | 38.30 | 91.67 | 41.52 | 47.59 |
| GPT-5.4 | 37.08 | 87.62 | 39.43 | 48.32 |
| MiniMax M3 | 37.21 | 94.84 | 42.19 | 45.10 |
| Gemini 3.1 Pro | 40.84 | 89.17 | 42.97 | 38.80 |
| Grok 4.5 | 33.73 | 66.66 | 30.76 | 43.88 |
| Grok 4.3 | 33.31 | 79.01 | 29.87 | 30.20 |
| GLM 5.3 | 33.19 | 59.88 | 29.57 | 34.02 |
| Step 3.5 Flash | 27.22 | 62.01 | 26.19 | 22.70 |
| Qwen3.8-Max | 19.57 | 36.46 | 18.54 | 18.90 |

### Harness comparison

Six representative models evaluated with Terminus-2, OpenCode, and their vendor-default harness. Overall score; bold marks the best harness for each model.

| Model | Terminus-2 | OpenCode | Claude Code | Codex | Gemini CLI |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5 | 53.38 | 52.22 | **54.98** | – | – |
| Claude Sonnet 4.6 | 48.32 | 48.11 | **48.57** | – | – |
| GPT-5.6 Sol | 53.33 | 52.59 | – | **56.10** | – |
| GPT-5.5 | 52.96 | 54.12 | – | **56.69** | – |
| Gemini 3.7 Flash | **49.04** | 46.07 | – | – | 46.04 |
| Gemini 3.1 Pro | **45.84** | 41.90 | – | – | 42.59 |

Harness effects vary by model and task, so models and harnesses should be chosen together. Per-instance results for every Terminus-2 run are in [`results/`](results/).

---

## Tasks

| Task | Directory | Instances | Input | Agent must produce |
| --- | --- | --- | --- | --- |
| **SEM-S** · Static Defect-State Analysis | `SEM-static` | 20 | One SEM image of a thermal-barrier coating (with scale bar and instrument banner) | Pore / crack / semi-molten-particle masks, area fractions, `calculate_metrics.py`, analysis of morphology, spatial relationships, regional issues, and failure risks |
| **SEM-T** · Temporal Defect-Evolution Analysis | `SEM-temporal` | 24 | Historical SEM observations of the same specimen and field of view under thermal-shock cycling | Predicted SEM images at future cycles, crack / pore masks, defect and new-defect fractions, `calculate_metrics.py`, analysis of defect evolution |
| **EBSD-S** · Inter-Grain Structure Analysis | `EBSD-shape` | 10 | Band-contrast, Euler, and IPF-X/Y/Z maps with sampling metadata | Coarse-grain and elongated-grain masks, grain count / size / aspect-ratio / principal-axis statistics, `calculate_metrics.py`, analysis of morphology and heterogeneity |
| **EBSD-O** · Intra-Grain Orientation-Variation Analysis | `EBSD-orientation` | 10 | IPF-X/Y/Z maps with color keys and sampling metadata | High-GOS (≥ P95) and elevated-GOS (≥ P75) grain masks, count and area fractions, `calculate_metrics.py`, analysis of spatial distribution |

SEM-S uses 20 specimens. SEM-T uses six specimens, each observed at two fixed locations as an early and a late sequence, giving 24 instances. Ten further specimens are characterized by EBSD and shared by EBSD-S and EBSD-O.

Each task injects a domain **skill** that experts consider necessary: defect and grain definitions, metric formulas, the output schema, and for SEM-S two few-shot examples that are not test instances. Task instructions are written in Chinese, with an English system preamble.

### Scoring

Each instance is scored with a 100-point rubric. Materials experts set the point budget of each capability according to the scientific goal of the task:

| Task | C1 Observe | C2 Model | C3 Measure | C4 Reason |
| --- | --- | --- | --- | --- |
| SEM-S | 33 | 7 | 15 | 45 |
| SEM-T | 50 | 10 | 20 | 20 |
| EBSD-S | 24 | 6 | 35 | 35 |
| EBSD-O | 24 | 6 | 35 | 35 |

Scientific conclusions are scored by an LLM judge. The paper uses **GPT-5.4**, and its agreement with three independent human evaluators is reported in the paper's appendix. The judge model and endpoint are configurable (`JUDGE_MODEL`, default `openai/gpt-5.4`; any OpenAI-compatible endpoint).

Each verifier writes `/logs/verifier/reward.json` (all sub-scores, with `overall_score` in [0, 1]) and a detailed `matmicrobench_score.json` with per-item breakdowns and judge rationales.

---

## Quick Start

### 1. Install Harbor and Docker

```bash
uv tool install harbor     # or: pip install harbor
docker --version           # Docker must be installed and running
```

### 2. Download the tasks and image

```bash
git clone https://github.com/zhengyt058/MatMicroBench.git
cd MatMicroBench

hf download lututu/MatMicroBench --repo-type dataset --local-dir ./MatMicroBench-data
docker load -i MatMicroBench-data/Images/matmicrobench-eval_v1.0.tar
```

### 3. Configure the judge

```bash
cp .env.example .env       # fill in OPENROUTER_API_KEY and, if needed, OPENROUTER_BASE_URL
set -a; source .env; set +a
```

### 4. Run

The paper protocol gives each agent one hour per instance. Instructions state a 1200 s budget, and the runs use `--agent-timeout-multiplier 3`:

```bash
# One task category with a built-in Harbor agent
harbor run -p ./MatMicroBench-data/tasks/SEM-static \
  -a terminus-2 -m openai/gpt-5.5 \
  --agent-timeout-multiplier 3 -n 4

# A single instance
harbor run -p ./MatMicroBench-data/tasks/EBSD-shape \
  -i EBSD_shape_task_1_EBSDSHAPE_001 \
  -a claude-code -m anthropic/claude-opus-5 \
  --agent-timeout-multiplier 3

# Agent wrappers shipped in this repository (OpenCode, Gemini CLI)
PYTHONPATH=. harbor run -p ./MatMicroBench-data/tasks/SEM-temporal \
  -a agents.opencode:OpenCode -m openai/gpt-5.5 \
  --agent-timeout-multiplier 3
```

Results are written to `jobs/<timestamp>/`. Inspect them with `harbor view jobs`.

### Verify the graders (no API key needed)

```bash
harbor run -p ./MatMicroBench-data/tasks/SEM-static -a oracle -n 8
```

The oracle submission reproduces the expert references exactly, and every instance should score 1.0. The oracle solutions are generated from the references with [`scripts/build_oracle_solutions.py`](scripts/build_oracle_solutions.py).

### Try a single example first

[`examples/tasks/`](examples/tasks/) contains one complete instance from each task. After loading the Docker image, you can run them without downloading the full dataset: `harbor run -p examples/tasks/<task> -a oracle`.

---

## Repository Layout

```text
MatMicroBench/
├── agents/          # Harbor agent wrappers (OpenCode, Gemini CLI)
├── docker/          # Dockerfiles for the evaluation image and harness-specific images
├── examples/tasks/  # One complete Harbor task per task category
├── results/         # Per-instance Terminus-2 results (TSV)
└── scripts/         # Oracle solution builder and utilities
```

The Hugging Face dataset contains:

```text
MatMicroBench (dataset)
├── tasks/
│   ├── SEM-static/<instance>/        # task.toml, instruction.md, environment/, tests/, solution/
│   ├── SEM-temporal/<instance>/
│   ├── EBSD-shape/<instance>/
│   └── EBSD-orientation/<instance>/
└── Images/matmicrobench-eval_v1.0.tar
```

---

## Citation

```bibtex
@misc{matmicrobench2026,
  title  = {MatMicroBench: Towards Realistic Agentic Materials Microstructure Characterization},
  author = {MatMicroBench Authors},
  year   = {2026},
  url    = {https://github.com/zhengyt058/MatMicroBench}
}
```

The arXiv citation will be added once the paper is available.

## Acknowledgements

- [Harbor](https://github.com/harbor-framework/harbor) provides the task format, the Terminus-2 harness, and the evaluation runner.
- The evaluation image builds on the Ubuntu image of [WildClawBench](https://github.com/InternLM/WildClawBench), whose harness and grading design inspired this benchmark.
- Expert annotations were made with [Label Studio](https://github.com/HumanSignal/label-studio).

## License

Code and data are released under the [MIT License](LICENSE).
