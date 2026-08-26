---
name: new-phytologist-submission-check
description: Use when auditing or preparing a New Phytologist manuscript, title page, display-item budget, Summary, references, figures, tables, or Supporting Information against the current official submission requirements, without changing scientific conclusions.
---

# New Phytologist submission check

Use Full Paper only as the leading candidate when the article type has not been confirmed. Keep article-type-dependent outcomes unverified until the author or current submission context establishes the type.

## Journal-specific checks

Apply the runtime-verified rules in `references/rules.json`, including:

- manuscript order from Summary through References;
- Summary length, four-bullet structure, absence of citations, and manual confirmation that the bullets cover rationale, approach, principal results, and conclusion;
- title length and alphabetical keyword count;
- Full Paper word, display-item, and Discussion budgets as `SHOULD` or advisory constraints rather than automatic rejection rules;
- title-page counts for the four main sections, figures, colour figures, tables, and Supporting Information;
- complete, ordered Supporting Information references and no unresolved or unreferenced files;
- separate editorial-risk findings for journal fit, breadth, novelty, central claims relegated to supplements, and transcriptome or microarray studies lacking sufficiently detailed functional support.

Generate `word-display-budget.tsv`. Keep editorial-risk findings in the compliance report and do not convert them into formal `FAIL` findings unless the current official guideline explicitly makes the item mandatory.

## Non-negotiable workflow

1. Locate the editable manuscript, rendered PDF when available, figures, main tables, bibliography, saved CSV files, and any existing supplementary files. Do not infer missing paths.
2. Determine the article type. When it is not explicitly confirmed, record the candidates from `references/rules.json`, keep `manifest.article_type` as `unknown`, and do not claim that article-type-specific checks are complete.
3. Inspect the current official author guidelines and the article-type page at runtime. Use official journal or publisher domains only. Record the page title, exact URL, retrieval timestamp, source status, and a short paraphrase for every applicable rule in `guideline-snapshot.json`.
4. When official pages conflict, set the affected rule's `conflict` field to `true`. Do not resolve the conflict by guessing and do not assign it to the author; report `EDITORIAL OFFICE CONFIRMATION`.
5. Populate `manifest.json` from observed files and explicit author information. Never invent authorship, declarations, accession identifiers, sample sizes, statistics, funding, ethics statements, conflicts of interest, or AI-use disclosures.
6. Run the deterministic audit. Treat layout checks as verifiable only when a rendered document or inspectable rich-text object is available. Visually render or screenshot PDF pages for layout checks; text extraction alone is insufficient. A plain-text source cannot prove margins, pagination, or line numbering.
7. Build a supplementary workbook only from saved CSV files and an explicit schema. The workbook step must not analyze, join, filter, reorder, select, or alter data. Missing or unsuitable tables must be regenerated upstream.
8. Reopen the exported workbook, compare it with the source CSV matrices, and retain the verification JSON. Do not mark the audit complete when a required workbook verification report is missing or failed.
9. Keep formal compliance separate from editorial risk and scientific validity. Do not modify the manuscript unless the user explicitly asks for a separate, meaning-preserving formatted copy.

## Shared implementation

Use the sibling `journal-submission-shared` directory. Read these files before running the workflow:

- `../journal-submission-shared/references/common-contract.md`
- `../journal-submission-shared/references/supplementary-table-guidelines.md`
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

For a CSV-derived workbook:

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
