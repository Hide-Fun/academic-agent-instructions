---
name: isotope-plot-epsilon
description: Create the fixed two-panel ε13C–ε15N isotope plot for projects 4 and 5 from already-prepared R data frames. Use when plotting epsilon reference boxes, target-group error bars and mean points, singleton points, filtered direct labels, and zero reference lines with the Figure 7 axis, theme, panel-order, and annotation specification; do not use it to calculate isotope values, aggregate groups, or prepare reference and target groups.
---

# isotope_plot_epsilon

Render the ε variant without changing the scientific preprocessing.

## Workflow

1. Confirm that R has `ggplot2`, `ggbothbar`, and `patchwork` available.
2. Read [references/input-contract.md](references/input-contract.md) when mapping user data into the required roles or diagnosing validation failures.
3. Keep all isotope calculations, group construction, and aggregation outside this Skill. Ask for prepared inputs if any required role is missing.
4. Copy `scripts/isotope_plot_epsilon.R` into the target project's reproducible analysis scripts before using it for a deliverable. Do not overwrite a differing existing file; choose a new descriptive filename instead.
5. Source the copied script and call `isotope_plot_epsilon(data)`, where `data` is the named list defined by the input contract.
6. Save the returned patchwork object using the target project's explicit format and dimensions. Do not invent output dimensions when the user or project does not specify them.
7. Inspect the rendered figure and verify the checklist below.

```r
source("scripts/isotope_plot_epsilon.R")
epsilon_plot <- isotope_plot_epsilon(epsilon_data)
```

Saving is deliberately separate from this function. Use the requested path, device, and dimensions.

## Required checks

- Project 4 is panel `(a)` above project 5 as panel `(b)`, regardless of input row order.
- Direct labels exclude exactly `Autotrophic plants`.
- Green reference boxes are present and the horizontal and vertical zero lines are the last data layers.
- Axis breaks, limits, aspect ratio, theme, point sizes, error bars, and label nudges match [references/plot-spec.json](references/plot-spec.json).
- Labels are not clipped or unreadably overlapped.
- Report any missing package, invalid input, omitted save setting, or unresolved visual overlap instead of silently changing the specification.
