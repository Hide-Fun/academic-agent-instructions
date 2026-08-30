#!/usr/bin/env python3
"""Validate v11 active safety plus explicit blocked incomplete lineage."""

from __future__ import annotations

import argparse
import csv
import hashlib
import runpy
import sys
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--support-validator", type=Path, required=True)
    args = parser.parse_args()
    try:
        root = args.candidate_root.resolve()
        support = runpy.run_path(str(args.support_validator.resolve()), run_name="v9_safety_support")
        forbidden = support["forbidden"]
        incomplete = support["incomplete"]
        prov = rows(root / "analysis-operation-provenance-v11r3-candidate.tsv")
        active = [r for r in prov if r["action"] == "create_new"]
        if len(active) != 90:
            raise ValueError("active operation count differs")
        for row in active:
            path = args.source_root.resolve() / row["repo_root"] / row["relative_path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["content_sha256"]:
                raise ValueError(f"{row['operation_id']}: source content hash differs")
            source_lines = path.read_text(encoding="utf-8").splitlines()
            start, end = int(row["line_start"]), int(row["line_end"])
            if start < 1 or end < start or end > len(source_lines):
                raise ValueError(f"{row['operation_id']}: invalid locator bounds")
            block = "\n".join(source_lines[start - 1:end])
            bad = sorted(set(forbidden(path, block) + incomplete(block)))
            if bad:
                raise ValueError(f"{row['operation_id']}: unsafe or incomplete source block {bad}")
        blocked_ids = {
            "op-08ab9af3044d7243", "op-7c0203d7a5ea604d", "op-89d27b747cfc1c12",
            "op-b5e83d3d2e98b43c", "op-bccbcdf195718ea0", "op-d20da573ad65da04",
            "op-8fb79ac09b967568", "op-ed283dd4ce93c522", "opv3-712a1527795da6d6", "opv3-d8c9047949cd7312",
            "opv4-84885e44035d102e",
        }
        by_id = {r["operation_id"]: r for r in prov}
        if any(by_id[oid]["action"] != "blocked_unresolved" for oid in blocked_ids):
            raise ValueError("a mandatory semantic/safety block escaped")
        fixtures = [
            (Path("fixture.R"), 'cairo_pdf("x.pdf")\np <- ggplot(x)\ndev.off()'),
            (Path("fixture.sh"), "tool input.fastq > output.tsv"),
            (Path("fixture.sh"), "Rscript scripts/analysis.R"),
            (Path("fixture.R"), "x <- data %>%"),
            (Path("fixture.R"), "p <- ggplot(data) +"),
            (Path("fixture.R"), "source('helper.R')"),
        ]
        for path, text in fixtures:
            if not (forbidden(path, text) or incomplete(text)):
                raise ValueError(f"negative fixture escaped: {path}: {text}")
        active_children = [r for r in active if r["source_unit_role"] in {"split", "adjacent_source"}]
        if len(active_children) != 36:
            raise ValueError("active derived-lineage count differs")
        blocked_children = [r for r in prov if r["source_unit_role"] == "split_blocked"]
        if len(blocked_children) != 1:
            raise ValueError("blocked split-child count differs")
        blocked = blocked_children[0]
        blocked_path = args.source_root.resolve() / blocked["repo_root"] / blocked["relative_path"]
        if hashlib.sha256(blocked_path.read_bytes()).hexdigest() != blocked["content_sha256"]:
            raise ValueError("blocked dbRDA child source hash differs")
        blocked_lines = blocked_path.read_text(encoding="utf-8").splitlines()
        blocked_text = "\n".join(blocked_lines[int(blocked["line_start"]) - 1:int(blocked["line_end"])])
        if "unbalanced-delimiter" not in incomplete(blocked_text) or blocked["action"] != "blocked_unresolved":
            raise ValueError("unclosed dbRDA prefix is not blocked deterministically")
        print(f"PASS active_safe_bounds={len(active)} exact_active_hashes={len(active)} contained_split=35 adjacent_source=1 blocked_unclosed_prefix=1 mandatory_conflict_blocks={len(blocked_ids)} negative_fixtures={len(fixtures)}")
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

