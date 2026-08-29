---
name: consolidate-csv-outputs
description: Inspect user-specified CSV files or output directories, identify homogeneous groups that can be represented as fewer consolidated CSV tables, modify the scripts that produce those CSVs to write consolidated outputs with explicit parameter or condition columns, rerun the outputs, verify that original values are preserved, and commit the changes. Use when a user asks to merge, combine, consolidate, simplify, or reduce multiple CSV analysis outputs, especially when files differ only by parameter, threshold, sample group, model, replicate, taxon, condition, or other metadata that can become columns.
---

# Consolidate CSV Outputs

## Workflow

1. Inspect the user-specified CSV files, directories, and repository status.
   - Use `rg --files -g '*.csv' <path>` or `find` when needed.
   - Read representative headers, dimensions, and a few rows with structured tools (`python`, `R`, `csvkit`, or existing project utilities).
   - Record current `git status --short` before editing. Do not stage or revert unrelated user changes.

2. Identify candidate consolidation groups.
   - Merge files only when they share the same observation grain and column meanings, or when schemas differ only by metadata that can be represented as explicit columns.
   - Treat "same analysis with different parameters" as a strong merge candidate. Put parameter values, thresholds, methods, sample sets, taxa, regions, or model names in columns instead of filenames.
   - Do not merge tables with different units, denominators, statistical populations, row meanings, or summary levels unless the distinction is made explicit and the resulting table remains analytically sound.
   - Preserve legacy CSVs when downstream code still depends on them, unless the user explicitly wants removal.

3. Find the producing scripts before manually rewriting outputs.
   - Search for output filenames, parent directories, and CSV writer calls: `to_csv`, `write.csv`, `write_csv`, `fwrite`, `csv.writer`, `write.table`, `readr::write_*`.
   - Prefer deriving metadata columns from loop variables or config objects already used by the script. Parse filenames only when the generating code has no better source of truth.
   - Keep the patch close to the existing style. Avoid large refactors unless needed for correct consolidated output.

4. Modify the script to emit consolidated CSVs.
   - Build a list/data frame of per-parameter outputs, add metadata columns at creation time, then concatenate/bind once.
   - Use stable column order: metadata columns first when they identify the run, followed by original data columns.
   - Write one consolidated CSV per coherent group. Use descriptive names such as `all_<analysis>.csv`, `<analysis>_by_parameter.csv`, or the repo's naming convention.
   - Keep deterministic row order by sorting on metadata columns plus existing key columns when that does not alter semantic order.

5. Rerun the producer and verify value preservation.
   - Snapshot the original CSVs before editing or before rerunning destructive outputs, preferably under a temporary work directory outside version control.
   - After rerun, compare original rows against the consolidated output while ignoring only the newly added metadata columns.
   - Use `scripts/compare_csv_consolidation.py` when helpful:

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --combined results/all_thresholds.csv \
  --inputs /tmp/original-results/threshold_*.csv \
  --ignore-columns threshold source_csv
```

   - If each original file maps to a metadata value, prefer a manifest so the check also validates assignment:

```json
{
  "comparisons": [
    {
      "combined": "results/all_thresholds.csv",
      "ignore_columns": ["threshold"],
      "inputs": [
        {"path": "/tmp/original-results/threshold_0.01.csv", "filters": {"threshold": "0.01"}},
        {"path": "/tmp/original-results/threshold_0.05.csv", "filters": {"threshold": "0.05"}}
      ]
    }
  ]
}
```

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --manifest /tmp/consolidation-check.json
```

6. Commit only the intended changes.
   - Run the relevant tests or scripts used to regenerate the CSVs.
   - Review `git diff` and `git status --short`.
   - Stage only modified scripts and intended output CSVs. Do not stage unrelated dirty files.
   - Commit with a concise message such as `Consolidate CSV analysis outputs`.

## Reporting

In the final response, state:

- which CSV groups were consolidated and which were left separate;
- the new consolidated CSV paths;
- the verification command(s) and result;
- the commit hash, or why no commit was made.
