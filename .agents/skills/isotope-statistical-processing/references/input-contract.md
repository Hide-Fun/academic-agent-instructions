# Input contract

`isotope_statistical_processing(data, design, label_levels, responses)` accepts one project's prepared wide data frame. One or more explicitly named numeric response columns may be used; the default response vector is c("d13c", "d15n", "e13c", "e15n"). A delta-only run can use responses = "d13c" and does not need epsilon columns.

## Data roles

- label: group labels; at least two observed labels.
- responses: distinct numeric finite columns, not metadata roles. General response names are supported without evaluating their text as R code.
- plot: required for mixed_random_plot and fixed_plot_block, optional for independent_lm. Do not invent a dummy plot to satisfy a schema.
- project: optional; when provided, exactly one nonmissing identifier.
- observation_id: optional nonempty, nonmissing unique record ID. If absent, input row names are retained as record IDs, not independent experimental units.

Input column names must be unique. label_levels must be a unique ordered character vector containing exactly the observed labels. The function does not aggregate technical replicates, drop missing rows, or remove singleton groups.

Long response/group/cluster inputs from the retired Skills must be mapped upstream: select or reshape the declared responses into columns, map the group to label and the actual block to plot when needed. Validate keys before reshaping; do not pool projects or silently average duplicates.

## User-confirmed design

`isotope_statistical_processing_design()` returns an **unconfirmed** proposal: selected_branch = "independent_lm", model_choice_confirmed = FALSE. It cannot run until the user has decided.

After confirmation, supply:

```r
design <- isotope_statistical_processing_design()
design$model_choice_confirmed <- TRUE  # only after the user's decision
design$model_choice_reason <- "Recorded reason for this analysis"
design$experimental_unit <- "Author-defined independent unit"
design$technical_replicate_policy <- "Author-defined upstream treatment"
design$singleton_policy <- "include"
design$exclusion_policy <- "Prespecified exclusions, or explicitly none"
design$within_plot_independence_confirmed <- TRUE  # only if confirmed
```

Do not use example answers as evidence about real data. The runner requires a resolved model_choice_reason and all design entries. If selected_branch is omitted from a supplied list, the LM proposal is used but the confirmation and design checks remain mandatory.

| Decision | plot_role | selected_branch | Other condition |
| --- | --- | --- | --- |
| LM | independent_confirmed | independent_lm | within_plot_independence_confirmed = TRUE |
| LMM | random_intercept | mixed_random_plot | actual plot column with at least two levels |
| Fixed-block LM | fixed_block | fixed_plot_block | actual plot column |

Branches may be scalar or named per response, but must agree with the declared plot_role. No automatic switch is made from variance, convergence or significance. A stored decision is reusable only for the same research design.

## Outputs

The result retains the resolved design and model_selection record, prefit_audit (including record IDs), and one result per response. A successful fit retains the model, fit checks, diagnostic objects, EMM and comparison/CLD tables. Fit or diagnostic failures are reported, not replaced with another model.

Top-level model_summary_table combines fixed-effect coefficient and marginal-mean rows, distinguished by result_type. The contrast_table combines emmeans Tukey comparisons and records analysis_id, response, comparison_family_id, adjustment and unadjusted_p_value in addition to the source-returned estimates, intervals and adjusted p.value. Separate responses form separate comparison families.

Files and plots are not written by the runner.
