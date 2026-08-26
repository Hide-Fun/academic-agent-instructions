from __future__ import annotations

import csv
import json
import re
import zipfile
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree as ET

from .util import canonical_matrix_hash, resolve_path, sha256_file, utc_now_iso, write_json

MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
DOC_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"m": MAIN_NS, "r": DOC_REL_NS, "pr": PKG_REL_NS}
INVALID_SHEET_CHARS = re.compile(r"[\\/*?:\[\]]")


def _load_artifact_tool() -> Any:
    """Load the supported artifact-tool Python API name."""
    try:
        import artifact_tool

        return artifact_tool
    except ImportError:
        try:
            import artifact_tool_v2

            return artifact_tool_v2
        except ImportError as exc:
            raise RuntimeError(
                "artifact_tool or artifact_tool_v2 is required to build supplementary workbooks."
            ) from exc


def _column_letter(index: int) -> str:
    result = ""
    current = index + 1
    while current:
        current, remainder = divmod(current - 1, 26)
        result = chr(65 + remainder) + result
    return result


def _cell_coordinates(reference: str) -> tuple[int, int]:
    match = re.fullmatch(r"([A-Z]+)(\d+)", reference.upper())
    if not match:
        raise ValueError(f"Invalid cell reference: {reference}")
    letters, row = match.groups()
    column = 0
    for character in letters:
        column = column * 26 + (ord(character) - 64)
    return int(row) - 1, column - 1


def _validate_sheet_name(name: str) -> None:
    if not name or len(name) > 31 or INVALID_SHEET_CHARS.search(name) or name.startswith("'") or name.endswith("'"):
        raise ValueError(f"Invalid Excel sheet name: {name!r}")


def _read_csv(path: Path) -> list[list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = [list(row) for row in csv.reader(handle)]
    if not rows:
        raise ValueError(f"CSV is empty: {path}")
    width = len(rows[0])
    if width == 0:
        raise ValueError(f"CSV header is empty: {path}")
    for index, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(f"CSV row {index} has {len(row)} columns; expected {width}: {path}")
    if len(set(rows[0])) != len(rows[0]):
        raise ValueError(f"CSV has duplicate column names: {path}")
    return rows


def _artifact_safe_matrix(rows: list[list[Any]]) -> list[list[Any]]:
    """Prevent artifact_tool from interpreting literal CSV strings as formulas."""
    safe: list[list[Any]] = []
    for row in rows:
        safe.append(
            [
                "'" + value if isinstance(value, str) and value.startswith("=") else value
                for value in row
            ]
        )
    return safe


def _typed_value(value: str, column: dict[str, Any]) -> Any:
    missing = {str(item) for item in column.get("missing_values", [])}
    if value in missing:
        return {"missing_token": value}
    data_type = str(column.get("type") or "string").casefold()
    if data_type in {"string", "text", "identifier", "accession"}:
        return value
    if data_type in {"integer", "int"}:
        if not re.fullmatch(r"[+-]?\d+", value):
            raise ValueError(f"Value {value!r} is not an integer in column {column.get('name')!r}")
        return int(value)
    if data_type in {"number", "numeric", "float", "decimal"}:
        try:
            return {"decimal": format(Decimal(value), "f")}
        except InvalidOperation as exc:
            raise ValueError(f"Value {value!r} is not numeric in column {column.get('name')!r}") from exc
    if data_type in {"boolean", "bool"}:
        lowered = value.casefold()
        if lowered not in {"true", "false", "1", "0", "yes", "no"}:
            raise ValueError(f"Value {value!r} is not boolean in column {column.get('name')!r}")
        return lowered in {"true", "1", "yes"}
    if data_type == "date":
        try:
            return {"date": date.fromisoformat(value).isoformat()}
        except ValueError as exc:
            raise ValueError(f"Value {value!r} is not an ISO date in column {column.get('name')!r}") from exc
    if data_type in {"datetime", "timestamp"}:
        try:
            return {"datetime": datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()}
        except ValueError as exc:
            raise ValueError(f"Value {value!r} is not an ISO datetime in column {column.get('name')!r}") from exc
    raise ValueError(f"Unsupported schema type {data_type!r} for column {column.get('name')!r}")


def _typed_matrix(rows: list[list[str]], columns: list[dict[str, Any]]) -> list[list[Any]]:
    result: list[list[Any]] = [list(rows[0])]
    for row in rows[1:]:
        result.append([_typed_value(value, column) for value, column in zip(row, columns, strict=True)])
    return result


def validate_supplement_schema(schema: dict[str, Any], project_root: Path) -> list[dict[str, Any]]:
    workbook = schema.get("workbook")
    tables = schema.get("tables")
    if not isinstance(workbook, dict):
        raise ValueError("Schema must contain a workbook object.")
    if not isinstance(tables, list) or not tables:
        raise ValueError("Schema must contain at least one table.")
    if not workbook.get("output"):
        raise ValueError("workbook.output is required.")

    seen_sheets: set[str] = set()
    prepared: list[dict[str, Any]] = []
    for index, table in enumerate(tables, start=1):
        if not isinstance(table, dict):
            raise ValueError(f"Table {index} must be an object.")
        for field in ("source_csv", "sheet_name", "item_label", "title", "description", "generation_source", "columns"):
            if table.get(field) in (None, "", [], {}):
                raise ValueError(f"Table {index} is missing required field {field!r}.")
        sheet_name = str(table["sheet_name"])
        _validate_sheet_name(sheet_name)
        folded = sheet_name.casefold()
        if folded == "readme":
            raise ValueError("Data sheet name 'README' is reserved.")
        if folded in seen_sheets:
            raise ValueError(f"Duplicate sheet name: {sheet_name}")
        seen_sheets.add(folded)

        source_path = resolve_path(project_root, str(table["source_csv"]))
        if source_path is None or not source_path.exists():
            raise FileNotFoundError(f"Source CSV not found: {table['source_csv']}")
        rows = _read_csv(source_path)
        columns = table.get("columns")
        if not isinstance(columns, list) or not columns:
            raise ValueError(f"Table {index} must define columns.")
        names = [str(column.get("name") or "") for column in columns]
        if names != rows[0]:
            raise ValueError(
                f"Column definitions do not match CSV header for {table['source_csv']}: schema={names}, csv={rows[0]}"
            )
        for column_index, column in enumerate(columns, start=1):
            if not column.get("name") or not column.get("type"):
                raise ValueError(f"Table {index}, column {column_index} is missing name or type.")
            if column.get("definition") in (None, ""):
                raise ValueError(
                    f"Table {index}, column {column.get('name')!r} has no definition. Do not invent one during workbook creation."
                )
            if not isinstance(column.get("missing_values", []), list):
                raise ValueError(f"missing_values must be an array for column {column.get('name')!r}.")

        row_key = table.get("row_key")
        row_key_summary: dict[str, Any] = {
            "name": row_key,
            "checked": False,
            "missing_count": 0,
            "duplicate_values": [],
        }
        if row_key not in (None, ""):
            row_key_name = str(row_key)
            if row_key_name not in rows[0]:
                raise ValueError(
                    f"row_key {row_key_name!r} is not a CSV column for {table['source_csv']}."
                )
            key_index = rows[0].index(row_key_name)
            key_column = columns[key_index]
            missing_tokens = {str(item) for item in key_column.get("missing_values", [])}
            observed_keys: list[str] = []
            missing_rows: list[int] = []
            for row_number, row in enumerate(rows[1:], start=2):
                value = row[key_index]
                if value == "" or value in missing_tokens:
                    missing_rows.append(row_number)
                else:
                    observed_keys.append(value)
            duplicates = sorted(
                {value for value in observed_keys if observed_keys.count(value) > 1}
            )
            if missing_rows:
                raise ValueError(
                    f"row_key {row_key_name!r} has missing values at CSV rows {missing_rows}: {table['source_csv']}"
                )
            if duplicates:
                raise ValueError(
                    f"row_key {row_key_name!r} has duplicate values {duplicates}: {table['source_csv']}"
                )
            row_key_summary = {
                "name": row_key_name,
                "checked": True,
                "missing_count": 0,
                "duplicate_values": [],
            }

        typed = _typed_matrix(rows, columns)
        prepared.append(
            {
                "schema": table,
                "source_path": source_path,
                "rows": rows,
                "typed_rows": typed,
                "row_key": row_key_summary,
                "raw_sha256": sha256_file(source_path),
                "matrix_sha256": canonical_matrix_hash(rows),
                "typed_matrix_sha256": canonical_matrix_hash(typed),
            }
        )
    return prepared


def _readme_rows(schema: dict[str, Any], prepared: list[dict[str, Any]]) -> list[list[Any]]:
    workbook = schema["workbook"]
    corresponding = workbook.get("corresponding_author") or {}
    rows: list[list[Any]] = [
        ["Field", "Value"],
        ["Article title", workbook.get("article_title") or ""],
        ["Journal", workbook.get("journal") or ""],
        ["Authors", "; ".join(str(item) for item in workbook.get("authors", []))],
        ["Corresponding author affiliation", corresponding.get("affiliation") or ""],
        ["Corresponding author email", corresponding.get("email") or ""],
        ["Workbook caption", workbook.get("caption") or ""],
        ["Delivery role", workbook.get("delivery_role") or ""],
        ["Generated", utc_now_iso()],
        ["", ""],
        ["Item label", "Sheet / source / provenance"],
    ]
    for item in prepared:
        table = item["schema"]
        detail = (
            f"sheet={table['sheet_name']}; source={table['source_csv']}; "
            f"title={table['title']}; description={table['description']}; "
            f"source_sha256={item['raw_sha256']}; generation_source={table['generation_source']}"
        )
        rows.append([table["item_label"], detail])
        for column in table["columns"]:
            column_detail = (
                f"type={column['type']}; definition={column['definition']}; "
                f"unit={column.get('unit') or 'not applicable'}; "
                f"missing_values={json.dumps(column.get('missing_values', []), ensure_ascii=False)}"
            )
            rows.append([f"{table['item_label']}.{column['name']}", column_detail])
    return rows


def _table_name(sheet_name: str, index: int) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", sheet_name)
    if not cleaned or cleaned[0].isdigit():
        cleaned = "T_" + cleaned
    return f"{cleaned}_{index}"


def _build_with_artifact_tool(schema: dict[str, Any], prepared: list[dict[str, Any]], output_path: Path) -> None:
    artifact_tool = _load_artifact_tool()
    SpreadsheetFile = artifact_tool.SpreadsheetFile
    Workbook = artifact_tool.Workbook

    workbook = Workbook.create()
    readme = workbook.worksheets.add("README")
    readme_rows = _readme_rows(schema, prepared)
    readme.get_range_by_indexes(0, 0, len(readme_rows), 2).values = _artifact_safe_matrix(readme_rows)
    readme.get_range("A1:B1").format = {
        "font": {"bold": True},
        "horizontal_alignment": "center",
        "vertical_alignment": "center",
        "wrap_text": True,
    }
    readme.freeze_panes.freeze_rows(1)
    readme.get_range(f"A1:B{len(readme_rows)}").format.wrap_text = True
    readme.get_range("A:A").format.column_width = 32
    readme.get_range("B:B").format.column_width = 70

    for index, item in enumerate(prepared, start=1):
        table = item["schema"]
        rows = item["rows"]
        sheet = workbook.worksheets.add(str(table["sheet_name"]))
        row_count = len(rows)
        column_count = len(rows[0])
        data_range = sheet.get_range_by_indexes(0, 0, row_count, column_count)
        data_range.values = _artifact_safe_matrix(rows)
        data_range.set_number_format("@")
        header = sheet.get_range_by_indexes(0, 0, 1, column_count)
        header.format = {
            "font": {"bold": True},
            "horizontal_alignment": "center",
            "vertical_alignment": "center",
            "wrap_text": True,
        }
        sheet.freeze_panes.freeze_rows(1)
        if row_count >= 1:
            sheet.tables.add(data_range, True, _table_name(str(table["sheet_name"]), index))
        for column_index in range(column_count):
            width = min(45, max(12, max(len(row[column_index]) for row in rows) + 2))
            letter = _column_letter(column_index)
            sheet.get_range(f"{letter}1:{letter}{row_count}").format.column_width = width
            sheet.get_range(f"{letter}1:{letter}{row_count}").format.wrap_text = True

    output_path.parent.mkdir(parents=True, exist_ok=True)
    SpreadsheetFile.export_xlsx(workbook).save(str(output_path))
    _enforce_layout_features(output_path)


def _enforce_layout_features(output_path: Path) -> None:
    """Add freeze panes and table filters without changing cell values."""
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    ET.register_namespace("x", MAIN_NS)
    ET.register_namespace("r", DOC_REL_NS)
    with zipfile.ZipFile(output_path, "r") as source, zipfile.ZipFile(
        temporary, "w", compression=zipfile.ZIP_DEFLATED
    ) as destination:
        for info in source.infolist():
            data = source.read(info.filename)
            if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", info.filename):
                root = ET.fromstring(data)
                sheet_views = root.find(f"{{{MAIN_NS}}}sheetViews")
                if sheet_views is None:
                    sheet_views = ET.Element(f"{{{MAIN_NS}}}sheetViews")
                    root.insert(0, sheet_views)
                sheet_view = sheet_views.find(f"{{{MAIN_NS}}}sheetView")
                if sheet_view is None:
                    sheet_view = ET.SubElement(
                        sheet_views, f"{{{MAIN_NS}}}sheetView", {"workbookViewId": "0"}
                    )
                pane = sheet_view.find(f"{{{MAIN_NS}}}pane")
                if pane is None:
                    ET.SubElement(
                        sheet_view,
                        f"{{{MAIN_NS}}}pane",
                        {
                            "ySplit": "1",
                            "topLeftCell": "A2",
                            "activePane": "bottomLeft",
                            "state": "frozen",
                        },
                    )
                    ET.SubElement(
                        sheet_view,
                        f"{{{MAIN_NS}}}selection",
                        {"pane": "bottomLeft", "activeCell": "A2", "sqref": "A2"},
                    )
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            elif re.fullmatch(r"xl/tables/table\d+\.xml", info.filename):
                root = ET.fromstring(data)
                if root.find(f"{{{MAIN_NS}}}autoFilter") is None:
                    reference = root.attrib.get("ref", "")
                    auto_filter = ET.Element(f"{{{MAIN_NS}}}autoFilter", {"ref": reference})
                    root.insert(0, auto_filter)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            destination.writestr(info, data)
    temporary.replace(output_path)


def _shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    result: list[str] = []
    for item in root.findall("m:si", NS):
        result.append("".join(node.text or "" for node in item.findall(".//m:t", NS)))
    return result


def _sheet_targets(archive: zipfile.ZipFile) -> dict[str, str]:
    workbook_root = ET.fromstring(archive.read("xl/workbook.xml"))
    rel_root = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    targets = {
        relation.attrib["Id"]: relation.attrib["Target"]
        for relation in rel_root.findall("pr:Relationship", NS)
    }
    result: dict[str, str] = {}
    for sheet in workbook_root.findall("m:sheets/m:sheet", NS):
        name = sheet.attrib["name"]
        relationship_id = sheet.attrib[f"{{{DOC_REL_NS}}}id"]
        target = targets[relationship_id]
        if target.startswith("/"):
            path = target.lstrip("/")
        else:
            path = str(PurePosixPath("xl") / target)
        result[name] = str(PurePosixPath(path))
    return result


def _cell_value(cell: ET.Element, shared: list[str]) -> str:
    cell_type = cell.attrib.get("t", "")
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.findall(".//m:t", NS))
    value_node = cell.find("m:v", NS)
    raw = value_node.text if value_node is not None and value_node.text is not None else ""
    if cell_type == "s" and raw:
        return shared[int(raw)]
    if cell_type == "b":
        return "TRUE" if raw == "1" else "FALSE"
    return raw


def _read_data_sheet(
    archive: zipfile.ZipFile,
    target: str,
    shared: list[str],
    row_count: int,
    column_count: int,
) -> tuple[list[list[str]], dict[str, Any]]:
    root = ET.fromstring(archive.read(target))
    matrix = [["" for _ in range(column_count)] for _ in range(row_count)]
    formulas: list[str] = []
    out_of_range_cells: list[str] = []
    for cell in root.findall(".//m:sheetData/m:row/m:c", NS):
        reference = cell.attrib.get("r")
        if not reference:
            continue
        row, column = _cell_coordinates(reference)
        formula = cell.find("m:f", NS)
        if formula is not None:
            formulas.append(reference)
        if row < row_count and column < column_count:
            matrix[row][column] = _cell_value(cell, shared)
        elif _cell_value(cell, shared) != "":
            out_of_range_cells.append(reference)
    hidden_rows = [row.attrib.get("r", "") for row in root.findall(".//m:sheetData/m:row", NS) if row.attrib.get("hidden") in {"1", "true"}]
    hidden_columns: list[str] = []
    for column in root.findall("m:cols/m:col", NS):
        if column.attrib.get("hidden") in {"1", "true"}:
            hidden_columns.append(f"{column.attrib.get('min')}-{column.attrib.get('max')}")
    merged = [item.attrib.get("ref", "") for item in root.findall("m:mergeCells/m:mergeCell", NS)]
    pane = root.find("m:sheetViews/m:sheetView/m:pane", NS)
    freeze_row = bool(
        pane is not None
        and pane.attrib.get("state") in {"frozen", "frozenSplit"}
        and float(pane.attrib.get("ySplit", "0") or 0) >= 1
    )
    table_filters: list[dict[str, Any]] = []
    rel_path = str(PurePosixPath(target).parent / "_rels" / (PurePosixPath(target).name + ".rels"))
    if rel_path in archive.namelist():
        rel_root = ET.fromstring(archive.read(rel_path))
        for relation in rel_root.findall("pr:Relationship", NS):
            if relation.attrib.get("Type", "").endswith("/table"):
                table_target = relation.attrib.get("Target", "")
                if table_target.startswith("/"):
                    table_path = table_target.lstrip("/")
                else:
                    table_path = str(PurePosixPath(target).parent / table_target)
                has_filter = False
                if table_path in archive.namelist():
                    table_root = ET.fromstring(archive.read(table_path))
                    has_filter = table_root.find("m:autoFilter", NS) is not None
                table_filters.append({"path": table_path, "auto_filter": has_filter})
    return matrix, {
        "formulas": formulas,
        "hidden_rows": hidden_rows,
        "hidden_columns": hidden_columns,
        "merged_cells": merged,
        "out_of_range_cells": out_of_range_cells,
        "freeze_header_row": freeze_row,
        "table_filters": table_filters,
        "auto_filter": root.find("m:autoFilter", NS) is not None
        or (bool(table_filters) and all(item["auto_filter"] for item in table_filters)),
    }


def verify_workbook(schema: dict[str, Any], project_root: Path, workbook_path: Path) -> dict[str, Any]:
    prepared = validate_supplement_schema(schema, project_root)
    if not workbook_path.exists():
        raise FileNotFoundError(f"Workbook not found: {workbook_path}")

    global_problems: list[str] = []
    artifact_tool_reopen = False
    try:
        artifact_tool = _load_artifact_tool()
        Blob = artifact_tool.Blob
        SpreadsheetFile = artifact_tool.SpreadsheetFile

        SpreadsheetFile.import_xlsx(Blob.load(str(workbook_path)))
        artifact_tool_reopen = True
    except Exception as exc:
        global_problems.append(f"artifact_tool could not reopen the exported workbook: {exc}")

    table_results: list[dict[str, Any]] = []
    with zipfile.ZipFile(workbook_path) as archive:
        names = set(archive.namelist())
        if any(name.endswith("vbaProject.bin") for name in names):
            global_problems.append("Workbook contains VBA/macros.")
        if any(name.startswith("xl/externalLinks/") for name in names):
            global_problems.append("Workbook contains external links.")
        targets = _sheet_targets(archive)
        shared = _shared_strings(archive)
        expected_names = {"README", *(str(item["schema"]["sheet_name"]) for item in prepared)}
        missing_sheets = sorted(expected_names - set(targets))
        unexpected_sheets = sorted(set(targets) - expected_names)
        if missing_sheets:
            global_problems.append(f"Missing sheets: {missing_sheets}.")
        if unexpected_sheets:
            global_problems.append(f"Unexpected sheets: {unexpected_sheets}.")

        for item in prepared:
            table = item["schema"]
            sheet_name = str(table["sheet_name"])
            expected = item["rows"]
            problems: list[str] = []
            observed: list[list[str]] = []
            sheet_meta: dict[str, Any] = {}
            if sheet_name not in targets:
                problems.append("Data sheet is missing.")
            else:
                observed, sheet_meta = _read_data_sheet(
                    archive,
                    targets[sheet_name],
                    shared,
                    len(expected),
                    len(expected[0]),
                )
                if observed != expected:
                    mismatch_count = 0
                    examples: list[str] = []
                    for row_index, (expected_row, observed_row) in enumerate(zip(expected, observed, strict=True), start=1):
                        for column_index, (expected_value, observed_value) in enumerate(zip(expected_row, observed_row, strict=True), start=1):
                            if expected_value != observed_value:
                                mismatch_count += 1
                                if len(examples) < 10:
                                    examples.append(
                                        f"R{row_index}C{column_index}: expected={expected_value!r}, observed={observed_value!r}"
                                    )
                    problems.append(f"Cell values differ ({mismatch_count} cells): {examples}")
                if sheet_meta.get("formulas"):
                    problems.append(f"Formulas detected: {sheet_meta['formulas']}")
                if sheet_meta.get("hidden_rows"):
                    problems.append(f"Hidden rows detected: {sheet_meta['hidden_rows']}")
                if sheet_meta.get("hidden_columns"):
                    problems.append(f"Hidden columns detected: {sheet_meta['hidden_columns']}")
                if sheet_meta.get("merged_cells"):
                    problems.append(f"Merged cells detected in data sheet: {sheet_meta['merged_cells']}")
                if sheet_meta.get("out_of_range_cells"):
                    problems.append(f"Non-empty cells outside source matrix: {sheet_meta['out_of_range_cells']}")
                if not sheet_meta.get("freeze_header_row"):
                    problems.append("The header row is not frozen.")
                if not sheet_meta.get("auto_filter"):
                    problems.append("No filter was detected for the data table.")

            observed_typed = _typed_matrix(observed, table["columns"]) if observed and observed == expected else []
            table_results.append(
                {
                    "item_label": table["item_label"],
                    "sheet_name": sheet_name,
                    "source_csv": str(table["source_csv"]),
                    "source_rows_including_header": len(expected),
                    "source_columns": len(expected[0]),
                    "raw_csv_sha256": item["raw_sha256"],
                    "source_matrix_sha256": item["matrix_sha256"],
                    "source_typed_matrix_sha256": item["typed_matrix_sha256"],
                    "row_key": item["row_key"],
                    "workbook_matrix_sha256": canonical_matrix_hash(observed) if observed else None,
                    "workbook_typed_matrix_sha256": canonical_matrix_hash(observed_typed) if observed_typed else None,
                    "sheet_checks": sheet_meta,
                    "passed": not problems,
                    "problems": problems,
                }
            )

    passed = not global_problems and all(item["passed"] for item in table_results)
    return {
        "schema_version": "1.0",
        "verified_at": utc_now_iso(),
        "workbook": str(workbook_path),
        "workbook_sha256": sha256_file(workbook_path),
        "passed": passed,
        "artifact_tool_reopen": artifact_tool_reopen,
        "global_problems": global_problems,
        "tables": table_results,
        "excluded_metadata_sheets": ["README"],
    }


def build_and_verify_workbook(
    schema: dict[str, Any],
    project_root: Path,
    output_path: Path,
    verification_path: Path | None = None,
) -> dict[str, Any]:
    prepared = validate_supplement_schema(schema, project_root)
    _build_with_artifact_tool(schema, prepared, output_path)
    report = verify_workbook(schema, project_root, output_path)
    verification_path = verification_path or output_path.with_suffix(output_path.suffix + ".verification.json")
    write_json(verification_path, report)
    return report
