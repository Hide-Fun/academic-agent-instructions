#!/usr/bin/env python3
"""Verify that consolidated CSV outputs preserve original CSV rows.

The comparison is exact: cell values are compared as CSV strings after removing
declared metadata columns from the consolidated table.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def read_csv(path: Path, encoding: str) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding=encoding) as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: CSV has no header")
        fieldnames = list(reader.fieldnames)
        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}:{line_number}: row has more fields than the header")
            rows.append({field: row.get(field, "") for field in fieldnames})
    return fieldnames, rows


def expand_inputs(patterns: list[str]) -> list[str]:
    paths: list[str] = []
    for pattern in patterns:
        matches = sorted(glob.glob(pattern))
        paths.extend(matches if matches else [pattern])
    return paths


def canonical_counter(rows: list[dict[str, str]], columns: list[str]) -> Counter[tuple[str, ...]]:
    return Counter(tuple(row.get(column, "") for column in columns) for row in rows)


def compare_columns(
    expected: list[str],
    observed: list[str],
    allow_reorder: bool,
    label: str,
) -> list[str]:
    if allow_reorder:
        if set(expected) != set(observed):
            missing = sorted(set(expected) - set(observed))
            extra = sorted(set(observed) - set(expected))
            raise ValueError(f"{label}: column set differs; missing={missing}, extra={extra}")
        return expected
    if expected != observed:
        raise ValueError(f"{label}: column order differs; expected={expected}, observed={observed}")
    return expected


def source_matches(value: str, input_path: Path) -> bool:
    candidates = {
        str(input_path),
        str(input_path.resolve()),
        input_path.name,
        input_path.stem,
    }
    return value in candidates


def describe_delta(
    expected: Counter[tuple[str, ...]],
    observed: Counter[tuple[str, ...]],
    columns: list[str],
    limit: int = 5,
) -> str:
    parts: list[str] = []
    missing = expected - observed
    extra = observed - expected
    if missing:
        parts.append("missing rows:")
        for values, count in missing.most_common(limit):
            row = dict(zip(columns, values))
            parts.append(f"  x{count} {row}")
    if extra:
        parts.append("extra rows:")
        for values, count in extra.most_common(limit):
            row = dict(zip(columns, values))
            parts.append(f"  x{count} {row}")
    return "\n".join(parts)


def rows_matching_filters(
    rows: list[dict[str, str]],
    filters: dict[str, str],
    input_path: Path | None,
    source_column: str | None,
) -> list[dict[str, str]]:
    selected: list[dict[str, str]] = []
    for row in rows:
        if any(row.get(column, "") != value for column, value in filters.items()):
            continue
        if source_column and input_path and not source_matches(row.get(source_column, ""), input_path):
            continue
        selected.append(row)
    return selected


def compare_entry(entry: dict[str, Any], encoding: str) -> tuple[int, list[str]]:
    combined_path = Path(entry["combined"])
    combined_fields, combined_rows = read_csv(combined_path, encoding)
    ignore_columns = {str(column) for column in entry.get("ignore_columns", [])}
    allow_reorder = bool(entry.get("allow_column_reorder", False))
    source_column = entry.get("source_column")
    if source_column:
        source_column = str(source_column)
        ignore_columns.add(source_column)

    input_entries = entry.get("inputs")
    if not input_entries:
        raise ValueError(f"{combined_path}: comparison has no inputs")

    normalized_inputs: list[dict[str, Any]] = []
    for input_entry in input_entries:
        if isinstance(input_entry, str):
            normalized_inputs.append({"path": input_entry})
        else:
            normalized_inputs.append(dict(input_entry))

    use_per_input_filters = any(input_entry.get("filters") for input_entry in normalized_inputs)
    use_source_filter = bool(source_column)
    messages: list[str] = []
    failures = 0

    if not use_per_input_filters and not use_source_filter:
        if ignore_columns:
            messages.append(
                f"WARN {combined_path}: aggregate comparison cannot validate metadata assignment"
            )
        observed_columns = [column for column in combined_fields if column not in ignore_columns]
        expected_total: Counter[tuple[str, ...]] = Counter()
        comparison_columns: list[str] | None = None
        total_input_rows = 0
        for input_entry in normalized_inputs:
            input_path = Path(input_entry["path"])
            input_fields, input_rows = read_csv(input_path, encoding)
            if comparison_columns is None:
                comparison_columns = compare_columns(
                    input_fields,
                    observed_columns,
                    allow_reorder,
                    str(input_path),
                )
            else:
                compare_columns(input_fields, comparison_columns, allow_reorder, str(input_path))
            expected_total.update(canonical_counter(input_rows, comparison_columns))
            total_input_rows += len(input_rows)

        assert comparison_columns is not None
        observed_total = canonical_counter(combined_rows, comparison_columns)
        if expected_total != observed_total:
            failures += 1
            messages.append(
                f"FAIL {combined_path}: aggregate rows differ\n"
                + describe_delta(expected_total, observed_total, comparison_columns)
            )
        else:
            messages.append(
                f"OK {combined_path}: {total_input_rows} original rows preserved in "
                f"{len(combined_rows)} consolidated rows"
            )
        return failures, messages

    for input_entry in normalized_inputs:
        input_path = Path(input_entry["path"])
        input_fields, input_rows = read_csv(input_path, encoding)
        filters = {str(key): str(value) for key, value in input_entry.get("filters", {}).items()}
        metadata_columns = set(ignore_columns) | set(filters)
        observed_columns = [column for column in combined_fields if column not in metadata_columns]
        comparison_columns = compare_columns(
            input_fields,
            observed_columns,
            allow_reorder,
            str(input_path),
        )

        for column in filters:
            if column not in combined_fields:
                raise ValueError(f"{combined_path}: filter column is absent: {column}")
        if source_column and source_column not in combined_fields:
            raise ValueError(f"{combined_path}: source column is absent: {source_column}")

        subset = rows_matching_filters(combined_rows, filters, input_path, source_column)
        expected = canonical_counter(input_rows, comparison_columns)
        observed = canonical_counter(subset, comparison_columns)
        if expected != observed:
            failures += 1
            messages.append(
                f"FAIL {combined_path} <= {input_path}: rows differ "
                f"(filters={filters}, source_column={source_column})\n"
                + describe_delta(expected, observed, comparison_columns)
            )
        else:
            messages.append(
                f"OK {combined_path} <= {input_path}: {len(input_rows)} rows preserved"
            )

    return failures, messages


def load_manifest(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        manifest = json.load(handle)
    if "comparisons" in manifest:
        return list(manifest["comparisons"])
    return [manifest]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compare original CSV files with a consolidated CSV output."
    )
    parser.add_argument("--manifest", help="JSON manifest describing one or more comparisons")
    parser.add_argument("--combined", help="Consolidated CSV path")
    parser.add_argument("--inputs", nargs="+", help="Original CSV paths or glob patterns")
    parser.add_argument(
        "--ignore-columns",
        nargs="*",
        default=[],
        help="Metadata columns to remove from the consolidated CSV before comparison",
    )
    parser.add_argument(
        "--source-column",
        help="Metadata column whose values identify input path, absolute path, basename, or stem",
    )
    parser.add_argument(
        "--allow-column-reorder",
        action="store_true",
        help="Require the same column set but ignore column order",
    )
    parser.add_argument("--encoding", default="utf-8-sig", help="CSV encoding")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.manifest:
        comparisons = load_manifest(Path(args.manifest))
    else:
        if not args.combined or not args.inputs:
            raise SystemExit("--combined and --inputs are required when --manifest is not used")
        comparisons = [
            {
                "combined": args.combined,
                "inputs": expand_inputs(args.inputs),
                "ignore_columns": args.ignore_columns,
                "source_column": args.source_column,
                "allow_column_reorder": args.allow_column_reorder,
            }
        ]

    total_failures = 0
    for comparison in comparisons:
        failures, messages = compare_entry(comparison, args.encoding)
        total_failures += failures
        for message in messages:
            print(message)

    if total_failures:
        print(f"{total_failures} comparison(s) failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
