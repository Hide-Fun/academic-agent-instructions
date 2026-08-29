---
name: isotope-statistical-processing
description: Fit explicitly design-selected single-project isotope models for d13c, d15n, e13c, and e15n, then produce fit checks, DHARMa diagnostics, estimated marginal means, Tukey comparisons, and compact letter displays. Use for isotope inference after epsilon preparation; do not use it to choose a model automatically, calculate epsilon, compare projects, or draw figures.
---

# isotope_statistical_processing

Run inference only after the research design decisions are explicit.

## Workflow

1. Read [references/workflow.md](references/workflow.md) before selecting or fitting a model. Treat [references/parameters.json](references/parameters.json) as the fixed parameter source.
2. Resolve every `AUTHOR_INPUT_NEEDED` item from the research design. Never infer the model branch from plot count, convergence, DHARMa p-values, or statistical significance.
3. Read [references/input-contract.md](references/input-contract.md) to construct the required single-project data and design list.
4. Copy `scripts/isotope_statistical_processing.R` into the target project's reproducible analysis scripts. Do not overwrite a differing existing file.
5. Source the copied script and call `isotope_statistical_processing(data, design, label_levels)`.
6. Inspect every response result. Treat fit failures, warnings, boundary variance, or diagnostic p-values below 0.05 as `review_required`; do not transform, exclude, change family, or switch model branches automatically.
7. Save results only when paths and formats are specified. The function itself performs no file I/O or plotting.

## Interpretation boundary

- EMM estimates, 95% confidence intervals, and adjusted pairwise comparisons are the primary results.
- CLD letters are display aids. Shared letters mean a difference was not detected under the specified Tukey family and alpha; they do not establish equality or equivalence.
- Do not compare letters across response variables.
- If interactions or covariates are required, update the model and EMM specification deliberately before using this fixed runner.
