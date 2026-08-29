---
name: isotope-data-processing
description: Normalize isotope data, assign an explicit autotrophic or peloton reference profile, calculate e13c and e15n within project-by-plot groups, and create descriptive group summaries. Use when preparing isotope data before plotting or modelling; do not use it for file I/O, inferential statistics, or visualization.
---

# isotope_data_processing

Prepare isotope observations deterministically without performing inference or plotting.

## Workflow

1. Read [references/workflow.md](references/workflow.md) for the scientific sequence and exclusions. Treat [references/parameters.json](references/parameters.json) as the fixed parameter source.
2. Confirm which reference profile applies. The parameter default is `autotrophic_reference`; use `peloton_reference` only when the requested analysis uses that explicit baseline.
3. Read [references/input-contract.md](references/input-contract.md) when mapping columns or diagnosing validation failures.
4. Copy `scripts/isotope_data_processing.R` into the target project's reproducible analysis scripts. Do not overwrite a differing existing file.
5. Source the copied script and call `isotope_data_processing(input_data, reference_profile, create_summary)`.
6. Save returned objects only when the user or project specifies paths and formats. The function itself performs no file I/O.

```r
source("scripts/isotope_data_processing.R")
processed <- isotope_data_processing(
  input_data,
  reference_profile = "autotrophic_reference",
  create_summary = TRUE
)
```

## Required checks

- Input column names and character values are normalized in the specified order.
- Every selected `project × plot` group has a valid reference before epsilon calculation.
- Selected-profile row identity and count are preserved through enrichment.
- Reference-group mean epsilon is within `1e-10` of zero for both isotopes.
- Summary keys are unique and singleton standard deviations are `NA`.
- Report validation failures rather than dropping rows, changing profiles, or replacing missing values silently.
