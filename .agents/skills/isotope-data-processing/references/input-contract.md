# Input contract

`isotope_data_processing()` accepts one in-memory data frame. It cleans column names before checking this schema.

Required for epsilon calculation:

- `project`
- `plot`
- `label`
- `d13c`
- `d15n`

Also required when `create_summary = TRUE`:

- `c_concentration_mmol_g`
- `n_concentration_mmol_g`

`d13c`, `d15n`, and the concentration columns must be numeric. `project`, `plot`, and `label` cannot be missing; normalized labels cannot be empty. Existing `type`, `e13c`, and `e15n` columns are intentionally replaced.

The function returns a named list:

- `enriched`: normalized selected-profile rows with `type`, `e13c`, and `e15n`.
- `summary`: one row per `project × label × type`, or `NULL` when summaries are disabled.
- `reference_profile`: the profile used.

The autotrophic profile retains all input rows and recognizes exactly `Autotrophic plants` after NFKC and whitespace normalization. The peloton profile retains only projects 1 and 2 and recognizes the case-sensitive pattern `peloton`. Do not mix profiles in one call.
