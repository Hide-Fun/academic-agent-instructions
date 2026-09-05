---
name: reproducible-upset-plot
description: Create or review reproducible UpSet plots with explicit set membership, intersection selection, ordering, and missing-value policy. Use when set overlaps should be shown with ComplexUpset; do not use it to define the scientific meaning of sets or to replace simpler overlap summaries without checking that an UpSet plot is warranted.
---

# Reproducible UpSet plot

Represent set intersections without hiding membership, ordering, or filtering decisions behind package defaults.

## Workflow

1. Confirm the observational unit and the scientific meaning of each set before plotting. Supply one logical column per selected set, preserve a traceable row key, and decide explicitly whether missing membership is excluded or represented as `FALSE`; do not silently coerce `NA`.
2. Define the ordered set-column vector and the displayed intersection policy in code. Keep `n_intersections`, `min_size`, set ordering, and intersection ordering explicit so omitted intersections can be identified.
3. Use `ComplexUpset::upset()` unless the target project specifies another implementation. Set `intersect`, a meaningful set-axis `name`, `sort_sets`, and `sort_intersections_by` explicitly rather than relying on package defaults. If `ComplexUpset` is unavailable, report the missing dependency instead of installing it without permission or silently switching implementations.
4. Make intersection-size labels, colors, and annotations reproducible. Size text geoms in points and keep their relationship to theme text deliberate.
5. Render the plot and inspect the delivered size. Verify that labels remain legible, the shown intersections match the declared policy, and filtering or truncation does not hide an intersection needed for the stated conclusion.

```r
set_columns <- c("Root", "Leaf", "Flower", "Seed")

plot_object <- ComplexUpset::upset(
  membership_data,
  intersect = set_columns,
  name = "Set membership",
  n_intersections = 10,
  min_size = 1,
  sort_sets = FALSE,
  sort_intersections_by = c("degree", "cardinality"),
  base_annotations = list(
    "Intersection size" = ComplexUpset::intersection_size(
      counts = TRUE,
      text = list(size = 8, size.unit = "pt")
    )
  ),
  themes = ComplexUpset::upset_default_themes(
    text = ggplot2::element_text(size = 9)
  )
)
```

## Required checks

- Set columns are logical, correspond to the declared observational unit, and have an explicit missing-value and duplicate-row policy.
- The set list, set order, intersection order, display limit, and minimum size are recoverable from code.
- Empty, missing, and low-frequency intersections are handled deliberately and reported when they affect interpretation.
- Count labels and theme text are legible at the delivered dimensions, and their units are not confused.
- Any displayed subset is described as a subset rather than the complete intersection universe.

Saving or exporting the completed plot is a separate responsibility. Follow the target project's figure-output rules or its dedicated saving Skill when available.
