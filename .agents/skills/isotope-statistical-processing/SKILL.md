---
name: isotope-statistical-processing
description: Fit user-confirmed LM or LMM isotope models and produce diagnostics, marginal means, Tukey comparisons, and compact letter displays as one process. Use for single-project inference on one or more prepared isotope responses; propose LM first but require the user's model decision before fitting. No isotope calculation or plotting.
---

# isotope_statistical_processing

Treat model fitting and multiple comparisons as one process. LM is the initial proposal, not permission to run without confirmation.

## Workflow

1. Read [references/workflow.md](references/workflow.md) before selecting or fitting a model. Treat [references/parameters.json](references/parameters.json) as the fixed parameter source.
2. Ask the user to confirm LM or LMM for the declared research design, proposing LM initially. Record `model_choice_confirmed = TRUE` and `model_choice_reason` only after confirmation. Reuse that recorded decision for the same analysis; revisit it if the design changes. Resolve the remaining design entries. Never switch models automatically from variance, convergence, diagnostic p-values, or significance.
3. Read [references/input-contract.md](references/input-contract.md) to construct the required single-project data and design list.
4. Copy `scripts/isotope_statistical_processing.R` into the target project's reproducible analysis scripts. Do not overwrite a differing existing file.
5. Source the copied script and call `isotope_statistical_processing(data, design, label_levels, responses)`. Specify a single response or an explicit vector; epsilon is not required for a delta-only analysis. The unconfirmed design constructor deliberately stops execution.
6. Inspect every response result. Treat fit failures, warnings, boundary variance, or diagnostic p-values below 0.05 as `review_required`; do not transform, exclude, change family, or switch model branches automatically.
7. Save results only when paths and formats are specified. The function itself performs no file I/O or plotting.

## Runnable example and migration

- [scripts/example_isotope_statistical_processing.R](scripts/example_isotope_statistical_processing.R) demonstrates LM and LMM on synthetic data, with explicit confirmation flags and no output-file writes. Read [references/example.md](references/example.md) for commands and adapting real input roles.
- [references/migration.md](references/migration.md) records the three retired Skills, retained source provenance, changed confirmation requirement, and the intentional replacement of `glht` by `emmeans` contrasts. There is no separate fit-only or supplied-model `glht` entrypoint.

## Interpretation boundary

- EMM estimates, 95% confidence intervals, and adjusted pairwise comparisons are the primary results.
- CLD letters are display aids. Shared letters mean a difference was not detected under the specified Tukey family and alpha; they do not establish equality or equivalence.
- Do not compare letters across response variables.
- If interactions or covariates are required, update the model and EMM specification deliberately before using this fixed runner.
