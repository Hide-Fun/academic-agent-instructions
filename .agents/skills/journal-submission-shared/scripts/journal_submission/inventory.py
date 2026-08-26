from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from .models import (
    CrossFileIssue,
    InventoryRow,
    ManuscriptDocument,
    SupplementMapRow,
)
from .util import boolish, extension, natural_key, normalize_space, relative_display, resolve_path

REFERENCE_PATTERNS = [
    re.compile(r"\bOnline\s+Resource\s+\d+\b", re.IGNORECASE),
    re.compile(r"\bAdditional\s+file\s+\d+\b", re.IGNORECASE),
    re.compile(
        r"\b(?:Supporting\s+Information\s+|Supplementary\s+)?"
        r"(?:Table|Fig(?:ure)?\.?|Appendix|Methods?|Notes?|Dataset|Video)\s+S\d+[A-Za-z]?\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b(?:Table|Fig(?:ure)?\.?)\s+\d+[A-Za-z]?\b", re.IGNORECASE),
]

LIST_REFERENCE_PATTERN = re.compile(
    r"\b(?P<kind>Figs?\.?|Figures?|Tables?|Supplementary\s+(?:Figs?\.?|Figures?|Tables?))\s+"
    r"(?P<items>S?\d+[A-Za-z]?(?:\s*(?:,|and|&|–|—|-)\s*S?\d+[A-Za-z]?)+)",
    re.IGNORECASE,
)

LABEL_NUMBER_PATTERN = re.compile(
    r"^(?P<family>Figure|Table|Online Resource|Additional file|Appendix|Method|Methods|Note|Notes|Dataset|Video)\s+"
    r"(?P<prefix>S?)(?P<number>\d+)(?P<suffix>[A-Za-z]?)$",
    re.IGNORECASE,
)


def normalize_reference_label(value: str) -> str:
    label = normalize_space(value).strip(".,;:()[]")
    label = re.sub(r"^(?:Supporting\s+Information|Supplementary)\s+", "", label, flags=re.IGNORECASE)
    label = re.sub(r"^Figs?\.?\s+", "Figure ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Figures?\s+", "Figure ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Tables?\s+", "Table ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Methods?\s+", "Methods ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Notes?\s+", "Notes ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Additional\s+File\s+", "Additional file ", label, flags=re.IGNORECASE)
    label = re.sub(r"^Online\s+resource\s+", "Online Resource ", label, flags=re.IGNORECASE)
    match = LABEL_NUMBER_PATTERN.match(label)
    if not match:
        return label
    family = match.group("family").casefold()
    canonical = {
        "figure": "Figure",
        "table": "Table",
        "online resource": "Online Resource",
        "additional file": "Additional file",
        "appendix": "Appendix",
        "method": "Methods",
        "methods": "Methods",
        "note": "Notes",
        "notes": "Notes",
        "dataset": "Dataset",
        "video": "Video",
    }[family]
    return f"{canonical} {match.group('prefix').upper()}{int(match.group('number'))}{match.group('suffix')}"


def _expand_list_reference(kind: str, items: str) -> list[str]:
    supplementary = kind.casefold().startswith("supplementary")
    family = "Figure" if "fig" in kind.casefold() else "Table"
    tokens = re.findall(r"S?\d+[A-Za-z]?", items, re.IGNORECASE)
    if not tokens:
        return []
    output: list[str] = []
    separators = re.findall(r",|\band\b|&|–|—|-", items, re.IGNORECASE)
    if len(tokens) == 2 and separators and separators[0] in {"-", "–", "—"}:
        left = re.match(r"(S?)(\d+)([A-Za-z]?)", tokens[0], re.IGNORECASE)
        right = re.match(r"(S?)(\d+)([A-Za-z]?)", tokens[1], re.IGNORECASE)
        if left and right and left.group(3) == right.group(3) == "":
            prefix = "S" if supplementary or left.group(1) or right.group(1) else ""
            start = int(left.group(2))
            end = int(right.group(2))
            if 0 <= end - start <= 100:
                return [f"{family} {prefix}{number}" for number in range(start, end + 1)]
    for token in tokens:
        prefix = "S" if supplementary or token.upper().startswith("S") else ""
        number = token[1:] if token.upper().startswith("S") else token
        output.append(f"{family} {prefix}{number}")
    return output


def extract_manuscript_references(document: ManuscriptDocument) -> list[dict[str, Any]]:
    references: list[dict[str, Any]] = []
    current_heading = "preamble"
    order = 0
    for paragraph in document.paragraphs:
        if paragraph.heading_level is not None:
            current_heading = paragraph.text
            continue
        occupied: list[tuple[int, int]] = []
        for list_match in LIST_REFERENCE_PATTERN.finditer(paragraph.text):
            expanded = _expand_list_reference(list_match.group("kind"), list_match.group("items"))
            for label in expanded:
                references.append(
                    {
                        "label": normalize_reference_label(label),
                        "raw": list_match.group(0),
                        "paragraph_index": paragraph.index,
                        "location": current_heading,
                        "order": order,
                    }
                )
                order += 1
            occupied.append(list_match.span())
        for pattern in REFERENCE_PATTERNS:
            for match in pattern.finditer(paragraph.text):
                if any(start <= match.start() and match.end() <= end for start, end in occupied):
                    continue
                references.append(
                    {
                        "label": normalize_reference_label(match.group(0)),
                        "raw": match.group(0),
                        "paragraph_index": paragraph.index,
                        "location": current_heading,
                        "order": order,
                    }
                )
                order += 1
    return references


def _entry_path(project_root: Path, entry: dict[str, Any], field: str = "filename") -> Path | None:
    value = entry.get(field)
    return resolve_path(project_root, str(value)) if value else None


def _inventory_row(
    project_root: Path,
    *,
    filename: str | None,
    content: str,
    manuscript_label: str,
    delivery_role: str,
    kind: str,
    stages: list[str] | None = None,
    declared_format: str | None = None,
    notes: str = "",
) -> InventoryRow:
    path = resolve_path(project_root, filename) if filename else None
    exists = bool(path and path.exists())
    size = path.stat().st_size if exists and path else None
    display = relative_display(path, project_root) if path else str(filename or "")
    fmt = (declared_format or extension(filename or "") or "embedded").casefold().lstrip(".")
    role = delivery_role if delivery_role in {"SUBMIT", "PROVENANCE_ONLY", "INTERMEDIATE", "ARCHIVE"} else "SUBMIT"
    return InventoryRow(
        filename=display,
        content=content,
        manuscript_label=manuscript_label,
        format=fmt,
        delivery_role=role,
        exists=exists if filename else True,
        size_bytes=size,
        kind=kind,
        stages=stages or ["initial", "revision", "final"],
        notes=notes,
    )


def build_inventory(manifest: dict[str, Any], project_root: Path) -> list[InventoryRow]:
    rows: list[InventoryRow] = []
    manuscript = manifest.get("manuscript", {})
    rows.append(
        _inventory_row(
            project_root,
            filename=manuscript.get("source"),
            content="Editable manuscript source",
            manuscript_label="Manuscript",
            delivery_role=str(manuscript.get("delivery_role", "SUBMIT")),
            kind="manuscript_source",
            stages=list(manuscript.get("stages", ["initial", "revision", "final"])),
        )
    )
    if manuscript.get("rendered_pdf"):
        rows.append(
            _inventory_row(
                project_root,
                filename=manuscript.get("rendered_pdf"),
                content="Rendered manuscript for layout inspection or initial submission",
                manuscript_label="Rendered manuscript",
                delivery_role=str(manuscript.get("rendered_pdf_delivery_role", "PROVENANCE_ONLY")),
                kind="rendered_manuscript",
                stages=list(manuscript.get("rendered_pdf_stages", ["initial"])),
                declared_format="pdf",
            )
        )

    cover = manifest.get("cover_letter", {})
    cover_filename = cover.get("filename")
    if isinstance(cover_filename, str) and cover_filename.strip().casefold() == "unknown":
        cover_filename = None
    if cover_filename or boolish(cover.get("present")) is True:
        rows.append(
            _inventory_row(
                project_root,
                filename=cover_filename,
                content="Cover letter",
                manuscript_label="Cover letter",
                delivery_role=str(cover.get("delivery_role", "SUBMIT")),
                kind="cover_letter",
                stages=list(cover.get("stages", ["initial", "revision"])),
                notes="Portal text" if boolish(cover.get("present")) is True and not cover_filename else "",
            )
        )

    bibliography = manifest.get("bibliography", {})
    if bibliography.get("path"):
        rows.append(
            _inventory_row(
                project_root,
                filename=bibliography.get("path"),
                content="Reference database",
                manuscript_label="References",
                delivery_role=str(bibliography.get("delivery_role", "PROVENANCE_ONLY")),
                kind="bibliography",
                declared_format=bibliography.get("format"),
            )
        )

    for index, figure in enumerate(manifest.get("figures", []), start=1):
        rows.append(
            _inventory_row(
                project_root,
                filename=figure.get("filename"),
                content=str(figure.get("caption") or figure.get("description") or f"Figure {index}"),
                manuscript_label=str(figure.get("label") or f"Figure {index}"),
                delivery_role=str(figure.get("delivery_role", "SUBMIT")),
                kind="figure",
                stages=list(figure.get("stages", ["initial", "revision", "final"])),
                declared_format=figure.get("format"),
            )
        )

    for index, table in enumerate(manifest.get("main_tables", []), start=1):
        rows.append(
            _inventory_row(
                project_root,
                filename=table.get("filename"),
                content=str(table.get("caption") or table.get("description") or f"Table {index}"),
                manuscript_label=str(table.get("label") or f"Table {index}"),
                delivery_role=str(table.get("delivery_role", "SUBMIT")),
                kind="main_table",
                stages=list(table.get("stages", ["initial", "revision", "final"])),
                declared_format=table.get("format"),
                notes="Embedded editable table" if not table.get("filename") else "",
            )
        )

    seen_provenance: set[str] = set()
    for index, supplementary in enumerate(manifest.get("supplementary_files", []), start=1):
        label = str(
            supplementary.get("journal_label")
            or supplementary.get("manuscript_label")
            or f"Supplementary file {index}"
        )
        rows.append(
            _inventory_row(
                project_root,
                filename=supplementary.get("filename"),
                content=str(
                    supplementary.get("title")
                    or supplementary.get("caption")
                    or supplementary.get("description")
                    or label
                ),
                manuscript_label=label,
                delivery_role=str(supplementary.get("delivery_role", "SUBMIT")),
                kind="supplementary_file",
                stages=list(supplementary.get("stages", ["initial", "revision", "final"])),
                declared_format=supplementary.get("format"),
            )
        )
        file_verification = supplementary.get("verification_report")
        if file_verification and str(file_verification) not in seen_provenance:
            seen_provenance.add(str(file_verification))
            rows.append(
                _inventory_row(
                    project_root,
                    filename=str(file_verification),
                    content=f"Round-trip verification for {label}",
                    manuscript_label=label,
                    delivery_role="PROVENANCE_ONLY",
                    kind="supplement_verification",
                    stages=[],
                    declared_format="json",
                )
            )
        for item in supplementary.get("contained_items", []):
            csv_path = item.get("source_csv")
            if csv_path and str(csv_path) not in seen_provenance:
                seen_provenance.add(str(csv_path))
                rows.append(
                    _inventory_row(
                        project_root,
                        filename=str(csv_path),
                        content=str(item.get("title") or item.get("caption") or item.get("item_label") or "Source CSV"),
                        manuscript_label=str(item.get("item_label") or "Source CSV"),
                        delivery_role=str(item.get("csv_delivery_role", "PROVENANCE_ONLY")),
                        kind="source_csv",
                        stages=list(item.get("csv_stages", [])),
                        declared_format="csv",
                    )
                )
            schema_path = item.get("schema_file")
            if schema_path and str(schema_path) not in seen_provenance:
                seen_provenance.add(str(schema_path))
                rows.append(
                    _inventory_row(
                        project_root,
                        filename=str(schema_path),
                        content=f"Column schema for {item.get('item_label') or 'supplementary item'}",
                        manuscript_label=str(item.get("item_label") or "Supplementary schema"),
                        delivery_role="PROVENANCE_ONLY",
                        kind="supplement_schema",
                        stages=[],
                        declared_format=extension(str(schema_path)),
                    )
                )
            verification = item.get("verification_report")
            if verification and str(verification) not in seen_provenance:
                seen_provenance.add(str(verification))
                rows.append(
                    _inventory_row(
                        project_root,
                        filename=str(verification),
                        content=f"Round-trip verification for {item.get('item_label') or 'supplementary item'}",
                        manuscript_label=str(item.get("item_label") or "Supplementary verification"),
                        delivery_role="PROVENANCE_ONLY",
                        kind="supplement_verification",
                        stages=[],
                        declared_format="json",
                    )
                )
    return rows


def build_supplement_map(
    manifest: dict[str, Any], document: ManuscriptDocument
) -> list[SupplementMapRow]:
    references = extract_manuscript_references(document)
    first_by_label: dict[str, dict[str, Any]] = {}
    for reference in references:
        first_by_label.setdefault(reference["label"], reference)

    rows: list[SupplementMapRow] = []
    for supplementary in manifest.get("supplementary_files", []):
        journal_label = normalize_reference_label(
            str(supplementary.get("journal_label") or supplementary.get("manuscript_label") or "")
        )
        contained = supplementary.get("contained_items", []) or [{}]
        for item in contained:
            item_label = normalize_reference_label(str(item.get("item_label") or ""))
            reference = first_by_label.get(item_label) or first_by_label.get(journal_label)
            first_reference = ""
            if reference:
                first_reference = f"{reference['location']} (paragraph {reference['paragraph_index']})"
            rows.append(
                SupplementMapRow(
                    journal_label=journal_label,
                    filename=str(supplementary.get("filename") or ""),
                    format=str(supplementary.get("format") or extension(str(supplementary.get("filename") or ""))),
                    item_label=item_label,
                    sheet_name=str(item.get("sheet_name") or ""),
                    source_csv=str(item.get("source_csv") or ""),
                    caption=str(item.get("caption") or item.get("title") or supplementary.get("caption") or ""),
                    first_reference=first_reference,
                    delivery_role=str(supplementary.get("delivery_role", "SUBMIT")),
                )
            )
    return rows


def _actual_label_records(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for index, figure in enumerate(manifest.get("figures", []), start=1):
        records.append(
            {
                "label": normalize_reference_label(str(figure.get("label") or f"Figure {index}")),
                "filename": str(figure.get("filename") or ""),
                "kind": "figure",
                "requires_text_reference": bool(figure.get("requires_text_reference", True)),
            }
        )
    for index, table in enumerate(manifest.get("main_tables", []), start=1):
        records.append(
            {
                "label": normalize_reference_label(str(table.get("label") or f"Table {index}")),
                "filename": str(table.get("filename") or ""),
                "kind": "main_table",
                "requires_text_reference": bool(table.get("requires_text_reference", True)),
            }
        )
    for index, supplementary in enumerate(manifest.get("supplementary_files", []), start=1):
        file_label = normalize_reference_label(
            str(
                supplementary.get("journal_label")
                or supplementary.get("manuscript_label")
                or f"Supplementary file {index}"
            )
        )
        default_requires = file_label.startswith(("Online Resource ", "Additional file "))
        records.append(
            {
                "label": file_label,
                "filename": str(supplementary.get("filename") or ""),
                "kind": "supplementary_file",
                "requires_text_reference": bool(
                    supplementary.get("requires_text_reference", default_requires)
                ),
            }
        )
        default_item_requires = not file_label.startswith(
            ("Online Resource ", "Additional file ")
        )
        for item in supplementary.get("contained_items", []):
            item_label = normalize_reference_label(str(item.get("item_label") or ""))
            if not item_label:
                continue
            records.append(
                {
                    "label": item_label,
                    "filename": str(supplementary.get("filename") or ""),
                    "kind": "supplementary_item",
                    "requires_text_reference": bool(
                        item.get("requires_text_reference", default_item_requires)
                    ),
                }
            )
    return records


def _issue(
    issue_type: str,
    severity: str,
    reference: str,
    filename: str,
    detail: str,
    location: str = "",
) -> CrossFileIssue:
    return CrossFileIssue(
        issue_type=issue_type,
        severity=severity,
        status="OPEN",
        manuscript_reference=reference,
        filename=filename,
        detail=detail,
        location=location,
    )


def _numbering_issues(records: list[dict[str, Any]]) -> list[CrossFileIssue]:
    families: dict[tuple[str, str], set[int]] = defaultdict(set)
    for record in records:
        match = LABEL_NUMBER_PATTERN.match(record["label"])
        if not match:
            continue
        family = normalize_reference_label(
            f"{match.group('family')} {match.group('prefix')}{match.group('number')}{match.group('suffix')}"
        ).rsplit(" ", 1)[0]
        families[(family, match.group("prefix").upper())].add(int(match.group("number")))
    issues: list[CrossFileIssue] = []
    for (family, prefix), numbers in families.items():
        if not numbers:
            continue
        expected = set(range(1, max(numbers) + 1))
        missing = sorted(expected - numbers)
        if missing:
            labels = [f"{family} {prefix}{number}" for number in missing]
            issues.append(
                _issue(
                    "NUMBERING_GAP",
                    "ERROR",
                    ", ".join(labels),
                    "",
                    f"Numbering gap in {family} {prefix} series: missing {missing}.",
                )
            )
    return issues


def _reference_order_issues(references: list[dict[str, Any]]) -> list[CrossFileIssue]:
    first_occurrence: dict[str, dict[str, Any]] = {}
    for reference in references:
        first_occurrence.setdefault(reference["label"], reference)
    groups: dict[tuple[str, str], list[tuple[int, int, dict[str, Any]]]] = defaultdict(list)
    for label, reference in first_occurrence.items():
        match = LABEL_NUMBER_PATTERN.match(label)
        if not match:
            continue
        family = normalize_reference_label(
            f"{match.group('family')} {match.group('prefix')}{match.group('number')}{match.group('suffix')}"
        ).rsplit(" ", 1)[0]
        groups[(family, match.group("prefix").upper())].append(
            (reference["order"], int(match.group("number")), reference)
        )
    issues: list[CrossFileIssue] = []
    for (family, prefix), values in groups.items():
        ordered = sorted(values)
        observed_numbers = [number for _, number, _ in ordered]
        if observed_numbers != sorted(observed_numbers):
            detail = [
                f"{family} {prefix}{number} at {reference['location']}"
                for _, number, reference in ordered
            ]
            issues.append(
                _issue(
                    "FIRST_REFERENCE_ORDER",
                    "ERROR",
                    "; ".join(detail),
                    "",
                    "Items are not first cited in numeric order.",
                )
            )
    return issues


def _supplement_structure_issues(
    manifest: dict[str, Any], project_root: Path
) -> list[CrossFileIssue]:
    issues: list[CrossFileIssue] = []
    for supplementary in manifest.get("supplementary_files", []):
        filename = str(supplementary.get("filename") or "")
        declared_format = str(supplementary.get("format") or "").casefold().lstrip(".")
        actual_format = extension(filename)
        if declared_format and actual_format and declared_format != actual_format:
            issues.append(
                _issue(
                    "FORMAT_FILENAME_MISMATCH",
                    "ERROR",
                    str(supplementary.get("journal_label") or ""),
                    filename,
                    f"Declared format '{declared_format}' differs from extension '{actual_format}'.",
                )
            )
        seen_sheets: set[str] = set()
        seen_items: set[str] = set()
        for item in supplementary.get("contained_items", []):
            item_label = normalize_reference_label(str(item.get("item_label") or ""))
            sheet_name = str(item.get("sheet_name") or "")
            if item_label and item_label in seen_items:
                issues.append(
                    _issue(
                        "DUPLICATE_INTERNAL_LABEL",
                        "ERROR",
                        item_label,
                        filename,
                        "Duplicate contained-item label in one supplementary file.",
                    )
                )
            seen_items.add(item_label)
            if sheet_name:
                if sheet_name in seen_sheets:
                    issues.append(
                        _issue(
                            "DUPLICATE_SHEET_NAME",
                            "ERROR",
                            item_label,
                            filename,
                            f"Duplicate sheet name '{sheet_name}'.",
                        )
                    )
                seen_sheets.add(sheet_name)
                if len(sheet_name) > 31 or re.search(r"[\\/*?:\[\]]", sheet_name):
                    issues.append(
                        _issue(
                            "INVALID_SHEET_NAME",
                            "ERROR",
                            item_label,
                            filename,
                            f"Invalid Excel sheet name '{sheet_name}'.",
                        )
                    )
            csv_path = resolve_path(project_root, item.get("source_csv"))
            if item.get("source_csv") and (not csv_path or not csv_path.exists()):
                issues.append(
                    _issue(
                        "MISSING_SOURCE_CSV",
                        "ERROR",
                        item_label,
                        str(item.get("source_csv")),
                        "Source CSV for the supplementary item does not exist.",
                    )
                )
    return issues


def _bibliography_issues(
    manifest: dict[str, Any], document: ManuscriptDocument, project_root: Path
) -> list[CrossFileIssue]:
    bibliography = manifest.get("bibliography", {})
    path = resolve_path(project_root, bibliography.get("path"))
    if not path:
        return []
    if not path.exists():
        return [
            _issue(
                "MISSING_BIBLIOGRAPHY_FILE",
                "ERROR",
                "References",
                str(bibliography.get("path") or ""),
                "Declared bibliography file does not exist.",
            )
        ]

    suffix = path.suffix.casefold()
    bibliography_keys: set[str] = set()
    if suffix == ".bib":
        raw = path.read_text(encoding="utf-8", errors="replace")
        bibliography_keys = set(
            re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", raw, re.IGNORECASE)
        )
    elif suffix == ".json":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            entries = data if isinstance(data, list) else data.get("items", [])
            bibliography_keys = {
                str(item.get("id"))
                for item in entries
                if isinstance(item, dict) and item.get("id")
            }
        except (json.JSONDecodeError, AttributeError):
            return [
                _issue(
                    "BIBLIOGRAPHY_PARSE_ERROR",
                    "WARNING",
                    "References",
                    relative_display(path, project_root),
                    "Could not parse the JSON bibliography deterministically.",
                )
            ]
    else:
        return [
            _issue(
                "BIBLIOGRAPHY_AUDIT_UNVERIFIED",
                "WARNING",
                "References",
                relative_display(path, project_root),
                f"Citation-key cross-check is not implemented for '{suffix or 'unknown'}' bibliography files.",
            )
        ]

    citation_keys: set[str] = set()
    if document.format in {"qmd", "md", "rmd", "markdown", "txt"}:
        raw = document.path.read_text(encoding="utf-8")
        citation_keys.update(re.findall(r"(?<![\w@])@([A-Za-z0-9_:./-]+)", raw))
    elif document.format == "tex":
        raw = document.path.read_text(encoding="utf-8")
        for group in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])?\{([^}]*)\}", raw):
            citation_keys.update(key.strip() for key in group.split(",") if key.strip())
    else:
        return [
            _issue(
                "CITATION_KEY_AUDIT_UNVERIFIED",
                "WARNING",
                "References",
                relative_display(path, project_root),
                "DOCX/PDF author-year citations cannot be reliably mapped to bibliography keys by this parser.",
            )
        ]

    issues: list[CrossFileIssue] = []
    missing = sorted(citation_keys - bibliography_keys, key=natural_key)
    uncited = sorted(bibliography_keys - citation_keys, key=natural_key)
    if missing:
        issues.append(
            _issue(
                "CITATION_WITHOUT_REFERENCE",
                "ERROR",
                ", ".join(missing),
                relative_display(path, project_root),
                "Citation keys appear in the manuscript but not in the bibliography.",
            )
        )
    if uncited:
        issues.append(
            _issue(
                "UNCITED_REFERENCE",
                "WARNING",
                ", ".join(uncited),
                relative_display(path, project_root),
                "Bibliography entries are not cited in the manuscript.",
            )
        )
    return issues


def cross_file_consistency(
    manifest: dict[str, Any],
    document: ManuscriptDocument,
    project_root: Path,
) -> tuple[list[CrossFileIssue], list[dict[str, Any]]]:
    references = extract_manuscript_references(document)
    actual_records = _actual_label_records(manifest)
    issues: list[CrossFileIssue] = []

    labels_to_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in actual_records:
        labels_to_records[record["label"]].append(record)
    for label, records in labels_to_records.items():
        if label and len(records) > 1:
            issues.append(
                _issue(
                    "DUPLICATE_LABEL",
                    "ERROR",
                    label,
                    ", ".join(record["filename"] for record in records),
                    f"The same manuscript label resolves to {len(records)} artifacts/items.",
                )
            )

    reference_labels = {reference["label"] for reference in references}
    actual_labels = {record["label"] for record in actual_records if record["label"]}
    first_reference: dict[str, dict[str, Any]] = {}
    for reference in references:
        first_reference.setdefault(reference["label"], reference)

    for label in sorted(reference_labels - actual_labels, key=natural_key):
        reference = first_reference[label]
        issues.append(
            _issue(
                "REFERENCE_WITHOUT_ARTIFACT",
                "ERROR",
                label,
                "",
                f"The manuscript refers to '{label}', but no matching manifest entry exists.",
                f"{reference['location']} paragraph {reference['paragraph_index']}",
            )
        )

    for record in actual_records:
        if record["requires_text_reference"] and record["label"] not in reference_labels:
            issues.append(
                _issue(
                    "UNREFERENCED_ARTIFACT",
                    "ERROR",
                    record["label"],
                    record["filename"],
                    "The manifest entry is not referenced in the manuscript text.",
                )
            )
        if record["filename"]:
            path = resolve_path(project_root, record["filename"])
            if not path or not path.exists():
                issues.append(
                    _issue(
                        "MISSING_FILE",
                        "ERROR",
                        record["label"],
                        record["filename"],
                        "The declared artifact file does not exist.",
                    )
                )

    issues.extend(_numbering_issues(actual_records))
    issues.extend(_reference_order_issues(references))
    issues.extend(_supplement_structure_issues(manifest, project_root))
    issues.extend(_bibliography_issues(manifest, document, project_root))

    unique: dict[tuple[str, str, str, str], CrossFileIssue] = {}
    for issue in issues:
        key = (
            issue.issue_type,
            issue.manuscript_reference,
            issue.filename,
            issue.detail,
        )
        unique[key] = issue
    return list(unique.values()), references
