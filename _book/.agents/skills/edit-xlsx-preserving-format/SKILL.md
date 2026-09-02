---
name: edit-xlsx-preserving-format
description: Edit an existing standalone `.xlsx` workbook when preserving its current formatting, formulas, layout, charts, validation, and package structure is more important than rebuilding it. Use for targeted file-based Excel corrections or additions. Do not use for new workbooks, CSV analysis, live Microsoft Excel sessions, or legacy and macro-enabled formats.
---

# Edit XLSX While Preserving Format

Make the smallest requested change to an existing `.xlsx` file without rebuilding unaffected workbook content. Keep the source untouched and deliver a separate edited workbook.

Resolve every referenced path relative to this skill folder. Before invoking the audit helper, set `XLSX_EDIT_SKILL_DIR` to the absolute path of the folder containing this `SKILL.md`.

## Route narrowly

- Use this skill only for an existing standalone `.xlsx` file.
- Use the `Spreadsheets` skill for a new workbook or a major redesign where the original package does not need to survive.
- Use `excel-live-control` when the user targets an open or connected Microsoft Excel session.
- Treat `.xls`, `.xlsb`, `.xlsm`, encrypted workbooks, and digitally signed workbooks as unsupported for file-based editing. Ask the user to use live Excel or provide an `.xlsx` copy. Do not convert them silently.
- If `officecli` is unavailable, stop. Do not fall back to artifact-tool, `openpyxl`, LibreOffice, or another full-workbook rewrite path without the user's explicit approval and a stated fidelity risk.

## Establish the preservation baseline

1. Resolve one source workbook and the requested edit. Do not infer among multiple candidates by modification time.
2. Confirm that the workbook is not open in Excel. If it is open, use the live route or ask the user to close it.
3. Inspect the workbook before writing:

```bash
officecli view INPUT.xlsx outline
officecli view INPUT.xlsx issues
python3 "$XLSX_EDIT_SKILL_DIR/scripts/audit_xlsx_structure.py" \
  snapshot INPUT.xlsx --output BEFORE.json
```

4. Inspect the target cells, formulas, styles, merged ranges, tables, charts, validation, conditional formatting, row heights, and column widths that could be affected. Use `officecli get`, `query`, and `help xlsx` instead of guessing paths or properties.
5. Render the affected sheet before editing with `officecli view INPUT.xlsx html`. Use the render as a visual baseline, while recognizing that the target Excel viewer remains authoritative for theme and chart color fidelity.

## Edit a copy locally

Create an output path distinct from the source and copy the package before editing. Never overwrite the source unless the user explicitly requests in-place editing after the preservation checks.

Use targeted `officecli set`, `add`, `remove`, `move`, or `batch` operations on the copied workbook. Apply these constraints:

- Change only the requested cells or objects and their necessary dependents.
- Preserve existing number formats, fonts, fills, borders, alignment, dimensions, merges, freeze panes, print settings, names, tables, charts, validation, conditional formatting, comments, relationships, and sheet order unless the request requires a specific change.
- Do not rebuild a sheet, round-trip the workbook through another library, apply sheet-wide autofit, normalize styles, replace formulas with values, or restyle unaffected ranges.
- Extend an existing pattern by copying its local formula and style conventions. Do not introduce a new workbook-wide visual convention for a local edit.
- Run one mutation at a time until the target and property names are proven. Use bounded batch operations only for repeated edits with the same verified pattern.
- When an operation would touch unsupported or ambiguous workbook features, stop before saving a degraded replacement.

## Verify preservation and correctness

After editing, save through `officecli` and perform all applicable checks:

```bash
officecli validate OUTPUT.xlsx
officecli view OUTPUT.xlsx issues
python3 "$XLSX_EDIT_SKILL_DIR/scripts/audit_xlsx_structure.py" \
  compare BEFORE.json OUTPUT.xlsx
```

The comparison exits with status 1 when structural differences exist. This is a review signal, not automatically a failed edit. Every reported difference must correspond to the requested cells or objects. An unexplained difference is a blocker: revert the output copy or redo the edit more narrowly.

Also:

- Read back every edited value, formula, and relevant property with `officecli get`.
- Check formula errors and spot-check dependent totals when formulas changed.
- Render every affected sheet after editing and compare it with the baseline for clipping, shifted layout, style drift, changed dimensions, broken charts, or altered print layout.
- Verify the ZIP package with `unzip -t OUTPUT.xlsx`.
- When chart or theme fidelity matters, tell the user that the final visual check must occur in their target Excel version.

Deliver only after the requested change is correct and all structural differences are explained. Report the output path, edited ranges or objects, preservation checks, expected structural differences, and any feature that could not be verified.

## Structural audit helper

`scripts/audit_xlsx_structure.py` uses only the Python standard library. It records workbook-level and sheet-level structure while excluding ordinary cell values, so a value-only edit inside the used range should normally compare cleanly. It does include formulas, style assignments, dimensions, merges, row and column properties, validation, conditional formatting, hyperlinks, print and view settings, relationships, package parts, and hashes of style, theme, chart, drawing, table, pivot, comment, image, embedding, connection, and external-link parts.

The audit detects structural drift but cannot prove visual equivalence or formula correctness. Do not treat a clean comparison as a substitute for read-back and visual inspection.
