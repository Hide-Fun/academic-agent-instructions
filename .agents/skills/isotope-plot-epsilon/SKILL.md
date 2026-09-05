---
name: isotope-plot-epsilon
description: Create a single-project ε13C–ε15N isotope plot with data-derived axis limits from already-prepared R data frames. Use when plotting epsilon reference boxes, target-group error bars and mean points, singleton points, filtered direct labels, and zero reference lines; do not use it to calculate isotope values, aggregate groups, or combine multiple projects.
---

# isotope_plot_epsilon

Render the ε variant without changing the scientific preprocessing.

## Workflow

1. Confirm that R has `ggplot2` and `ggbothbar` available.
2. Read [references/input-contract.md](references/input-contract.md) when mapping user data into the required roles or diagnosing validation failures.
3. Keep all isotope calculations, group construction, and aggregation outside this Skill. Ask for prepared inputs if any required role is missing. If the isotope quantity, reference rule, uncertainty, or panel comparison is not yet fixed, use `$isotope-figure-workflow` first instead of coercing the input into this Skill's list contract.
4. Copy `scripts/isotope_plot_epsilon.R` into the target project's reproducible analysis scripts before using it for a deliverable. Do not overwrite a differing existing file; choose a new descriptive filename instead.
5. Source the copied script and call `isotope_plot_epsilon(data)`, where `data` contains one project's named data frames as defined by the input contract.
6. Hand the returned ggplot object to `$save-publication-figure`, using the target project's explicit format and dimensions. Do not invent output dimensions when the user or project does not specify them.
7. Inspect the rendered figure and verify the checklist below.

```r
source("scripts/isotope_plot_epsilon.R")
epsilon_plot <- isotope_plot_epsilon(epsilon_data)
```

Saving is deliberately separate from this function and follows the selected export Skill and project contract.

## Required checks

- The output is one untagged panel for one project. Reject inputs containing more than one project identifier.
- Direct labels exclude exactly `Autotrophic plants`.
- Green reference boxes are present and the horizontal and vertical zero lines are the last data layers.
- Data-derived axis limits, aspect ratio, theme, point sizes, error bars, and label nudges match [references/plot-spec.json](references/plot-spec.json). Use fixed limits only when the user or an external figure specification explicitly requires them.
- Labels are not clipped or unreadably overlapped.
- Report any missing package, invalid input, omitted save setting, or unresolved visual overlap instead of silently changing the specification.
