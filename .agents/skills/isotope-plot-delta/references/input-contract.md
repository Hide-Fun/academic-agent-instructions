# Input contract

`isotope_plot_delta()` accepts one named R list with three data frames. Values must already be calculated and aggregated.

| List entry | Required columns | Meaning |
|---|---|---|
| `multiple_groups` | `d13c`, `d15n`, `label` | Repeated observations used for group error bars and mean points |
| `singleton_groups` | `d13c`, `d15n` | Groups represented by one point; may have zero rows |
| `label_positions` | `mean_d13c`, `mean_d15n`, `label` | Precomputed direct-label positions |

All non-label measurement and position columns must be numeric and finite. Labels must be non-missing and non-empty. Each role must already contain data for one project only. A `project` column is optional; when present in any role, all non-empty roles carrying it must resolve to the same single identifier. Multiple identifiers are rejected instead of being pooled. An empty `singleton_groups` data frame must still define its required measurement columns.
Across the plotted measurements and label positions, both the carbon and nitrogen coordinates must have a nonzero range so that the data-derived aspect ratio can be calculated.

Minimal object shape:

```r
delta_data <- list(
  multiple_groups = data.frame(
    d13c = c(-33, -32, -30, -29),
    d15n = c(-2, -1, 1, 2),
    label = c("group 1", "group 1", "group 2", "group 2")
  ),
  singleton_groups = data.frame(
    d13c = numeric(), d15n = numeric()
  ),
  label_positions = data.frame(
    mean_d13c = c(-32.5, -29.5),
    mean_d15n = c(-1.5, 1.5),
    label = c("group 1", "group 2")
  )
)
```

The Skill does not calculate δ values, means, error ranges, labels, or group membership. Preparing and selecting one project's inputs is a separate analytical task.
