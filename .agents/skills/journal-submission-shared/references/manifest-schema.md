# Manifest field guide

`manifest.json` is an evidence manifest, not a place for the skill to complete missing scientific or authorship information.

## Top-level fields

- `journal`: exact journal name selected by the rule pack.
- `article_type`: confirmed article type, or `unknown` while unresolved.
- `article_type_candidates`: non-binding candidates shown to the author.
- `submission_stage`: `initial`, `revision`, or `final`.
- `project_root`: base directory used to resolve relative paths.
- `authors`, `affiliations`, `reviewers`, `repositories`: use empty arrays when no information was supplied. Do not insert placeholder objects that could be mistaken for evidence.
- `scientific_names`: names that should be checked for typographic italics.
- `focal_plant_names`: complete scientific names eligible for journal-specific keyword checks.

## Manuscript object

- `source`: editable QMD, DOCX, TeX, Markdown, or other supported source.
- `rendered_pdf`: PDF used for page, spacing, margin, and visual-layout evidence.
- `delivery_role`: `SUBMIT`, `PROVENANCE_ONLY`, `INTERMEDIATE`, or `ARCHIVE`.
- `stages`: stages in which this artifact belongs to the package.
- `title`, `running_title`, `keywords`: explicit metadata when source parsing cannot establish them reliably.
- `title_page_fields`: author-confirmed or directly observed title-page quantities and identities. Counts must not be inferred when the counting convention is unresolved.
- `portal_fields`: required submission-system values that are not files.

## Figure and main-table entries

Each entry can contain:

- `label`, `filename`, `format`, `caption`, `description`
- `delivery_role`, `stages`
- `requires_text_reference`: whether the manuscript must cite the entry
- table-specific evidence such as `editable_object`, `caption_position`, or `page_extent`
- figure-specific `alt_text`, size, or colour status when required

An embedded editable table may omit `filename`; record that fact rather than fabricating a file.

## Supplementary file entries

A supplementary file is a submission unit. Keep it separate from the logical items contained within it.

```json
{
  "journal_label": "Online Resource 1",
  "filename": "ESM_1.xlsx",
  "format": "xlsx",
  "content_type": "tabular",
  "title": "Sample metadata and measurements",
  "description": "Definitions and processed values used in the manuscript.",
  "delivery_role": "SUBMIT",
  "stages": ["initial", "revision", "final"],
  "verification_report": "ESM_1.xlsx.verification.json",
  "contained_items": [
    {
      "item_label": "Table S1",
      "sheet_name": "Sample_metadata",
      "source_csv": "table_s1.csv",
      "schema_file": "supplement-schema.json",
      "csv_delivery_role": "PROVENANCE_ONLY",
      "caption": "Sample metadata.",
      "requires_text_reference": false
    }
  ]
}
```

For `Online Resource N` and `Additional file N`, the physical file is normally the manuscript-level cited object; internal table labels are not assumed to require separate citation. For journals that cite `Table S1` directly, set the contained item's `requires_text_reference` to `true`.

## Repository entries

Record repository name, data type, accession or persistent identifier, URL, status, and the claim or file it supports. A planned deposit without an accession is not a completed deposit.

## Declarations and confirmations

Use `author_confirmations` and `ai_use` only for explicit author decisions. Values should remain `unknown` until confirmed. Presence of a heading and truth of the declaration are different questions.

## Delivery roles

- `SUBMIT`: upload or enter in the active submission stage.
- `PROVENANCE_ONLY`: retain for reproducibility and audit but do not upload by default.
- `INTERMEDIATE`: transient build input or output.
- `ARCHIVE`: retained record not used for the current package.
