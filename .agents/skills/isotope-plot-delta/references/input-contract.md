# Input contract

`isotope_plot_delta()` accepts one named R list with three data frames. Values must already be calculated and aggregated.

| List entry | Required columns | Meaning |
|---|---|---|
| `multiple_groups` | `project`, `d13c`, `d15n`, `label` | Repeated observations used for group error bars and mean points |
| `singleton_groups` | `project`, `d13c`, `d15n` | Groups represented by one point; may have zero rows |
| `label_positions` | `project`, `mean_d13c`, `mean_d15n`, `label` | Precomputed direct-label positions |

All non-label measurement and position columns must be numeric and finite. Labels must be non-missing and non-empty. Every non-empty role may contain other projects, but the function deliberately selects `project == 4` and `project == 5`. `multiple_groups` and `label_positions` must contain rows for both selected projects. An empty `singleton_groups` data frame must still define its required columns.

Minimal object shape:

```r
delta_data <- list(
  multiple_groups = data.frame(
    project = c(4, 4, 5, 5),
    d13c = c(-33, -32, -30, -29),
    d15n = c(-2, -1, 1, 2),
    label = c("group 1", "group 1", "group 2", "group 2")
  ),
  singleton_groups = data.frame(
    project = integer(), d13c = numeric(), d15n = numeric()
  ),
  label_positions = data.frame(
    project = c(4, 5),
    mean_d13c = c(-32.5, -29.5),
    mean_d15n = c(-1.5, 1.5),
    label = c("group 1", "group 2")
  )
)
```

The Skill does not calculate δ values, means, error ranges, labels, or group membership. Preparing those inputs is a separate analytical task.
