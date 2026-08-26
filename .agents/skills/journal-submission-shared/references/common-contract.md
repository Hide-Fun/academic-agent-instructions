# Common execution contract

## Scope

Audit manuscript and submission files against the current official journal requirements. Build supplementary workbooks only from saved CSV files. Do not change scientific conclusions or invent missing information.

## Status model

Every finding must include:

- `status`: `PASS`, `FAIL`, `AUTHOR CONFIRMATION`, `EDITORIAL OFFICE CONFIRMATION`, `UNVERIFIED`, or `NOT APPLICABLE`
- `rule_strength`: `MUST`, `SHOULD`, `ADVISORY`, or `EDITORIAL_RISK`
- `verification_state`: `VERIFIED`, `PARTIALLY_VERIFIED`, or `BLOCKED`
- `confirmation_owner`: `AUTHOR`, `EDITORIAL_OFFICE`, or `NONE`

Use `FAIL` only for a verified violation of a `MUST` rule. A deviation from a recommendation is reported as `AUTHOR CONFIRMATION` or an advisory note, not as a hard failure.

## Required workflow

1. Identify or propose the article type. Do not silently fix an unspecified article type.
2. Read the official journal and article-type guidelines at runtime.
3. Record source URL, page title, retrieval timestamp with timezone, section heading, paraphrased rule, and whether the rule is mandatory or advisory.
4. If official pages conflict, do not guess. Mark `EDITORIAL OFFICE CONFIRMATION`.
5. Create or update `guideline-snapshot.json` using the shared schema.
6. Inspect editable source files and, when layout must be checked, inspect a rendered PDF.
7. Run the deterministic audit script.
8. Review all `UNVERIFIED` and confirmation findings manually.
9. Do not report completion while a `MUST` rule is `UNVERIFIED`, `BLOCKED`, or `FAIL`.

## Evidence rules

- Section order and text content: editable source structure or extracted text.
- Italics, editable table objects, and line numbering: rich-text object inspection.
- Margins and spacing: inspectable DOCX/ODT section and paragraph settings and, when the rendered result matters, rendered pages inspected visually. PDF text extraction alone is insufficient.
- Page count and visual layout: rendered pages inspected directly.
- File references and numbering: cross-file inspection.
- Declarations and AI use: author attestation plus manuscript text.
- Journal rules: official source snapshot.

Never convert missing evidence into `PASS`.

## Supplementary table rules

Read `supplementary-table-guidelines.md` before building or validating a workbook.

## No automatic manuscript editing

Do not edit the manuscript unless the user explicitly requests it. When requested, write a separate copy and restrict changes to meaning-preserving formatting. Report every edit.
