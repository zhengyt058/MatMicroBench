# Input and output schema

## Input

- One or more readable SEM image files.
- PNG is preferred; grayscale and RGB images are accepted and converted to 8-bit grayscale.
- Each output mask has exactly the input image width and height.

## Output

For input frame ID `{frame_id}`:

```text
{frame_id}_crack.png
{frame_id}_pore.png
```

Both are single-channel PNG files containing only `0` and `255`:

- `255` in the crack mask: crack pixel;
- `255` in the pore mask: pore pixel;
- `0`: background.

The two masks never overlap. Components smaller than 5 pixels are discarded by the fixed
classifier and therefore appear in neither output.

If the input is named `{frame_id}_sem.png`, the extractor removes the `_sem` suffix automatically.
Use `--frame-id {frame_id}` to override the inferred ID for one input.

## Examples

One frame:

```bash
python3 scripts/extract_masks.py predictions/C027_sem.png \
  --output-dir submissions/S01_P01_early
```

Several frames:

```bash
python3 scripts/extract_masks.py predictions/C027_sem.png predictions/C036_sem.png \
  --output-dir submissions/S01_P01_early
```

Existing outputs cause an error. Pass `--overwrite` only when replacing outputs intentionally.

