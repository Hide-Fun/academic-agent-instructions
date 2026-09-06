---
name: consolidate-csv-outputs
description: Consolidate user-specified compatible CSV outputs while preserving original values and explicit parameter or condition metadata. Use for combining saved CSV files once, or for changing their producing scripts when the user requests future consolidated output. A request to combine existing files alone does not authorize producer edits or analysis reruns.
---

# Consolidate CSV Outputs

## Choose the requested scope

Use the user's request to select one mode without adding a routine confirmation step:

| Request | Work to perform |
| --- | --- |
| Combine specified saved CSV files or outputs once | Read those files and write a new consolidated CSV. Keep the original files, producing scripts, and analysis results intact. |
| Change a pipeline or script so future runs produce consolidated outputs | Find and edit the producer, then run the requested or necessary bounded regeneration and verify its output. |
| Inspect compatibility or propose a consolidation | Return the findings or proposal without writing CSVs, editing producers, or rerunning analyses. |

A plain request to combine existing outputs uses the first mode. Do not infer permission to edit producers, rerun analyses, remove legacy files, or change downstream consumers from the word "consolidate". If the scope is genuinely ambiguous and affects those actions, resolve only that ambiguity; continue independent inspection.

## Inspect and define compatible groups

1. Inspect the user-specified CSV files, directories, and repository status.
   - Use `rg --files -g '*.csv' <path>` or `find` when needed.
   - Read headers, dimensions, and representative rows with structured tools such as Python, R, or existing project utilities.
   - Record current `git status --short` when working in a repository. Preserve unrelated user changes.
2. Merge files only when they share the same observation grain and column meanings, or when their differences can be represented as explicit metadata columns.
   - Same-analysis outputs with different parameters can often share a table. Record thresholds, methods, sample sets, taxa, regions, model names, or other conditions in columns.
   - Check units, denominators, statistical populations, row meanings, and summary levels. Keep incompatible tables separate unless their distinctions are explicit and the resulting table remains analytically sound.
   - Establish metadata from the supplied data or configuration. Read the producer only if needed to resolve meaning; reading it does not authorize editing or execution. Parse filenames only when their mapping is unambiguous and no better source is available.
   - Preserve original values and duplicate-row multiplicities. Do not silently aggregate, deduplicate, normalize, or coerce identifiers such as leading-zero codes.

## Combine saved files once

- Read the selected inputs, attach the verified metadata columns, and concatenate compatible rows into one CSV per coherent group.
- Choose a new output path distinct from every input. Preserve originals; do not overwrite another existing artifact without authorization.
- Use stable column order: identifying metadata followed by original data columns. Keep deterministic row order, sorting only when it does not alter semantic order.
- Use the repository's naming convention or a descriptive name such as `<analysis>_by_parameter.csv`.
- Proceed to value verification below. Do not search for or modify every producer, and do not rerun the source analysis to create a one-time combined file.

## Change future producer output

Use this section only when producer changes are part of the request.

1. Locate output filenames, directories, and writer calls such as `to_csv`, `write.csv`, `write_csv`, `fwrite`, `csv.writer`, or `readr::write_*`.
2. Keep the patch close to the existing style. Derive metadata from loop variables or configuration already used by the producer. Add metadata as each result is created, collect results, and concatenate or bind once per coherent group.
3. Retain legacy CSVs when downstream code depends on them, unless their removal is explicitly requested. Do not expand the task to unrelated consumers or broad refactors.
4. Snapshot original outputs before a regeneration that could replace them, using the project's approved temporary area outside version control. Regenerate only the requested outputs or the minimum outputs needed to validate the producer change, within authorized resource limits.
5. Apply the same value verification used for saved-file consolidation. If regenerated values differ because inputs, randomness, or analysis settings changed, report the discrepancy; do not claim preservation or alter results to force a match.

## Verify values and metadata

Compare original rows against the consolidated output after removing only the newly added metadata columns. Validate column meanings and order, total row counts, duplicate multiplicities, and each source-to-metadata assignment. Every consolidated row must belong to a declared source or condition.

Use `scripts/compare_csv_consolidation.py` for exact CSV-string comparison when helpful. The aggregate comparison verifies the complete row multiset:

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --combined results/all_thresholds.csv \
  --inputs saved-results/threshold_0.01.csv saved-results/threshold_0.05.csv \
  --ignore-columns threshold
```

When metadata identifies each input, also use a manifest to verify its assignment:

```json
{
  "comparisons": [
    {
      "combined": "results/all_thresholds.csv",
      "ignore_columns": ["threshold"],
      "inputs": [
        {"path": "saved-results/threshold_0.01.csv", "filters": {"threshold": "0.01"}},
        {"path": "saved-results/threshold_0.05.csv", "filters": {"threshold": "0.05"}}
      ]
    }
  ]
}
```

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --manifest consolidation-check.json
```

Aggregate equality alone cannot prove metadata assignment, and filtered comparisons alone do not rule out rows outside all declared filters. Check both coverage and assignment before reporting that values are preserved. The helper compares exact cell strings and does not decide whether units, grain, or denominators are compatible.

## Finish and report

Run checks appropriate to the selected mode. A one-time merge needs input/output comparison; it does not require producer execution. In a Git repository, review `git diff` and `git status --short`, and follow the project's commit policy for only the intended outputs and any explicitly requested script changes.

Report the selected mode, consolidated and separate groups, new CSV paths, verification results and limits, and commit hash when applicable. Do not imply that a one-time artifact changes future pipeline runs.

## Scope examples

- "Combine these three saved threshold CSVs into one table": create a new combined file, preserve each source and its condition, and verify rows without editing or rerunning the producer.
- "Update this script so each run writes one CSV with a threshold column": edit the producer and validate its bounded regenerated output, retaining legacy files if still required.
- "Could these CSVs be combined?": inspect and explain compatibility without writing outputs.
