#!/usr/bin/env python3
"""Validate O044 operation/family semantic-audit coverage and invariants."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path


OP_FIELDS = [
    "operation_id", "canonical_family", "current_module", "current_disposition",
    "current_action", "current_summary", "current_source_confirmed_parameters_json",
    "current_author_questions_json", "source_locator", "source_sha256",
    "source_line_count", "locator_sha256", "status",
    "module_ownership_status", "question_relevance_status",
    "semantic_contract_support_status", "atomic_completeness_status",
    "detected_categories_json", "forbidden_question_hits_json", "evidence",
    "proposed_module", "proposed_summary", "proposed_author_questions_json",
    "proposed_line_corrections_json", "proposed_action", "unresolved_reason",
]
FAMILY_FIELDS = [
    "canonical_family", "current_module_scope", "current_action",
    "current_semantic_contract", "current_implementation_variants_json",
    "current_author_questions_json", "current_execution_readiness",
    "current_blocked_by_json", "current_verification_status",
    "operation_ids_json", "status",
    "module_consistency_status", "semantic_contract_support_status",
    "question_relevance_status", "member_operation_status_counts_json",
    "evidence", "proposed_module_scope", "proposed_semantic_contract",
    "proposed_author_questions_json", "proposed_action", "unresolved_reason",
]
STATUSES = {"confirmed", "correct", "reconcile", "block"}
MODULES = {"PREP", "VIZ", "STAT"}
MODULE_SCOPES = {
    "PREP", "VIZ", "STAT", "PREP/VIZ", "PREP/STAT", "VIZ/STAT",
    "PREP/VIZ/STAT",
}
FORBIDDEN = {
    "PREP": re.compile(r"plot grammar|tree layout|palette|map extent|basemap|axis|axes|legend|panel order|display roles|comparison family|multiplicity|overdispersion|permutation strata|random-effects|repeated or blocked|model branch|null model", re.I),
    "VIZ": re.compile(r"experimental unit|technical[- ]replicate|comparison family|multiplicity|overdispersion|permutation strata|random-effects|repeated or blocked|null model|numerator and denominator|comparison denominator|zero replacement|distance geometry|distance metric|environmental vectors|transformation", re.I),
    "STAT": re.compile(r"plot grammar|tree layout|palette|map extent|basemap|axis|axes|legend|panel order|display roles|annotation policy|taxonomy authority|duplicate policy|marker boundaries|record inclusion|read-layout|assembly grouping|plot roles", re.I),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_tsv(path: Path, expected_fields: list[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != expected_fields:
            raise ValueError(f"{path}: fields differ: {reader.fieldnames}")
        return list(reader)


def read_input_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def parse_list(raw: str, label: str) -> list:
    value = json.loads(raw)
    if not isinstance(value, list):
        raise ValueError(f"{label}: expected JSON list")
    return value


def validate(args: argparse.Namespace) -> None:
    input_root = args.input_root.resolve()
    audit_root = args.audit_root.resolve()
    source_root = args.source_root.resolve()
    provenance = {
        row["operation_id"]: row
        for row in read_input_tsv(input_root / "analysis-operation-provenance-v7.tsv")
        if row["action"] == "create_new"
    }
    catalog = {
        row["canonical_family"]: row
        for row in read_input_tsv(input_root / "analysis-family-catalog-v7.tsv")
        if row["action"] == "create_new"
    }
    op_path = audit_root / "operation-module-semantic-audit-v7.tsv"
    family_path = audit_root / "family-semantic-corrections-v7.tsv"
    ops = read_tsv(op_path, OP_FIELDS)
    families = read_tsv(family_path, FAMILY_FIELDS)
    if len(provenance) != 360 or len(catalog) != 137:
        raise ValueError("v7 input coverage is not 360 operations / 137 families")
    if len(ops) != 360 or len({r["operation_id"] for r in ops}) != 360:
        raise ValueError("audit must contain exactly 360 unique operation rows")
    if len(families) != 137 or len({r["canonical_family"] for r in families}) != 137:
        raise ValueError("audit must contain exactly 137 unique family rows")
    if [r["operation_id"] for r in ops] != sorted(provenance):
        raise ValueError("operation rows do not exactly cover sorted v7 create_new operations")
    if [r["canonical_family"] for r in families] != sorted(catalog):
        raise ValueError("family rows do not exactly cover sorted v7 create_new families")

    op_by_id = {r["operation_id"]: r for r in ops}
    for audit in ops:
        oid = audit["operation_id"]
        source_row = provenance[oid]
        if audit["status"] not in STATUSES:
            raise ValueError(f"{oid}: invalid status")
        if audit["current_module"] not in MODULES or audit["proposed_module"] not in MODULES:
            raise ValueError(f"{oid}: invalid module")
        if audit["canonical_family"] != source_row["canonical_family"]:
            raise ValueError(f"{oid}: family differs from v7")
        if audit["current_disposition"] != source_row["disposition"] or audit["current_action"] != source_row["action"]:
            raise ValueError(f"{oid}: current disposition/action differs from v7")
        if json.loads(audit["current_source_confirmed_parameters_json"]) != json.loads(source_row["source_confirmed_parameters"]):
            raise ValueError(f"{oid}: current source parameters differ from v7")
        expected_locator = f"{source_row['repo_root']}/{source_row['relative_path']}:{source_row['line_start']}-{source_row['line_end']}"
        if audit["source_locator"] != expected_locator:
            raise ValueError(f"{oid}: source locator differs from v7")
        source = source_root / source_row["repo_root"] / source_row["relative_path"]
        data = source.read_bytes()
        digest = sha256(data)
        if digest != source_row["content_sha256"] or digest != audit["source_sha256"]:
            raise ValueError(f"{oid}: source hash mismatch")
        lines = data.decode("utf-8").splitlines()
        start, end = int(source_row["line_start"]), int(source_row["line_end"])
        if start < 1 or end < start or end > len(lines):
            raise ValueError(f"{oid}: source bounds invalid")
        block = "\n".join(lines[start - 1:end]).encode("utf-8")
        if int(audit["source_line_count"]) != len(lines) or audit["locator_sha256"] != sha256(block):
            raise ValueError(f"{oid}: locator digest or line count mismatch")
        current_questions = parse_list(audit["current_author_questions_json"], oid)
        proposed_questions = parse_list(audit["proposed_author_questions_json"], oid)
        parse_list(audit["detected_categories_json"], oid)
        parse_list(audit["forbidden_question_hits_json"], oid)
        corrections = parse_list(audit["proposed_line_corrections_json"], oid)
        if current_questions != json.loads(source_row["author_input_needed"]):
            raise ValueError(f"{oid}: current questions differ from v7")
        for question in proposed_questions:
            if not isinstance(question, str):
                raise ValueError(f"{oid}: proposed question is not text")
            if FORBIDDEN[audit["proposed_module"]].search(question):
                raise ValueError(f"{oid}: proposed question retains unsupported cross-module category: {question}")
        for correction in corrections:
            if set(correction) != {"line_start", "line_end", "reason"}:
                raise ValueError(f"{oid}: malformed line correction")
            if not (1 <= correction["line_start"] <= correction["line_end"] <= len(lines)):
                raise ValueError(f"{oid}: corrected bounds invalid")
        if audit["status"] in {"reconcile", "block"} and not audit["unresolved_reason"]:
            raise ValueError(f"{oid}: unresolved status lacks reason")
        if audit["status"] == "confirmed" and audit["proposed_action"] != "retain":
            raise ValueError(f"{oid}: confirmed row must retain")

    for audit in families:
        name = audit["canonical_family"]
        source_row = catalog[name]
        if audit["status"] not in STATUSES:
            raise ValueError(f"{name}: invalid family status")
        if audit["current_module_scope"] != source_row["module_scope"]:
            raise ValueError(f"{name}: current module scope differs from v7")
        if audit["current_action"] != source_row["action"]:
            raise ValueError(f"{name}: current action differs from v7")
        if json.loads(audit["current_implementation_variants_json"]) != json.loads(source_row["implementation_variants"]):
            raise ValueError(f"{name}: current implementation variants differ from v7")
        if audit["current_execution_readiness"] != source_row["execution_readiness"] or audit["current_verification_status"] != source_row["verification_status"]:
            raise ValueError(f"{name}: current readiness/verification differs from v7")
        if json.loads(audit["current_blocked_by_json"]) != json.loads(source_row["blocked_by"]):
            raise ValueError(f"{name}: current blocked_by differs from v7")
        if audit["proposed_module_scope"] not in MODULE_SCOPES:
            raise ValueError(f"{name}: invalid proposed module scope")
        op_ids = parse_list(audit["operation_ids_json"], name)
        variants = json.loads(source_row["implementation_variants"])
        if op_ids != sorted(variants):
            raise ValueError(f"{name}: operation membership differs from v7 variants")
        if any(oid not in op_by_id or op_by_id[oid]["canonical_family"] != name for oid in op_ids):
            raise ValueError(f"{name}: operation membership disagrees with operation audit")
        expected_modules = [module for module in ("PREP", "VIZ", "STAT") if any(op_by_id[oid]["current_module"] == module for oid in op_ids)]
        if audit["proposed_module_scope"] != "/".join(expected_modules):
            raise ValueError(f"{name}: proposed module scope does not equal member modules")
        proposed_questions = parse_list(audit["proposed_author_questions_json"], name)
        if len(expected_modules) == 1:
            for question in proposed_questions:
                if FORBIDDEN[expected_modules[0]].search(question):
                    raise ValueError(f"{name}: proposed family question retains unsupported cross-module category")
        if audit["status"] in {"reconcile", "block"} and not audit["unresolved_reason"]:
            raise ValueError(f"{name}: unresolved family status lacks reason")

    op4945 = op_by_id["op-4945ee91687f81e8"]
    if not (op4945["status"] == "confirmed" and op4945["proposed_module"] == "PREP" and json.loads(op4945["proposed_author_questions_json"]) == []):
        raise ValueError("op-4945 deterministic resolution is missing")
    op140 = op_by_id["op-14059dccd7ee84b7"]
    expected_140 = [{"line_end": 187, "line_start": 152, "reason": "complete plotting expression; excludes upstream label mutation and downstream save call"}]
    if op140["status"] != "correct" or json.loads(op140["proposed_line_corrections_json"]) != expected_140:
        raise ValueError("op-14059 deterministic complete-VIZ correction is missing")
    op04c = op_by_id["op-04c391e6d9a181ce"]
    spans = [(r["line_start"], r["line_end"]) for r in json.loads(op04c["proposed_line_corrections_json"])]
    if op04c["proposed_action"] != "split_operation" or spans != [(583, 589), (597, 608)]:
        raise ValueError("op-04c deterministic two-child split is missing")
    community = next(r for r in families if r["canonical_family"] == "community-visualization-data-preparation")
    if community["status"] != "correct" or re.search(r"render|layer|scale|annotation", community["proposed_semantic_contract"], re.I):
        raise ValueError("community aggregation family still contains rendering language")

    summary = (audit_root / "operation-module-semantic-audit-v7-summary.md").read_text(encoding="utf-8")
    for filename, path in ((op_path.name, op_path), (family_path.name, family_path)):
        pattern = rf"`{re.escape(filename)}` SHA-256: `([0-9a-f]{{64}})`"
        match = re.search(pattern, summary)
        if not match or match.group(1) != sha256(path.read_bytes()):
            raise ValueError(f"summary hash mismatch for {filename}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--audit-root", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    try:
        validate(parser.parse_args())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print("PASS operations=360 families=137 source_hashes=360 source_bounds=360 cross_module_questions=0 known_corrections=4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
