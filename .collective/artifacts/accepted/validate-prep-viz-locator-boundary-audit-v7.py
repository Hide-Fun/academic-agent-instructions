#!/usr/bin/env python3
"""Validate the deterministic O043 PREP/VIZ locator-boundary audit."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = Path("/Users/hidefungi2/Github")
PROVENANCE = ROOT / ".collective/artifacts/accepted/analysis-operation-provenance-v7.tsv"
AUDIT = ROOT / ".collective/artifacts/accepted/prep-viz-locator-boundary-audit-v7.tsv"
TOKEN_RE = re.compile(
    r"(?i)\b(?:read|write|save|export|import|file|path|device|output|pdf|png|csv|"
    r"xlsx|tsv|jpg|jpeg|tiff|svg|ggsave)[A-Za-z0-9_.:-]*\b"
)
EXECUTABLE_IO_RE = re.compile(
    r"(?:\b(?:read_[a-z0-9_.]*|read\.[a-z0-9_.]*|readlines?|readrds|fread|scan|"
    r"load|source|write_[a-z0-9_.]*|write\.[a-z0-9_.]*|writelines?|writerds|"
    r"fwrite|save|saverds|savefig|ggsave|pdf|png|jpe?g|tiff|svg|sink|"
    r"file\.copy|file\.rename|dir\.create)\s*\(|"
    r"\.to_(?:csv|excel|json|parquet|pickle)\s*\(|"
    r"\.(?:read_text|write_text|read_bytes|write_bytes|save)\s*\(|"
    r"\bopen\s*\(|\b(?:json|pickle)\.(?:load|dump)\s*\(|"
    r"\bdev\.(?:off|new)\s*\(|(?:^|[;&|]\s*)(?:cat|tee|cp|mv)\s+)",
    re.IGNORECASE,
)
ALLOWED = {
    "clean_non_io_token": "keep",
    "split_locator": "split_operation",
    "replace_locator": "replace_locator",
    "block_unresolved": "block_unresolved",
}


def fail(message: str) -> None:
    raise AssertionError(message)


def strip_r_line(line: str) -> str:
    out: list[str] = []
    quote: str | None = None
    escaped = False
    for char in line:
        if quote is not None:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            out.append(" ")
        elif char in {'"', "'", "`"}:
            quote = char
            out.append(" ")
        elif char == "#":
            break
        else:
            out.append(char)
    return "".join(out)


def boundary(lines: list[str], suffix: str) -> bool:
    if suffix not in {".r", ".R"}:
        return False
    balance = {"(": 0, "[": 0, "{": 0}
    minima = balance.copy()
    closing = {")": "(", "]": "[", "}": "{"}
    for line in lines:
        for char in strip_r_line(line):
            if char in balance:
                balance[char] += 1
            elif char in closing:
                opener = closing[char]
                balance[opener] -= 1
                minima[opener] = min(minima[opener], balance[opener])
    return any(balance.values()) or any(value < 0 for value in minima.values())


def contains_executable_io(lines: list[str]) -> bool:
    return any(
        EXECUTABLE_IO_RE.search(line) and not line.lstrip().startswith(("#", "//"))
        for line in lines
    )


def main() -> int:
    with PROVENANCE.open(newline="", encoding="utf-8") as handle:
        provenance = list(csv.DictReader(handle, delimiter="\t"))
    eligible = {
        row["operation_id"]: row for row in provenance
        if row["action"] == "create_new" and row["module"] in {"PREP", "VIZ"}
    }
    if len(eligible) != 272:
        fail(f"eligible provenance count changed: {len(eligible)}")
    expected: set[str] = set()
    token_ids: set[str] = set()
    boundary_ids: set[str] = set()
    source_cache: dict[Path, list[str]] = {}
    for operation_id, item in eligible.items():
        path = SOURCE_ROOT / item["repo_root"] / item["relative_path"]
        lines = source_cache.setdefault(path, path.read_text(encoding="utf-8", errors="strict").splitlines())
        begin, end = int(item["line_start"]), int(item["line_end"])
        if begin < 1 or end < begin or end > len(lines):
            fail(f"invalid provenance bounds: {operation_id}")
        adopted = lines[begin - 1:end]
        if any(TOKEN_RE.search(line) for line in adopted):
            token_ids.add(operation_id)
        if boundary(adopted, path.suffix):
            boundary_ids.add(operation_id)
        if operation_id in token_ids or operation_id in boundary_ids:
            expected.add(operation_id)
    with AUDIT.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    ids = [row["operation_id"] for row in rows]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        fail("audit operation IDs must be unique and sorted")
    if set(ids) != expected:
        missing = sorted(expected - set(ids))
        extra = sorted(set(ids) - expected)
        fail(f"risk roster mismatch missing={missing[:5]} extra={extra[:5]}")
    for row in rows:
        operation_id = row["operation_id"]
        item = eligible[operation_id]
        path = SOURCE_ROOT / item["repo_root"] / item["relative_path"]
        lines = source_cache[path]
        begin, end = int(item["line_start"]), int(item["line_end"])
        adopted = lines[begin - 1:end]
        for key, source_key in (
            ("module", "module"), ("canonical_family", "canonical_family"),
            ("repo_root", "repo_root"), ("relative_path", "relative_path"),
            ("repository_revision", "repository_revision"), ("content_sha256", "content_sha256"),
        ):
            if row[key] != item[source_key]:
                fail(f"{operation_id}: {key} differs from provenance")
        if row["current_line_start"] != str(begin) or row["current_line_end"] != str(end):
            fail(f"{operation_id}: current bounds differ from provenance")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["content_sha256"]:
            fail(f"{operation_id}: source hash mismatch")
        token_payload = json.loads(row["token_evidence"])
        reconstructed_lines = {
            begin + offset for offset, line in enumerate(adopted) if TOKEN_RE.search(line)
        }
        if {entry["line"] for entry in token_payload} != reconstructed_lines:
            fail(f"{operation_id}: token evidence lines incomplete")
        classification = row["classification"]
        if classification not in ALLOWED or row["proposed_action"] != ALLOWED[classification]:
            fail(f"{operation_id}: invalid classification/action")
        if not row["completeness_rationale"] or not row["source_evidence"]:
            fail(f"{operation_id}: missing rationale/evidence")
        if classification == "clean_non_io_token":
            if contains_executable_io(adopted):
                fail(f"{operation_id}: claimed clean despite executable I/O")
            if boundary(adopted, path.suffix):
                fail(f"{operation_id}: claimed clean despite boundary defect")
            if (row["proposed_line_start"], row["proposed_line_end"]) != (str(begin), str(end)):
                fail(f"{operation_id}: clean proposal changed bounds")
        elif classification == "block_unresolved":
            if row["proposed_line_start"] or row["proposed_line_end"]:
                fail(f"{operation_id}: blocked row must not claim replacement bounds")
        else:
            starts = [int(value) for value in row["proposed_line_start"].split(";")]
            ends = [int(value) for value in row["proposed_line_end"].split(";")]
            if len(starts) != len(ends) or not starts:
                fail(f"{operation_id}: invalid proposed ranges")
            for child_start, child_end in zip(starts, ends):
                if child_start < 1 or child_end < child_start or child_end > len(lines):
                    fail(f"{operation_id}: proposed bounds outside source")
                proposed = lines[child_start - 1:child_end]
                if contains_executable_io(proposed):
                    fail(f"{operation_id}: proposed adopted block contains executable I/O")
                if boundary(proposed, path.suffix):
                    fail(f"{operation_id}: proposed adopted block is delimiter-incomplete")
        if classification == "split_locator":
            children = json.loads(row["proposed_children"])
            if len(children) != 2 or len({child["operation_id"] for child in children}) != 2:
                fail(f"{operation_id}: split children are not explicit and unique")
        elif row["proposed_children"] != "[]":
            fail(f"{operation_id}: nonsplit row has children")
    by_id = {row["operation_id"]: row for row in rows}
    split = by_id.get("op-04c391e6d9a181ce")
    if not split or (split["classification"], split["proposed_line_start"], split["proposed_line_end"]) != (
        "split_locator", "583;597", "589;608"
    ):
        fail("op-04c391e6d9a181ce split proposal missing")
    replacement = by_id.get("op-14059dccd7ee84b7")
    if not replacement or (replacement["classification"], replacement["proposed_line_start"], replacement["proposed_line_end"]) != (
        "replace_locator", "152", "187"
    ):
        fail("op-14059dccd7ee84b7 replacement proposal missing")
    counts = Counter(row["classification"] for row in rows)
    print(
        f"PASS eligible={len(eligible)} roster={len(rows)} token_locators={len(token_ids)} "
        f"boundary_locators={len(boundary_ids)} classifications={dict(sorted(counts.items()))}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"FAIL {error}", file=sys.stderr)
        raise SystemExit(1)
