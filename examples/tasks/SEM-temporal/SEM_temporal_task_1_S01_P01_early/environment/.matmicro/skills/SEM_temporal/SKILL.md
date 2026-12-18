---
name: sem-defect-mask-analysis
description: Extract deterministic crack and pore masks from predicted or observed SEM images for the SEM temporal-damage tasks. Use when preparing the required masks; do not use it to calculate benchmark metrics or access scoring truth.
---

# SEM defect mask analysis

Run the bundled extractor on every SEM frame that needs defect masks:

```bash
python3 {baseDir}/scripts/extract_masks.py IMAGE.png --output-dir OUTPUT_DIR
```

`{baseDir}` is the injected Skill directory supplied by MatMicroBench. The algorithm and thresholds
are fixed. Do not tune, replace, or post-process them for individual frames. A filename ending in
`_sem` is normalized to its frame ID, so `C027_sem.png` produces `C027_crack.png` and
`C027_pore.png`.

Treat white pixels (`255`) as defect and black pixels (`0`) as background. Crack and pore masks are
mutually exclusive. Check output dimensions and binary encoding before submission.

For multiple inputs, pass all paths in one call. Use `--frame-id` only with a single input when its
filename is not the required frame ID.

Read `{baseDir}/references/io-schema.md` when constructing a submission or diagnosing an
input/output validation error. Do not search for evaluator files or ground truth.
