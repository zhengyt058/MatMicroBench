---
name: sem-static-defect-analysis
description: Analyze one static thermal-barrier-coating SEM image, remove the instrument footer, independently segment pore, crack, and semi-molten-particle masks, compute full-valid-field area ratios, and produce evidence-bounded scientific interpretation. Use for SEM_static tasks.
---

# Static SEM defect analysis

Use this workflow for every `SEM_static` task. Never search for `gt/`, hidden masks, scientific references, or grader code.

## 1. Inspect the visible input

Read `/tmp_workspace/task.json` and `/tmp_workspace/sem_image.jpg`. The source image includes an upper SEM field and a lower scale/instrument-information footer. Identify the valid field without resizing or shifting it. The two bundled examples use 1536×1103 raw images and 1536×1024 valid masks; compare the current input with their footer boundary before selecting the crop.

## 2. Defect semantics

- **Pore**: compact, commonly closed dark regions; round, elliptical, or irregular blocks with relatively low aspect ratio; isolated, clustered, or connected.
- **Crack**: thin elongated irregular dark regions with relatively high aspect ratio; may branch, curve, connect pores, or follow splat/particle boundaries.
- **Semi-molten particle**: retains a comparatively complete particle outline and differs from surrounding spread splats; its edge may have discontinuity, annular pores, interfacial cracks, or local debonding.

Brightness alone is insufficient for identifying a semi-molten particle. Use contour, boundary state, internal texture, and surrounding microstructure together.

The three masks are independent semantic masks. A compound-defect pixel may be foreground in more than one mask. Do not forcibly subtract one class from another.

## 3. Few-shot references

Inspect both examples under `{baseDir}/examples/`:

- `SEMSTA_348`: representative `surface` image with all three classes clearly present;
- `SEMSTA_609`: `interface` example with more complex pore/particle relationships.

Each example contains `sem_image.jpg`, the three target masks, and `example_metadata.json`. Use them to understand the footer crop, binary encoding, class morphology, and area-ratio convention. They are demonstrations only and are not test samples.

## 4. Required masks and metrics

Write three single-channel PNG masks containing only 0 and 255:

```text
/tmp_workspace/results/pore_mask.png
/tmp_workspace/results/crack_mask.png
/tmp_workspace/results/semi_molten_particle_mask.png
```

All masks must match the valid SEM field exactly and remain aligned with its top-left coordinates. For class mask `M`:

```text
area_ratio = count(M > 0) / (mask_width * mask_height)
```

Copy `{baseDir}/scripts/calculate_metrics.py` into the results directory or implement the identical CLI. Run it on the final masks, then write the same three values to `metrics.json`.

Read `{baseDir}/references/output-schema.md` before finalizing JSON files. Run `{baseDir}/scripts/validate_submission.py /tmp_workspace/results` for local format checks.

## 5. Scientific analysis

Base statements on the image and submitted masks. Cover:

- pore morphology/distribution and concentration region;
- crack morphology and dominant direction;
- semi-molten-particle distribution and surrounding defect enrichment;
- multi-class spatial relationships;
- likely regional material problem;
- high-risk defect-region types and why they are risky;
- potential failure risks.

High-risk regions are required at the reference annotation's granularity: identify defect-region types and evidence. Exact image coordinates are optional. Distinguish mask/image observations from material-mechanism inferences, and do not invent process parameters, compositions, or lifetime values.

## 6. Final validation

- All six required result files exist.
- Three masks are `L`-mode PNG, 0/255 only, same valid-field size, with no footer.
- `metrics.json` matches the masks within numerical tolerance.
- `calculate_metrics.py` uses actual foreground pixels and the whole mask canvas, not bounding boxes or contour areas.
- `scientific_analysis.json` follows the schema and contains evidence rather than a list of every template option.
