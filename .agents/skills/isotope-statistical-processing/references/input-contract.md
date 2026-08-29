# Input contract

`isotope_statistical_processing()` accepts a data frame already restricted to one project, a design list, and ordered label levels.

Required data columns:

- `label`
- `plot`
- `d13c`
- `d15n`
- `e13c`
- `e15n`

An optional `project` column must contain one unique non-missing identifier. All four responses must be numeric and finite; missing values are rejected before fitting. The function does not aggregate technical replicates or remove singleton groups. Label counts therefore describe analysis rows after the declared technical-replicate policy has already been applied. A retained singleton makes the overall status `review_required` even when the explicit policy is `include`.

Required design entries:

```r
design <- list(
  experimental_unit = "author-defined unit",
  technical_replicate_policy = "author-defined policy",
  plot_role = "fixed_block", # random_intercept | fixed_block | independent_confirmed
  singleton_policy = "include", # include | exclude_with_justification
  exclusion_policy = "none unless prespecified",
  selected_branch = "fixed_plot_block", # mixed_random_plot | fixed_plot_block | independent_lm
  within_plot_independence_confirmed = FALSE,
  interaction_terms = character(),
  covariates = character()
)
```

Branch and plot-role combinations are fixed:

| `plot_role` | `selected_branch` |
|---|---|
| `random_intercept` | `mixed_random_plot` |
| `fixed_block` | `fixed_plot_block` |
| `independent_confirmed` | `independent_lm` |

For `independent_lm`, `within_plot_independence_confirmed` must be `TRUE`. A scalar branch applies to all responses; alternatively, provide a named character vector with one branch for each response.

`label_levels` must be a unique ordered character vector containing exactly the observed labels. If `singleton_policy` is `exclude_with_justification`, singleton rows must already be absent from the supplied analysis data.

The return value contains the design record, pre-fit audit, one result per response, and an overall status. Each successful response includes the fitted model, fit checks, one DHARMa simulation object and its four tests, EMM and pairwise tables, CLD, and a normalized result table keyed by `analysis_id + response + label`.
