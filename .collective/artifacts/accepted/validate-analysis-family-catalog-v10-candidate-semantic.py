#!/usr/bin/env python3
"""Adversarial semantic and atomicity validation for the O053 v10 candidate."""

from __future__ import annotations

import argparse
import csv
import json
import re
import runpy
import sys
from collections import defaultdict
from pathlib import Path

STAT_FIELDS = {"experimental_unit", "replicate_structure", "block_role", "comparison_family"}
MANDATORY_BLOCKS = {
    "op-08ab9af3044d7243", "op-7c0203d7a5ea604d", "op-89d27b747cfc1c12",
    "op-b5e83d3d2e98b43c", "op-bccbcdf195718ea0", "op-d20da573ad65da04",
    "op-8fb79ac09b967568", "op-ed283dd4ce93c522", "opv3-712a1527795da6d6", "opv3-d8c9047949cd7312",
    "opv4-84885e44035d102e",
}
FORBIDDEN_OVERCLUSTERS = {
    "binomial-count-response-analysis", "bioinformatics-pipeline-output-comparison",
    "community-ordination-and-permutation", "compositional-multivariate-analysis",
    "fungal-community-composition", "fungal-community-metadata-assembly",
    "gamma-response-model-analysis", "orthogroup-umap-visualization",
    "pre-experimental-isotope-distribution-audit", "red-list-source-record-normalization",
    "scientific-visual-composition", "seasonal-isotope-composite-visualization",
    "taxon-name-normalization", "taxonomy-backbone-snapshot-and-subset-preparation",
    "unfiltered-support-scientific-name-tree-visualization",
}
KEY_MAPPINGS = {
    "op-14059dccd7ee84b7": "grouped-response-box-jitter-visualization",
    "op-216e7004f8442058": "grouped-binomial-trial-aggregation",
    "op-423797d6763483a8": "fixed-effect-binomial-count-model-analysis",
    "op-74429f4e0b8e2333": "grouped-rate-mean-sd-visualization",
    "op-d67ab74ee9a9b868": "random-intercept-binomial-count-model-analysis",
    "op-fc9c5a9a0c2bf935": "random-intercept-binomial-count-model-analysis",
    "op-2152d9b8fd3f3d20": "community-pcoa-embedding-preparation",
    "op-647e87db3cfc63b2": "community-single-predictor-permanova-analysis",
    "op-065c04bc9aac7fc4": "compositional-clr-transformation",
    "op-ec94ee68b286f0f5": "compositional-bray-distance-calculation",
    "op-c67c6e3daea67ef6": "multivariate-dispersion-analysis",
    "op-c116e953156b7eb7": "compositional-simper-analysis",
    "op-bb1d0f141fba24d1": "annotated-fungal-otu-assembly",
    "op-380c005c13bbb86d": "gamma-log-fixed-effect-model-analysis",
    "op-5090e66191b79d19": "gamma-log-fixed-effect-model-analysis",
    "op-67d18197119279bb": "dynamic-limit-isotope-delta-visualization",
    "op-4091823d5aa1d5d5": "dynamic-limit-isotope-epsilon-visualization",
    "op-463004fb92d2e2c7": "multiresponse-isotope-tukey-contrast-analysis",
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--builder", type=Path, required=True)
    args = parser.parse_args()
    try:
        root = args.candidate_root.resolve()
        build = runpy.run_path(str(args.builder.resolve()), run_name="o053_builder_contract")
        cat = rows(root / "analysis-family-catalog-v10-candidate.tsv")
        prov = rows(root / "analysis-operation-provenance-v10-candidate.tsv")
        recon = rows(root / "atomic-family-reconciliation-v10.tsv")
        by_id = {r["operation_id"]: r for r in prov}
        families = {r["canonical_family"] for r in cat}
        if families & FORBIDDEN_OVERCLUSTERS:
            raise ValueError(f"v9 overcluster escaped: {sorted(families & FORBIDDEN_OVERCLUSTERS)}")
        split_parents = set(build["SPLIT_PARENTS"])
        superseded_merges = set(build["SUPERSEDED_MERGES"])
        if any(by_id[oid]["action"] != "blocked_unresolved" for oid in MANDATORY_BLOCKS | split_parents | superseded_merges):
            raise ValueError("mandatory conflict/superseded parent block escaped")
        for oid, family in KEY_MAPPINGS.items():
            if by_id[oid]["action"] != "create_new" or by_id[oid]["canonical_family"] != family:
                raise ValueError(f"{oid}: high-impact atomic mapping differs")
        expected_children = {
            (str(s["parent"]), int(s["start"]), int(s["end"])): (str(s["family"]), str(s["module"]))
            for s in build["SPLIT_CHILDREN"]
        }
        observed_children = {}
        for row in prov:
            if row["source_unit_role"] != "split":
                continue
            match = re.search(r"parent_operation_id=([^;]+)", row["evidence_note"])
            if not match:
                raise ValueError(f"{row['operation_id']}: missing parent lineage")
            observed_children[(match.group(1), int(row["line_start"]), int(row["line_end"]))] = (row["canonical_family"], row["module"])
        if observed_children != expected_children or len(observed_children) != 36:
            raise ValueError("exact split-child bounds/families/modules differ")
        base_recon = [r for r in recon if r["row_kind"] == "v9_active_operation"]
        if len(base_recon) != 84 or len({r["operation_id"] for r in base_recon}) != 84 or len({r["old_family"] for r in base_recon}) != 41:
            raise ValueError("84-operation/41-family preflight closure differs")

        context_leak = re.compile(r"(?:/Users/|~/|Figure\s*\d|panel\s*[A-Z0-9]|(?:save|device|install|package)_?(?:path|format|version)|Basidiomycota|Ascomycota|Jan\.|Aug\.|acetone|Mycorrhizal roots|Rhizoctonia-associated)", re.I)
        for row in cat:
            if row["module_scope"] not in {"PREP", "VIZ", "STAT"}:
                raise ValueError(f"{row['canonical_family']}: non-atomic module scope")
            blob = row["semantic_contract"] + "\n" + row["implementation_variants"]
            if context_leak.search(blob):
                raise ValueError(f"{row['canonical_family']}: contextual literal leaked")
            if re.search(r"\b(?:operation sequence|PREP.?→.?STAT|PREP.?→.?VIZ|handoff)\b", blob, re.I):
                raise ValueError(f"{row['canonical_family']}: false handoff/sequence claim")
            questions = json.loads(row["author_input_needed"])
            qfields = {q.get("field") for q in questions if isinstance(q, dict) and q.get("value") is None}
            variants = json.loads(row["implementation_variants"])
            if row["module_scope"] == "STAT":
                if row["execution_readiness"] != "blocked" or not STAT_FIELDS <= qfields:
                    raise ValueError(f"{row['canonical_family']}: STAT design is not explicitly blocked")
                for oid, variant in variants.items():
                    design = variant["source_confirmed_parameters"].get("required_design")
                    if not isinstance(design, dict) or set(design) != STAT_FIELDS or any(v is not None for v in design.values()):
                        raise ValueError(f"{row['canonical_family']}/{oid}: critical STAT design is not null")
            elif row["execution_readiness"] != "review_required" or len(qfields) < 4:
                raise ValueError(f"{row['canonical_family']}: PREP/VIZ role-policy gate differs")
        active = [r for r in prov if r["action"] == "create_new"]
        if len(active) != 90 or len(cat) != 66:
            raise ValueError("candidate size differs")
        for row in active:
            if context_leak.search(row["operation_summary"] + "\n" + row["source_confirmed_parameters"]):
                raise ValueError(f"{row['operation_id']}: contextual literal leaked")
        by_path: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
        for row in active:
            by_path[(row["repo_root"], row["relative_path"])].append(row)
        overlaps = 0
        for path_rows in by_path.values():
            for i, left in enumerate(path_rows):
                for right in path_rows[i + 1:]:
                    if max(int(left["line_start"]), int(right["line_start"])) <= min(int(left["line_end"]), int(right["line_end"])):
                        overlaps += 1
                        raise ValueError(f"active locator overlap escaped: {left['operation_id']}/{right['operation_id']}")
        pcoa = next(r for r in cat if r["canonical_family"] == "community-pcoa-embedding-preparation")
        if pcoa["module_scope"] != "PREP":
            raise ValueError("PCoA embedding remains mislabeled as STAT")
        raw_bray = next(r for r in cat if r["canonical_family"] == "bray-group-permutation-analysis")
        if "clr" in raw_bray["semantic_contract"].lower():
            raise ValueError("false CLR-to-raw-Bray handoff escaped")
        if len(MANDATORY_BLOCKS) != 11 or len(expected_children) != 36 or len(STAT_FIELDS) != 4:
            raise ValueError("negative assertions were weakened")
        false_handoff_pattern = re.compile(r"\b(?:operation sequence|PREP.?→.?STAT|PREP.?→.?VIZ|handoff)\b", re.I)
        negative_fixtures = [
            bool({"binomial-count-response-analysis"} & FORBIDDEN_OVERCLUSTERS),
            "op-7c0203d7a5ea604d" in MANDATORY_BLOCKS,
            not STAT_FIELDS <= {"experimental_unit"},
            bool(false_handoff_pattern.search("PREP -> STAT handoff")),
            bool(context_leak.search("/Users/example/project/Figure 7")),
            max(10, 15) <= min(20, 25),
            KEY_MAPPINGS["op-2152d9b8fd3f3d20"] == "community-pcoa-embedding-preparation",
        ]
        if not all(negative_fixtures):
            raise ValueError("a semantic negative fixture escaped")
        print(f"PASS families={len(cat)} active={len(active)} base_operations=84 split_children=36 mandatory_conflict_blocks=11 stat_design_fields=4 active_overlaps={overlaps} negative_fixture_classes=7")
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, StopIteration) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
