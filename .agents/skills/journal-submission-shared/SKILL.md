---
name: journal-submission-shared
description: Deprecated shared engine for legacy journal submission checks. Use only for explicitly requested legacy CLI work or maintenance.
---

# Journal submission shared engine

## Deprecated (2026-09-06)

Retained for compatibility with existing manifests and explicit legacy invocations. Do not select this skill automatically for new submission-check requests. No replacement submission-check skill is designated. For a new submission review, inspect the current official journal requirements directly; use a manuscript-writing or document-editing skill only for its own scope.

The workflow below applies only to explicitly requested legacy use or maintenance. Bundled journal rules remain reference material and require runtime verification against official sources. Existing scripts, manifests, paths and installation links are preserved; deprecation does not certify current journal compliance.

This support skill is not a generic scientific-writing or peer-review workflow. It provides deterministic checks used by the four journal-specific skills.

## Boundaries

- Never treat the bundled `rules.json` files as current without a runtime official-source snapshot.
- Never invent declarations, author details, accessions, sample sizes, statistics, or article types.
- Never edit the manuscript unless the user explicitly requests a separate, meaning-preserving formatted copy.
- Build supplementary workbooks only by rereading saved CSV files and their sidecar schema.

## Required references

Read before use:

1. `references/common-contract.md`
2. `references/supplementary-table-guidelines.md` when a workbook is involved
3. `references/report-schema.md`
4. `references/manifest-schema.md`
5. the selected journal skill's `references/rules.json`

## CLI

```bash
python3 .agents/skills/journal-submission-shared/scripts/journal_submission_check.py --help
```

The important commands are `init`, `snapshot-template`, `audit`, `build-supplement`, `validate-supplement`, and `doctor`.

`audit` must return a non-zero exit status while a verified `MUST` rule fails, a `MUST` rule remains unverified, a required file or reference is unresolved, or a required supplementary round-trip report does not pass.
