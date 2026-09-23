---
name: consolidate-csv-outputs
description: Combine compatible saved CSVs with source metadata, or change their producer when future consolidated output is requested.
---

# Consolidate CSV Outputs

## Select the requested result

| Request | Scope |
| --- | --- |
| Combine saved CSV files once | Write a new combined file from the selected inputs. Preserve originals. |
| Change future pipeline output | Read [producer changes](references/producer-output.md) before editing or regenerating outputs. |
| Inspect compatibility | Return findings without writing files or running the analysis. |

Combining existing files alone does not authorize producer edits, analysis reruns, deletion of legacy files or changes to downstream consumers. Resolve only ambiguities that affect those actions; continue independent inspection.

## Preserve values and meaning

Inspect headers, representative rows and the observation grain of the supplied files. Merge only tables with compatible units, denominators, populations and column meanings. Keep incompatible groups separate. Obtain condition metadata from data or configuration; use filenames only when their meaning is unambiguous. Reading a producer to resolve meaning does not authorize executing it.

Attach verified source or condition columns and concatenate rows into one CSV per coherent group. Preserve cell values, leading-zero identifiers and duplicate multiplicities; do not aggregate, deduplicate or normalize. Put identifying metadata before original columns, use deterministic row order without changing semantic order, and choose a new output path consistent with the project convention.

## Completion

Verify column meanings and order, total rows, the complete original row multiset, coverage of all output rows and each source-to-metadata assignment. Aggregate equality alone does not establish correct metadata assignment. For the bundled exact-string comparison helper and manifest examples, read [value verification](references/value-verification.md).

Finish the selected mode through verification and repair within the authorized scope. A one-time merge needs input/output comparison, not producer execution. Follow the project's commit policy for intended changes only. Report output paths, separate groups, verification limits and any commit; distinguish a saved artifact from a change to future runs.
