---
name: organize-project-artifacts
description: Organize project analysis outputs, generated artifacts, intermediate files, duplicate or parameter-sweep results, preview files, and temporary scripts into a clear canonical state. Use when a user asks Codex to clean up a project so final deliverables, reproducible inputs, scripts, configs, and metadata remain clear while redundant outputs and safe-to-remove intermediates are consolidated, deleted, committed, and reported.
---

# Organize Project Artifacts

## Core Rule

Preserve reproducibility first. Do not delete raw data, input files, analysis code, configuration, metadata, or any file whose role is uncertain. Treat uncertain files as candidates to report, not files to remove.

Never use destructive history or worktree reset commands such as `git reset --hard` or `git checkout --`. Do not revert, overwrite, stage, or commit unrelated user changes.

## Workflow

Repeat this cycle until there are no clear cleanup candidates left.

1. Inspect the current repository state.
   - Run `git status --short` and `git diff --stat` before changing files.
   - Use `git diff` as needed to understand existing modifications.
   - If uncommitted changes already exist, identify whether they are relevant. Work around unrelated changes and never roll them back.
   - If a deletion or overwrite would touch an ambiguous existing change, stop and report it as a candidate instead.

2. Inventory the project files.
   - Prefer `rg --files`, `find`, and project manifests over ad hoc browsing.
   - Classify files into:
     - final deliverables or canonical outputs;
     - intermediate files;
     - same-analysis outputs differing only by parameters, thresholds, samples, conditions, models, or other metadata;
     - preview, render-check, or generation-verification files;
     - obsolete temporary scripts;
     - scripts, configuration, input data, metadata, and documentation needed for reproducibility.
   - Search filenames, output directories, and producer scripts to understand how artifacts were generated before deleting or consolidating them.

3. Consolidate results when it is analytically safe.
   - Merge only outputs with the same observation grain, units, denominators, schema meaning, and analytical interpretation.
   - For parameter or condition variants, create one organized output with explicit metadata columns such as source file, parameter, threshold, condition, sample set, model, taxon, or run label.
   - Preserve enough provenance to trace every row or section back to the original file and condition.
   - Use structured parsers for CSV, TSV, JSON, Excel, Parquet, or other tabular formats instead of fragile text manipulation when practical.
   - If consolidation may lose information or change the meaning of the result, do not delete the originals. Report the files as ambiguous candidates.

4. Remove only clearly unnecessary files.
   - Good deletion candidates include obvious temporary files, stale preview renders, intermediate render artifacts, obsolete duplicated outputs, and one-off scripts that are no longer used and are not needed to reproduce the analysis.
   - Do not delete raw data, primary inputs, code or configs needed to regenerate outputs, provenance manifests, notebooks or scripts that document the analysis, or files referenced by current documentation or scripts.
   - Before removing generated files, check whether build scripts, reports, notebooks, or downstream steps still reference them.

5. Verify after each cleanup group.
   - Run `git status --short` and `git diff --stat`.
   - Use `git diff`, file previews, checksums, row counts, schema checks, or project-specific tests when needed.
   - Inspect unexpected binary diffs, deletions, or large output rewrites before proceeding.
   - Confirm that consolidated files preserve the original values except for intentional metadata columns, sorting, or documented format changes.

6. Commit one coherent cleanup at a time.
   - Stage only intended changes.
   - Keep each commit focused on one cleanup theme, such as consolidating one output family or removing one class of render artifacts.
   - Use specific commit messages, for example `Organize redundant analysis outputs`, `Remove intermediate render artifacts`, or `Consolidate parameter sweep results`.
   - After committing, return to repository-state inspection before looking for the next cleanup group.

## Judgment Guidelines

- Prefer leaving a questionable file in place with a clear note over deleting it.
- Prefer modifying producer scripts to emit canonical organized outputs when the script is small and the change is local. Avoid broad refactors or changes to analysis logic.
- Do not transform scientific or analytical meaning during cleanup. Reformatting, adding provenance columns, and combining equivalent outputs are acceptable; recalculating results with changed methods is not.
- Keep temporary comparison snapshots outside version control when possible.
- If the repository has a documented outputs directory, naming convention, or reproducibility workflow, follow it instead of inventing a new structure.

## Final Report

Report concisely:

- cleanup summary;
- created or updated consolidated files;
- deleted files and the reason for each deletion or group of deletions;
- files left in place that may still be cleanup candidates, with reasons for deferral;
- commits created, including hashes when available;
- final `git status --short` state.
