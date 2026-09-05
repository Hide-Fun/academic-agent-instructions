# Input contract

`isotope_plot_epsilon()` accepts one named R list with four data frames. Values must already be calculated and aggregated.

| List entry | Required columns | Meaning |
|---|---|---|
| `target_multiple_groups` | `e13c`, `e15n`, `label` | Target observations used for group error bars and mean points |
| `reference_multiple_groups` | `e13c`, `e15n` | Reference observations used for green error boxes |
| `singleton_groups` | `e13c`, `e15n` | Groups represented by one point; may have zero rows |
| `label_positions` | `mean_e13c`, `mean_e15n`, `label` | Precomputed direct-label positions |

All non-label measurement and position columns must be numeric and finite. Labels must be non-missing and non-empty. Each role must already contain data for one project only. A `project` column is optional; when present in any role, all non-empty roles carrying it must resolve to the same single identifier. Multiple identifiers are rejected instead of being pooled. An empty `singleton_groups` data frame must still define its required measurement columns.
Across the plotted measurements and label positions, both the carbon and nitrogen coordinates must have a nonzero range so that the data-derived aspect ratio can be calculated.

Minimal object shape:

```r
epsilon_data <- list(
  target_multiple_groups = data.frame(
    e13c = c(2, 3, 5, 6),
    e15n = c(3, 4, 7, 8),
    label = c("group 1", "group 1", "group 2", "group 2")
  ),
  reference_multiple_groups = data.frame(
    e13c = c(0, 0.5, 0, 0.5),
    e15n = c(0, 0.5, 0, 0.5)
  ),
  singleton_groups = data.frame(
    e13c = numeric(), e15n = numeric()
  ),
  label_positions = data.frame(
    mean_e13c = c(2.5, 5.5),
    mean_e15n = c(3.5, 7.5),
    label = c("group 1", "group 2")
  )
)
```

The Skill does not calculate ε values, means, error ranges, labels, or reference and target membership. Preparing and selecting one project's inputs is a separate analytical task.
