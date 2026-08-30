#!/usr/bin/env python3
"""Validate O049 v9 candidate lineage and catalog reconciliation."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


GENERIC_SUMMARY = "Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."
GENERIC_EVIDENCE = "O049 strict survivor gate: blocked unresolved; semantic implementation facts are intentionally omitted."
O049_STOP = {
    "op-4a66843b28f690e0": "O048 exact bound ends with a ggplot continuation operator; safe extension reaches device-bound rendering code.",
    "op-7b0f778e3f304578": "O048 exact bound ends with an R native-pipe continuation; the claimed assignment is incomplete.",
    "op-7e2614ec9d1267b6": "O048 exact bound ends with a magrittr-pipe continuation; completion reaches a CSV write.",
}
PROV = "analysis-operation-provenance-v9-candidate.tsv"
CAT = "analysis-family-catalog-v9-candidate.tsv"


def read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compact(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def status(readiness: str) -> str:
    return {"ready": "candidate_source_verified", "review_required": "candidate_author_review_required", "blocked": "candidate_blocked_author_input"}[readiness]


def validate(args: argparse.Namespace) -> tuple[Counter[str], Counter[str], Counter[str]]:
    inp, aud, cand, src = (args.input_root.resolve(), args.audit_root.resolve(), args.candidate_root.resolve(), args.source_root.resolve())
    v8_fields, v8_rows = read(inp / "analysis-operation-provenance-v8.tsv")
    cat_fields, _ = read(inp / "analysis-family-catalog-v8.tsv")
    _, op_audit = read(aud / "survivor-operation-safety-audit-v8.tsv")
    _, fam_audit = read(aud / "survivor-family-semantic-audit-v8.tsv")
    out_fields, out_rows = read(cand / PROV)
    out_cat_fields, out_cat = read(cand / CAT)
    if out_fields != v8_fields or out_cat_fields != cat_fields:
        raise ValueError("candidate schema differs from v8")
    if len(v8_rows) != 416 or len(out_rows) != 416 or [r["operation_id"] for r in out_rows] != [r["operation_id"] for r in v8_rows]:
        raise ValueError("416-row lineage/order not preserved")
    if len(op_audit) != 147 or Counter(r["disposition"] for r in op_audit) != Counter({"retain": 53, "correct": 34, "block": 60}):
        raise ValueError("O048 operation closure/count mismatch")
    audit_by_id = {r["operation_id"]: r for r in op_audit}
    if len(audit_by_id) != 147 or set(audit_by_id) != {r["operation_id"] for r in v8_rows if r["action"] == "create_new"}:
        raise ValueError("O048 operation closure is not exact")
    fam_by_current = {r["current_family"]: r for r in fam_audit}
    audited_names = [r["proposed_family"] for r in fam_audit if r["disposition"] != "remove"]
    if len(fam_audit) != 67 or Counter(r["disposition"] for r in fam_audit) != Counter({"correct": 43, "remove": 24}):
        raise ValueError("O048 family closure/count mismatch")
    if len(audited_names) != 43 or len(set(audited_names)) != 43:
        raise ValueError("proposed family names are not 43 collision-free values")

    members: dict[str, list[dict[str, str]]] = defaultdict(list)
    for old, row in zip(v8_rows, out_rows):
        oid = row["operation_id"]
        # All 416 locators and content hashes remain attached to their original source.
        for key in ("source_unit", "source_unit_role", "initial_family", "repo_root", "relative_path", "repository_revision", "content_sha256", "tracked_state"):
            if row[key] != old[key]:
                raise ValueError(f"{oid}: lineage field changed: {key}")
        path = src / row["repo_root"] / row["relative_path"]
        data = path.read_bytes()
        if sha(data) != row["content_sha256"]:
            raise ValueError(f"{oid}: source hash mismatch")
        lines = data.decode("utf-8").splitlines()
        start, end = int(row["line_start"]), int(row["line_end"])
        if not (1 <= start <= end <= len(lines)):
            raise ValueError(f"{oid}: candidate bounds invalid")

        if old["action"] == "create_new":
            a = audit_by_id[oid]
            if a["disposition"] == "block" or oid in O049_STOP:
                expected_action = "blocked_unresolved"
            else:
                f = fam_by_current[a["current_family"]]
                expected = {
                    "canonical_family": f["proposed_family"],
                    "disposition": a["disposition"],
                    "action": "create_new",
                    "module": a["proposed_module"],
                    "line_start": a["proposed_line_start"],
                    "line_end": a["proposed_line_end"],
                    "operation_summary": a["proposed_summary"],
                    "source_confirmed_parameters": compact(json.loads(a["proposed_parameters_json"])),
                    "author_input_needed": compact(json.loads(a["proposed_questions_json"])),
                    "evidence_note": "O049 survivor reconciliation: " + ("exact O048 correction applied." if a["disposition"] == "correct" else "O048 exact block retained."),
                }
                for key, value in expected.items():
                    if row[key] != value:
                        raise ValueError(f"{oid}: O048 survivor field differs: {key}")
                if a["disposition"] == "retain" and (row["line_start"], row["line_end"]) != (old["line_start"], old["line_end"]):
                    raise ValueError(f"{oid}: retain bounds changed")
                members[row["canonical_family"]].append(row)
                continue
        elif old["action"] == "blocked_unresolved":
            expected_action = "blocked_unresolved"
        elif old["action"] == "excluded_nonanalysis":
            if row != old:
                raise ValueError(f"{oid}: excluded_nonanalysis row changed")
            continue
        else:
            raise ValueError(f"{oid}: unknown v8 action")

        # Blocked rows are deliberately identical and contain no source semantics.
        expected_block = {
            "canonical_family": "blocked-unresolved",
            "disposition": "blocked_unresolved",
            "action": expected_action,
            "operation_summary": GENERIC_SUMMARY,
            "source_confirmed_parameters": "{}",
            "author_input_needed": "[]",
            "evidence_note": (GENERIC_EVIDENCE if oid not in O049_STOP else GENERIC_EVIDENCE + " O049 stop: " + O049_STOP[oid]),
        }
        for key, value in expected_block.items():
            if row[key] != value:
                raise ValueError(f"{oid}: blocked semantic leakage or stale mapping in {key}")

    actions = Counter(r["action"] for r in out_rows)
    if actions != Counter({"create_new": 84, "blocked_unresolved": 327, "excluded_nonanalysis": 5}):
        raise ValueError(f"candidate action counts differ: {actions}")

    expected_names = sorted(
        r["proposed_family"] for r in fam_audit
        if r["disposition"] != "remove"
        and any(oid not in O049_STOP for oid in json.loads(r["survivor_operation_ids_json"]))
    )
    if len(out_cat) != 41 or [r["canonical_family"] for r in out_cat] != expected_names:
        raise ValueError("candidate catalog family set/order differs from O048")
    removed = {r["current_family"] for r in fam_audit if r["disposition"] == "remove"} | {"fungal-guild-annotated-phylogeny-visualization", "gaussian-physiological-response-analysis"}
    if removed & {r["canonical_family"] for r in out_cat}:
        raise ValueError("removed v8 family remains in catalog")
    for row in out_cat:
        family = row["canonical_family"]
        f = next(x for x in fam_audit if x["proposed_family"] == family and x["disposition"] != "remove")
        ops = sorted(members[family], key=lambda x: x["operation_id"])
        ids = [x["operation_id"] for x in ops]
        expected_ids = [oid for oid in json.loads(f["survivor_operation_ids_json"]) if oid not in O049_STOP]
        if ids != expected_ids:
            raise ValueError(f"{family}: survivor membership mismatch")
        variants = {
            x["operation_id"]: {
                "disposition": x["disposition"],
                "module": x["module"],
                "source_confirmed_parameters": json.loads(x["source_confirmed_parameters"]),
                "source_unit": x["source_unit"],
            }
            for x in ops
        }
        contract = "Apply the source-supported operation sequence: " + " | ".join(x["operation_summary"] for x in ops)
        questions = json.loads(f["proposed_questions_json"])
        blocked_by = json.loads(f["proposed_blocked_by_json"])
        if family == "community-ordination-and-permutation":
            questions = [q for q in questions if q != "Confirm nmds_trymax."]
            blocked_by = [q for q in blocked_by if q != "Confirm nmds_trymax."]
        expected = {
            "module_scope": f["proposed_module_scope"],
            "action": "create_new",
            "existing_skill": "",
            "source_units": ";".join(sorted({x["source_unit"] for x in ops})),
            "operation_count": str(len(ops)),
            "semantic_contract": contract,
            "implementation_variants": compact(variants),
            "author_input_needed": compact(questions),
            "execution_readiness": f["proposed_readiness"],
            "blocked_by": compact(blocked_by),
            "verification_status": status(f["proposed_readiness"]),
            "notes": "O049 candidate reconstructed exclusively from O048 strict survivors.",
        }
        for key, value in expected.items():
            if row[key] != value:
                raise ValueError(f"{family}: catalog field not exactly derived: {key}")
    return actions, Counter(r["disposition"] for r in op_audit), Counter(r["execution_readiness"] for r in out_cat)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--audit-root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    try:
        actions, dispositions, readiness = validate(parser.parse_args())
        print(f"PASS lineage=416 actions={dict(sorted(actions.items()))} operations=147 dispositions={dict(sorted(dispositions.items()))} o049_stops=3 families=41 readiness={dict(sorted(readiness.items()))} source_hashes=416 source_bounds=416")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
