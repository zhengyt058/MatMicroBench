#!/usr/bin/env bash
set -euo pipefail

marker="/tmp/matmicrobench-warmup.done"
[[ -f "$marker" ]] && exit 0
cd /tmp_workspace

eval_python="/root/miniconda3/envs/eval/bin/python"
[[ -x "$eval_python" ]]
"$eval_python" -c 'import numpy, PIL, cv2, scipy, skimage, openai'

touch "$marker"
