---
name: bmc-plant-biology-submission-check
description: Deprecated journal-specific submission checker retained for compatibility. Use only when this legacy skill is explicitly requested or maintained, not for routine submission preparation.
---

# BMC Plant Biology submission check

## Deprecated (2026-09-06)

Retained for compatibility with existing manifests and explicit legacy invocations. Do not select this skill automatically for new submission-check requests. No replacement submission-check skill is designated. For a new submission review, inspect the current official journal requirements directly; use a manuscript-writing or document-editing skill only for its own scope.

The workflow below applies only to explicitly requested legacy use or maintenance. Bundled journal rules remain reference material and require runtime verification against official sources. Existing scripts, manifests, paths and installation links are preserved; deprecation does not certify current journal compliance.

Use Research Article only as the leading candidate when the article type has not been confirmed.

## Journal-specific checks

Apply the runtime-verified rules in `references/rules.json`, including:

- title-page information and a structured abstract with Background, Results, and Conclusions;
- keyword limits and the required main-text section structure;
- every Declarations subheading, while keeping heading presence, statement presence, and author confirmation as separate checks;
- a Data Availability statement that resolves supporting data to a repository, persistent link, accession, or explicit access condition;
- repository expectations for RNA-seq and other community-standard data, without treating an Additional file as a substitute for a required repository deposit;
- double spacing, page and line numbers, SI units, and unnecessary page breaks where the supplied file permits inspection;
- main-table numbering and placement, distinguishing a table longer than one page from a genuinely large or excessively wide dataset suited to an Additional file;
- `Additional file N` labels, filename, format, title, description, first manuscript reference, current file-size limits, and current accepted tabular formats;
- figure file-size limits and author-confirmed LLM use, with disclosure location determined from the current rule rather than inferred from prose style.

Generate `declarations-completeness.tsv`, `data-availability-map.tsv`, and `supplementary-map.tsv`. The latter is the mapping among `Additional file N`, the physical filename, format, title, description, contained items, source CSV files, and manuscript reference locations.

## Non-negotiable workflow

1. Locate the editable manuscript, rendered PDF when available, figures, main tables, bibliography, saved CSV files, and any existing supplementary files. Do not infer missing paths.
2. Determine the article type. When it is not explicitly confirmed, record the candidates from `references/rules.json`, keep `manifest.article_type` as `unknown`, and do not claim that article-type-specific checks are complete.
3. Inspect the current official author guidelines and the article-type page at runtime. Use official journal or publisher domains only. Record the page title, exact URL, retrieval timestamp, source status, and a short paraphrase for every applicable rule in `guideline-snapshot.json`.
4. When official pages conflict, set the affected rule's `conflict` field to `true`. Do not resolve the conflict by guessing and do not assign it to the author; report `EDITORIAL OFFICE CONFIRMATION`.
5. Populate `manifest.json` from observed files and explicit author information. Never invent authorship, declarations, accession identifiers, sample sizes, statistics, funding, ethics statements, conflicts of interest, or AI-use disclosures.
6. Run the deterministic audit. Treat layout checks as verifiable only when a rendered document or inspectable rich-text object is available. Visually render or screenshot PDF pages for layout checks; text extraction alone is insufficient. A plain-text source cannot prove margins, pagination, or line numbering.
7. When a supplementary workbook is required, build it only from saved CSV files and an explicit schema. The workbook step must not analyze, join, filter, reorder, select, or alter data. Missing or unsuitable tables must be regenerated upstream.
8. For every exported workbook, reopen it, compare it with the source CSV matrices, and retain the verification JSON. Do not mark the audit complete when a required workbook verification report is missing or failed.
9. Keep formal compliance separate from editorial risk and scientific validity. Do not modify the manuscript unless the user explicitly asks for a separate, meaning-preserving formatted copy.

## Shared implementation

Use the sibling `journal-submission-shared` directory. For the audit, read the common contract, manifest schema and selected journal rules:

- `../journal-submission-shared/references/common-contract.md`
- `../journal-submission-shared/references/manifest-schema.md`
- `references/rules.json`

Resolve the installed directories from the current skill location and run:

```bash
SKILL_DIR="<absolute directory containing this SKILL.md>"
SHARED="$(dirname "$SKILL_DIR")/journal-submission-shared"
RULES="$SKILL_DIR/references/rules.json"

python3 "$SHARED/scripts/journal_submission_check.py" init \
  --rules "$RULES" \
  --output-dir submission-check \
  --project-root .
```

After completing `manifest.json` and the runtime guideline snapshot:

```bash
python3 "$SHARED/scripts/journal_submission_check.py" audit \
  --manifest submission-check/manifest.json \
  --rules "$RULES" \
  --guideline-snapshot submission-check/guideline-snapshot.json \
  --output-dir submission-check/output
```

An exit code of `1` means the reports were generated but formal completion is blocked. Use `--no-fail` only when an interactive workflow needs the reports despite known blockers; never rewrite `INCOMPLETE` as complete.

For a CSV-derived workbook, first read `../journal-submission-shared/references/supplementary-table-guidelines.md`. Skip workbook construction and its verification when no workbook is required.

```bash
python3 "$SHARED/scripts/journal_submission_check.py" build-supplement \
  --schema submission-check/supplement-schema.json \
  --project-root .
```

Add the generated verification JSON to the matching `supplementary_files[].verification_report` field, then rerun the audit.

## Required outputs

Always preserve the machine-readable files and the human-readable reports. At minimum, return:

- `compliance-report.md` and `compliance-report.json`
- `submission-inventory.tsv` and any stage-specific inventory profiles
- `cross-file-consistency-report.md` and `cross-file-consistency-report.json`
- `manuscript-reference-index.tsv`
- `supplementary-map.tsv`
- `guideline-provenance.md`
- `audit-summary.json`

Report formal completion only when `audit-summary.json` contains `formal_format_audit_complete: true`. Explain that this means only that the supplied files passed the verified formal checks; it does not guarantee acceptance or scientific validity.
