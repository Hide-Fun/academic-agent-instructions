#!/usr/bin/env python3
"""Validate O064 lineage, adjacent-source, blocked-gap, and family closure."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--v9-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        root = args.candidate_root.resolve()
        v9 = rows(args.v9_root.resolve() / "analysis-operation-provenance-v9-candidate.tsv")
        prov = rows(root / "analysis-operation-provenance-v11r3-candidate.tsv")
        cat = rows(root / "analysis-family-catalog-v11r3-candidate.tsv")
        recon = rows(root / "atomic-family-reconciliation-v11r3.tsv")
        if len(v9) != 416 or len(prov) != 453:
            raise ValueError("416 base rows plus 37 explicit lineage rows were not preserved")
        old_by_id = {r["operation_id"]: r for r in v9}
        new_by_id = {r["operation_id"]: r for r in prov}
        if not set(old_by_id) < set(new_by_id) or len(set(new_by_id) - set(old_by_id)) != 37:
            raise ValueError("base lineage or split-child closure changed")
        immutable = ["source_unit", "source_unit_role", "initial_family", "repo_root", "relative_path", "line_start", "line_end", "repository_revision", "content_sha256", "tracked_state"]
        for oid, old in old_by_id.items():
            for field in immutable:
                if new_by_id[oid][field] != old[field]:
                    raise ValueError(f"{oid}: immutable evidence changed: {field}")
        old_active = {r["operation_id"] for r in v9 if r["action"] == "create_new"}
        base_recon = [r for r in recon if r["row_kind"] == "v9_active_operation"]
        child_recon = [r for r in recon if r["row_kind"] in {"synthetic_split_child", "adjacent_source_lineage", "blocked_split_child"}]
        if len(old_active) != 84 or len(base_recon) != 84 or {r["operation_id"] for r in base_recon} != old_active:
            raise ValueError("reconciliation is not the exact once-only 84-operation base closure")
        if len(child_recon) != 37 or {r["operation_id"] for r in child_recon} != set(new_by_id) - set(old_by_id):
            raise ValueError("synthetic split-child reconciliation differs")
        if len({r["operation_id"] for r in recon}) != len(recon):
            raise ValueError("duplicate reconciliation row")
        actions = Counter(r["action"] for r in prov)
        if actions != {"blocked_unresolved": 358, "create_new": 90, "excluded_nonanalysis": 5}:
            raise ValueError(f"unexpected actions: {actions}")
        active = [r for r in prov if r["action"] == "create_new"]
        active_families = {r["canonical_family"] for r in active}
        if len(cat) != 66 or {r["canonical_family"] for r in cat} != active_families:
            raise ValueError("catalog/provenance family closure differs")
        for family in cat:
            members = [r for r in active if r["canonical_family"] == family["canonical_family"]]
            if int(family["operation_count"]) != len(members):
                raise ValueError(f"{family['canonical_family']}: operation count differs")
            if family["module_scope"] != next(iter({r["module"] for r in members})) or len({r["module"] for r in members}) != 1:
                raise ValueError(f"{family['canonical_family']}: module scope is not atomic")
            variants = json.loads(family["implementation_variants"])
            if set(variants) != {r["operation_id"] for r in members}:
                raise ValueError(f"{family['canonical_family']}: variant closure differs")
        for row in prov:
            if row["action"] == "blocked_unresolved":
                if row["canonical_family"] != "blocked-unresolved" or row["source_confirmed_parameters"] != "{}" or row["author_input_needed"] != "[]":
                    raise ValueError(f"{row['operation_id']}: blocked row leaks contract facts")
        children = [r for r in prov if r["source_unit_role"] in {"split", "adjacent_source", "split_blocked"}]
        if len(children) != 37 or len({r["operation_id"] for r in children}) != 37:
            raise ValueError("derived lineage rows are not exact and unique")
        for child in children:
            marker = "parent_operation_id="
            if marker not in child["evidence_note"]:
                raise ValueError(f"{child['operation_id']}: parent lineage is absent")
            parent = child["evidence_note"].split(marker, 1)[1].split(";", 1)[0]
            if parent not in old_active or new_by_id[parent]["action"] != "blocked_unresolved":
                raise ValueError(f"{child['operation_id']}: parent is not a superseded v9 operation")
            parent_row = new_by_id[parent]
            contained = (child["repo_root"] == parent_row["repo_root"] and child["relative_path"] == parent_row["relative_path"] and
                         int(parent_row["line_start"]) <= int(child["line_start"]) <= int(child["line_end"]) <= int(parent_row["line_end"]))
            if child["source_unit_role"] == "split" and not contained:
                raise ValueError(f"{child['operation_id']}: split child exceeds parent without adjacent-source relation")
            if child["source_unit_role"] == "adjacent_source":
                note = child["evidence_note"]
                same_source = (child["repo_root"] == parent_row["repo_root"] and child["relative_path"] == parent_row["relative_path"] and
                               child["content_sha256"] == parent_row["content_sha256"] and child["repository_revision"] == parent_row["repository_revision"])
                if contained or not same_source or "relation=adjacent_source_expansion" not in note or "adjacent_extension=37-46" not in note:
                    raise ValueError(f"{child['operation_id']}: adjacent-source evidence is incomplete")
            if child["source_unit_role"] == "split_blocked" and (not contained or child["action"] != "blocked_unresolved"):
                raise ValueError(f"{child['operation_id']}: blocked split lineage is invalid")
        adjacent = [r for r in children if r["source_unit_role"] == "adjacent_source"]
        blocked_children = [r for r in children if r["source_unit_role"] == "split_blocked"]
        if len(adjacent) != 1 or (adjacent[0]["line_start"], adjacent[0]["line_end"]) != ("37", "53"):
            raise ValueError("expected adjacent-source classification lineage differs")
        if len(blocked_children) != 1 or (blocked_children[0]["line_start"], blocked_children[0]["line_end"], blocked_children[0]["module"]) != ("209", "227", "STAT"):
            raise ValueError("dbRDA locator-only blocked lineage differs")
        # Any substantive gap remains accounted by a blocked superseded parent; dbRDA additionally has an exact blocked child.
        child_parents = {r["evidence_note"].split("parent_operation_id=", 1)[1].split(";", 1)[0] for r in children}
        if any(new_by_id[parent]["action"] != "blocked_unresolved" for parent in child_parents):
            raise ValueError("substantive parent gap lacks blocked parent accounting")
        print(f"PASS base_lineage=416 contained_split=35 adjacent_source=1 blocked_split=1 total_lineage=453 v9_active_reconciled_once=84 active=90 blocked=358 excluded=5 families=66 exact_family_closure=66 parent_gap_accounting={len(child_parents)}")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

