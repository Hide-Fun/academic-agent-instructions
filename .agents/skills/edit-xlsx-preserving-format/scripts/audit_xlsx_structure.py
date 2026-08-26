#!/usr/bin/env python3
"""Snapshot and compare formatting-sensitive XLSX package structure."""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS = {"m": MAIN_NS}

SHEET_STRUCTURE_TAGS = {
    "autoFilter",
    "conditionalFormatting",
    "dataValidations",
    "drawing",
    "headerFooter",
    "hyperlinks",
    "legacyDrawing",
    "mergeCells",
    "pageMargins",
    "pageSetup",
    "picture",
    "pivotTableParts",
    "printOptions",
    "rowBreaks",
    "colBreaks",
    "sheetFormatPr",
    "sheetPr",
    "sheetProtection",
    "sheetViews",
    "tableParts",
}

HASHED_PART_PREFIXES = (
    "customXml/",
    "xl/activeX/",
    "xl/charts/",
    "xl/comments",
    "xl/ctrlProps/",
    "xl/drawings/",
    "xl/embeddings/",
    "xl/externalLinks/",
    "xl/media/",
    "xl/model/",
    "xl/persons/",
    "xl/pivotCache/",
    "xl/pivotTables/",
    "xl/printerSettings/",
    "xl/richData/",
    "xl/slicers/",
    "xl/tables/",
    "xl/theme/",
    "xl/threadedComments/",
    "xl/timelines/",
)
HASHED_PART_NAMES = {"xl/connections.xml", "xl/styles.xml"}


class AuditError(RuntimeError):
    pass


def local_name(name: str) -> str:
    return name.rsplit("}", 1)[-1]


def normalize_element(element: ET.Element) -> dict[str, Any]:
    normalized: dict[str, Any] = {
        "tag": element.tag,
        "attributes": dict(sorted(element.attrib.items())),
    }
    text = (element.text or "").strip()
    if text:
        normalized["text"] = text
    children = [normalize_element(child) for child in list(element)]
    if children:
        normalized["children"] = children
    return normalized


def parse_xml(package: zipfile.ZipFile, part: str) -> ET.Element:
    try:
        with package.open(part) as handle:
            return ET.parse(handle).getroot()
    except KeyError as error:
        raise AuditError(f"Required XLSX part is missing: {part}") from error
    except ET.ParseError as error:
        raise AuditError(f"Invalid XML in XLSX part {part}: {error}") from error


def relationship_part(source_part: str) -> str:
    directory, filename = posixpath.split(source_part)
    return posixpath.join(directory, "_rels", f"{filename}.rels")


def resolve_target(source_part: str, target: str) -> str:
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(posixpath.dirname(source_part), target))


def read_relationships(
    package: zipfile.ZipFile, source_part: str
) -> dict[str, dict[str, str]]:
    part = relationship_part(source_part)
    if part not in package.namelist():
        return {}
    relationships = {}
    for relation in parse_xml(package, part):
        relation_id = relation.attrib.get("Id", "")
        relationships[relation_id] = {
            "type": relation.attrib.get("Type", ""),
            "target": relation.attrib.get("Target", ""),
            "target_mode": relation.attrib.get("TargetMode", ""),
        }
    return relationships


def relationship_inventory(package: zipfile.ZipFile) -> dict[str, Any]:
    inventory = {}
    for part in sorted(name for name in package.namelist() if name.endswith(".rels")):
        entries = [
            dict(sorted(relation.attrib.items()))
            for relation in parse_xml(package, part)
        ]
        inventory[part] = sorted(entries, key=lambda item: item.get("Id", ""))
    return inventory


def structural_part_hashes(package: zipfile.ZipFile) -> dict[str, str]:
    hashes = {}
    for part in sorted(package.namelist()):
        if part in HASHED_PART_NAMES or part.startswith(HASHED_PART_PREFIXES):
            hashes[part] = hashlib.sha256(package.read(part)).hexdigest()
    return hashes


def sheet_manifest(
    package: zipfile.ZipFile, name: str, state: str, part: str
) -> dict[str, Any]:
    root = parse_xml(package, part)
    dimension = root.find("m:dimension", NS)
    rows = {}
    cell_styles = {}
    formulas = {}

    for row in root.findall(".//m:sheetData/m:row", NS):
        row_number = row.attrib.get("r", "")
        row_properties = {
            key: value for key, value in sorted(row.attrib.items()) if key != "r"
        }
        if row_properties:
            rows[row_number] = row_properties

        for cell in row.findall("m:c", NS):
            reference = cell.attrib.get("r", "")
            if "s" in cell.attrib:
                cell_styles[reference] = cell.attrib["s"]
            formula = cell.find("m:f", NS)
            if formula is not None:
                formulas[reference] = {
                    "text": formula.text or "",
                    "attributes": dict(sorted(formula.attrib.items())),
                }

    columns = [
        normalize_element(column) for column in root.findall(".//m:cols/m:col", NS)
    ]
    structures: dict[str, list[dict[str, Any]]] = {}
    for child in root:
        tag = local_name(child.tag)
        if tag in SHEET_STRUCTURE_TAGS:
            structures.setdefault(tag, []).append(normalize_element(child))

    return {
        "name": name,
        "state": state,
        "part": part,
        "dimension": None if dimension is None else dimension.attrib.get("ref"),
        "columns": columns,
        "row_properties": rows,
        "cell_styles": cell_styles,
        "formulas": formulas,
        "structures": structures,
    }


def build_manifest(workbook_path: Path) -> dict[str, Any]:
    if workbook_path.suffix.lower() != ".xlsx":
        raise AuditError("Only .xlsx files are supported.")
    if not workbook_path.is_file():
        raise AuditError(f"Workbook does not exist: {workbook_path}")

    try:
        package = zipfile.ZipFile(workbook_path)
    except zipfile.BadZipFile as error:
        raise AuditError(f"Not a valid XLSX ZIP package: {workbook_path}") from error

    with package:
        corrupt_part = package.testzip()
        if corrupt_part is not None:
            raise AuditError(f"Corrupt XLSX member: {corrupt_part}")

        parts = package.namelist()
        if "xl/vbaProject.bin" in parts:
            raise AuditError("Macro-enabled packages are unsupported.")
        if any(part.lower().startswith("_xmlsignatures/") for part in parts):
            raise AuditError("Digitally signed packages are unsupported.")

        workbook_part = "xl/workbook.xml"
        workbook = parse_xml(package, workbook_part)
        workbook_relationships = read_relationships(package, workbook_part)
        sheets = []
        for sheet in workbook.findall("m:sheets/m:sheet", NS):
            relation_id = sheet.attrib.get(f"{{{REL_NS}}}id", "")
            relationship = workbook_relationships.get(relation_id)
            if relationship is None:
                raise AuditError(f"Workbook sheet has no relationship: {relation_id}")
            sheet_part = resolve_target(workbook_part, relationship["target"])
            sheets.append(
                sheet_manifest(
                    package,
                    sheet.attrib.get("name", ""),
                    sheet.attrib.get("state", "visible"),
                    sheet_part,
                )
            )

        defined_names = workbook.find("m:definedNames", NS)
        workbook_tags = {"bookViews", "calcPr", "externalReferences", "workbookPr"}
        return {
            "schema_version": 1,
            "package_parts": sorted(parts),
            "workbook_properties": [
                normalize_element(child)
                for child in workbook
                if local_name(child.tag) in workbook_tags
            ],
            "defined_names": []
            if defined_names is None
            else [normalize_element(item) for item in defined_names],
            "sheets": sheets,
            "relationships": relationship_inventory(package),
            "structural_part_hashes": structural_part_hashes(package),
        }


def write_manifest(manifest: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def load_snapshot(snapshot_path: Path) -> dict[str, Any]:
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise AuditError(f"Cannot read snapshot {snapshot_path}: {error}") from error
    if snapshot.get("schema_version") != 1:
        raise AuditError("Unsupported or missing snapshot schema_version.")
    return snapshot


def find_differences(before: Any, after: Any, limit: int) -> list[str]:
    differences = []

    def walk(left: Any, right: Any, path: str) -> None:
        if len(differences) >= limit:
            return
        if type(left) is not type(right):
            differences.append(
                f"{path}: type {type(left).__name__} -> {type(right).__name__}"
            )
        elif isinstance(left, dict):
            for key in sorted(set(left) | set(right)):
                child_path = f"{path}.{key}" if path else str(key)
                if key not in left:
                    differences.append(f"{child_path}: added")
                elif key not in right:
                    differences.append(f"{child_path}: removed")
                else:
                    walk(left[key], right[key], child_path)
                if len(differences) >= limit:
                    return
        elif isinstance(left, list):
            if len(left) != len(right):
                differences.append(f"{path}: length {len(left)} -> {len(right)}")
            for index, (left_item, right_item) in enumerate(zip(left, right)):
                walk(left_item, right_item, f"{path}[{index}]")
                if len(differences) >= limit:
                    return
        elif left != right:
            differences.append(f"{path}: {left!r} -> {right!r}")

    walk(before, after, "")
    return differences


def positive_integer(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Snapshot or compare formatting-sensitive XLSX structure."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot = subparsers.add_parser("snapshot", help="Write a structural snapshot.")
    snapshot.add_argument("workbook", type=Path)
    snapshot.add_argument("--output", required=True, type=Path)

    compare = subparsers.add_parser(
        "compare", help="Compare a snapshot with an XLSX workbook."
    )
    compare.add_argument("snapshot", type=Path)
    compare.add_argument("workbook", type=Path)
    compare.add_argument("--limit", type=positive_integer, default=200)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.command == "snapshot":
            write_manifest(build_manifest(args.workbook), args.output)
            print(f"Wrote XLSX structure snapshot: {args.output}")
            return 0

        before = load_snapshot(args.snapshot)
        after = build_manifest(args.workbook)
        differences = find_differences(before, after, args.limit)
        if not differences:
            print("No formatting-sensitive structural differences detected.")
            return 0

        print(
            f"Detected {len(differences)} formatting-sensitive structural difference(s):",
            file=sys.stderr,
        )
        for difference in differences:
            print(f"- {difference}", file=sys.stderr)
        if len(differences) == args.limit:
            print(f"- output stopped at --limit {args.limit}", file=sys.stderr)
        return 1
    except (AuditError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
