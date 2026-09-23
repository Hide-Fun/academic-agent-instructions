---
name: organize-project-artifacts
description: 研究プロジェクトの成果物・中間ファイル・重複出力を整理するときに使う。再現に必要な入力・コード・設定と役割不明のファイルを保護する。
---

# Organize Project Artifacts

Make canonical outputs, provenance and producers traceable within the requested cleanup area. Preserve raw data, analysis inputs, code, configuration, metadata and any file whose role is uncertain.

## Establish what can change

Inspect repository status and relevant differences, then inventory the requested area using filenames, manifests and producer/consumer references. Separate canonical deliverables, intermediates, previews, redundant outputs and reproducibility records. Protect unrelated changes and active work. An ambiguous existing change or uncertain file is a candidate to report, not to remove. Never use destructive history/worktree resets.

## Consolidate or remove

- Merge only outputs with compatible observation grain, units, denominators, schema meaning and interpretation. Preserve original values and explicit source/condition metadata. Use structured parsers; `consolidate-csv-outputs` supplies the CSV workflow when needed.
- A request to combine existing outputs does not itself authorize producer edits or analysis reruns. Change producers only when future organized output is part of the requested scope; preserve analytical logic and downstream contracts.
- Remove a redundant output, stale preview, intermediate or obsolete temporary script only when deletion is authorized and references establish that it is unnecessary for current use or reproduction. Keep uncertain candidates and information-losing consolidations intact.
- Follow project output conventions. Keep comparison snapshots outside version control and do not overwrite unrelated artifacts.

## Verify and finish

Check affected references and compare consolidated values, schemas, row multiplicities and provenance to their sources. Investigate unexpected binary changes, deletions or large rewrites. Use only checks needed for the selected cleanup and repair problems caused by it.

Follow the project's commit policy, staging only intended changes in coherent units. Finish once the requested groups are handled and verified; do not begin another whole-repository discovery cycle. Report canonical outputs, removals and reasons, deferred candidates, validation limits, commits and remaining repository changes.
