---
name: reproducible-bar-plot
description: Create or review reproducible bar, stacked-bar, and 100% stacked-bar plots in ggplot2. Use when bar totals, proportions, category order, or hierarchical legends must remain auditable; do not use it to choose an inferential model or conceal distributions behind mean-only bars.
---

# Reproducible bar plot

Make every bar's quantity, denominator, exclusions, and ordering traceable from the source data to the rendered figure.

## Choose the representation

Before using a mean bar, decide whether individual observations, distributions, or uncertainty intervals answer the question more honestly. Use bars for quantities or compositions whose baseline and aggregation are meaningful.

Distinguish these cases explicitly:

- counts or totals: retain the aggregation rule and unit;
- stacked counts: retain segment counts and verify that segments sum to each bar total;
- proportions: retain the denominator, exclusions, and any rare-category aggregation, then verify that every bar sums to 1 within numerical tolerance.

Do not infer sample size or absolute abundance from a 100% stacked bar. Provide those values in the figure, caption, or a companion table when they matter.

## Build auditable plot data

1. Preserve the unaggregated input and create a separate plotting table.
2. Record the grouping keys, summary operation, missing-value policy, denominator, exclusions, and the threshold used for `Other`, `Rare taxa`, or `Unknown`.
3. Check totals before plotting. Stop if a bar has a missing, zero, or otherwise invalid denominator; do not silently drop it.
4. Set factor levels or scale `limits`/`breaks` for bars and segments. Use one meaningful bar order and one shared segment order across the figure. Do not reorder segments independently within each bar.
5. Keep the same category colors across related figures and keep legend order aligned with rendered stack order.

```r
proportion_check <- plot_data |>
  dplyr::summarise(total = sum(proportion), .by = bar_id) |>
  dplyr::mutate(valid = dplyr::near(total, 1))

if (any(!proportion_check$valid)) {
  stop("Every proportional bar must sum to 1")
}
```

## Render the figure

For proportional bars, fix the continuous axis to 0–100%; do not truncate it or use an axis break. Fixed percentage breaks such as 0%, 25%, 50%, 75%, and 100% usually make the denominator visible. Consider horizontal bars for long category labels.

```r
plot_object <- ggplot2::ggplot(
  plot_data,
  ggplot2::aes(x = proportion, y = bar_label, fill = segment)
) +
  ggplot2::geom_col(
    position = ggplot2::position_fill(reverse = TRUE),
    width = 0.82,
    colour = "black",
    linewidth = 0.2
  ) +
  ggplot2::scale_x_continuous(
    limits = c(0, 1),
    breaks = seq(0, 1, by = 0.25),
    labels = scales::label_percent(accuracy = 1),
    expand = ggplot2::expansion(mult = 0)
  ) +
  ggplot2::scale_fill_manual(
    values = segment_colors,
    breaks = segment_order,
    drop = FALSE
  )
```

When categories have a real hierarchy, use an axis or legend that displays that structure instead of concatenating opaque labels. `legendry::guide_axis_nested()` and `legendry::guide_legend_group()` are suitable when `legendry` is already available; otherwise use explicit factor levels and a clear grouped legend. If a separator encodes hierarchy, first verify that it cannot occur in actual labels. Keep optional markup support conditional on the target project's dependencies.

Use thin segment boundaries and add direct labels only where they remain legible. Put exact values in a companion table rather than crowding small segments.

## Required checks

- The plotted value, unit, aggregation, missing-value policy, and baseline are explicit.
- Each count stack matches its bar total, or each proportional stack sums to 1 within the declared tolerance.
- Denominators, exclusions, rare-category aggregation, and zero-denominator handling are inspectable.
- Bar, stack, color, and legend orders are deterministic and consistent across related figures.
- The rendered stack direction matches the legend order, including horizontal and reversed stacks.
- A proportional axis spans the full 0–100% range, and sample size or absolute quantity remains available when interpretation needs it.

Saving or exporting the completed plot is a separate responsibility. Use `save-publication-figure` when available, or follow the target project's figure-output rules.
