---
name: reproducible-jitter-plot
description: Create or review reproducible, axis-aware jittered point layers in ggplot2. Use when overlapping observations need deterministic display displacement; do not use it to alter source measurements, choose inferential models, or specify beeswarm and quasirandom layouts.
---

# Reproducible jitter plot

Add only the display displacement needed to reveal overlapping observations while preserving the interpretation of measured values.

## Workflow

1. Identify which mapped axes are categorical and which are continuous. Keep source columns unchanged; jitter belongs in the ggplot position adjustment, not the data.
2. Choose the displacement direction from those roles:
   - categorical x and continuous y: use a positive `width` and `height = 0`;
   - continuous x and categorical y: use `width = 0` and a positive `height`;
   - two continuous axes: first consider transparency or another non-displacing encoding. If jitter is still required, keep both displacements as small as the overlap permits and disclose them in the figure documentation.
3. Set `width`, `height`, and an explicit integer `seed` in `ggplot2::position_jitter()`. Select widths from the plot's scale and category spacing; do not treat the example value below as universal.
4. Pass the position object to the point layer. Preserve an existing layer's mappings and aesthetics unless the user or project specification requires a change.
5. Render the figure and compare it with the unjittered values. Verify that continuous-axis positions, outliers, effect direction, and distribution width are not misleading and that points remain within their intended categories.

```r
jitter_position <- ggplot2::position_jitter(
  width = 0.12,
  height = 0,
  seed = 20260101
)

plot_object + ggplot2::geom_point(position = jitter_position)
```

## Required checks

- Re-running the same code and data produces the same point positions.
- `width` and `height` are explicit, and displacement along a continuous measurement axis is zero unless the figure documents why it is needed.
- The plot does not imply variation that is absent from the source measurements.
- The delivered plot reports the selected displacement and seed in reproducible code; add a caption or note when viewers could otherwise mistake jitter for measurement variation.

Saving or exporting the completed plot is a separate responsibility. Follow the target project's figure-output rules or its dedicated saving Skill when available.
