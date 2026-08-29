# Input contract

`isotope_plot_epsilon()` accepts one named R list with four data frames. Values must already be calculated and aggregated.

| List entry | Required columns | Meaning |
|---|---|---|
| `target_multiple_groups` | `project`, `e13c`, `e15n`, `label` | Target observations used for group error bars and mean points |
| `reference_multiple_groups` | `project`, `e13c`, `e15n` | Reference observations used for green error boxes |
| `singleton_groups` | `project`, `e13c`, `e15n` | Groups represented by one point; may have zero rows |
| `label_positions` | `project`, `mean_e13c`, `mean_e15n`, `label` | Precomputed direct-label positions |

All non-label measurement and position columns must be numeric and finite. Labels must be non-missing and non-empty. Every non-empty role may contain other projects, but the function deliberately selects `project == 4` and `project == 5`. Target, reference, and label roles must contain rows for both selected projects. An empty `singleton_groups` data frame must still define its required columns.

Minimal object shape:

```r
epsilon_data <- list(
  target_multiple_groups = data.frame(
    project = c(4, 4, 5, 5),
    e13c = c(2, 3, 5, 6),
    e15n = c(3, 4, 7, 8),
    label = c("group 1", "group 1", "group 2", "group 2")
  ),
  reference_multiple_groups = data.frame(
    project = c(4, 4, 5, 5),
    e13c = c(0, 0.5, 0, 0.5),
    e15n = c(0, 0.5, 0, 0.5)
  ),
  singleton_groups = data.frame(
    project = integer(), e13c = numeric(), e15n = numeric()
  ),
  label_positions = data.frame(
    project = c(4, 5),
    mean_e13c = c(2.5, 5.5),
    mean_e15n = c(3.5, 7.5),
    label = c("group 1", "group 2")
  )
)
```

The Skill does not calculate ε values, means, error ranges, labels, or reference and target membership. Preparing those inputs is a separate analytical task.
