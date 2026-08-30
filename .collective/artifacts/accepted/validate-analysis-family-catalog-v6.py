#!/usr/bin/env python3
"""Deterministic structural/static-source validator for accepted catalog v6."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ACC = ROOT / ".collective/artifacts/accepted"
GITHUB = Path("/Users/hidefungi2/Github")
PF = "operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF = "canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
AF = "canonical_family nearest_personal_skill_candidates intent_gate semantic_input_output_gate canonical_operations_interpretation_gate invariant_scope_boundary_gate parameter_branch_fit_gate catalog_action reuse_decision evidence".split()
GENERIC_BLOCKED = "Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."
GENERIC_EXCLUDED = "Source unit is classified as a non-analysis adapter and is excluded from executable family variants."


def fail(message):
    raise AssertionError(message)


def read(path, fields=None):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if fields and reader.fieldnames != fields:
            fail(f"wrong columns {path.name}")
        return list(reader)


def js(text, expected, where):
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        fail(f"invalid JSON {where}: {error}")
    if not isinstance(value, expected):
        fail(f"wrong JSON type {where}")
    if json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) != text:
        fail(f"noncanonical JSON {where}")
    return value


def git(args, cwd):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, default=DEFAULT_ACC)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    acc = args.artifact_dir
    source_acc = args.root / ".collective/artifacts/accepted"
    provenance = read(acc / "analysis-operation-provenance-v6.tsv", PF)
    catalog = read(acc / "analysis-family-catalog-v6.tsv", CF)
    audit = read(acc / "existing-skill-reuse-audit-v6.tsv", AF)
    v5 = read(source_acc / "analysis-operation-provenance-v5.tsv", PF)
    initial = read(source_acc / "analysis-family-catalog.tsv")
    index = {(row["repo_root"], row["relative_path"]): row for row in read(source_acc / "analysis-source-provenance-index.tsv")}
    units = [unit for row in initial for unit in row["source_units"].split(";") if unit]

    if len(units) != 370 or len(set(units)) != 370:
        fail("initial unit cardinality")
    if [row["operation_id"] for row in provenance] != sorted(row["operation_id"] for row in provenance):
        fail("provenance sort")
    if len({row["operation_id"] for row in provenance}) != len(provenance):
        fail("duplicate operation id")
    if [row["canonical_family"] for row in catalog] != sorted(row["canonical_family"] for row in catalog):
        fail("catalog sort")
    if [row["canonical_family"] for row in audit] != sorted(row["canonical_family"] for row in audit):
        fail("audit sort")

    primary = [row for row in provenance if row["source_unit_role"] == "primary"]
    synthetic = [row for row in provenance if row["source_unit_role"] == "synthetic_addition"]
    splits = [row for row in provenance if row["source_unit_role"] == "split_component"]
    if Counter(row["source_unit"] for row in primary) != Counter(units):
        fail("one primary per initial source unit")
    if len(primary) != 370 or len(synthetic) != 3 or len(splits) != 42:
        fail("role coverage")
    if {(row["operation_id"], row["source_unit"], row["source_unit_role"]) for row in provenance} != {(row["operation_id"], row["source_unit"], row["source_unit_role"]) for row in v5}:
        fail("v5 lineage changed")
    primary_ids = {row["source_unit"]: row["operation_id"] for row in primary}
    for row in splits:
        if f"split_component_of={primary_ids[row['source_unit']]}" not in row["evidence_note"]:
            fail(f"unlinked split {row['operation_id']}")

    for row in provenance:
        operation_id = row["operation_id"]
        params = js(row["source_confirmed_parameters"], dict, operation_id + ".params")
        questions = js(row["author_input_needed"], list, operation_id + ".questions")
        if row["action"] == "blocked_unresolved" and (params or row["operation_summary"] != GENERIC_BLOCKED):
            fail(f"blocked fact leakage {operation_id}")
        if row["action"] == "excluded_nonanalysis" and (params or questions or row["operation_summary"] != GENERIC_EXCLUDED):
            fail(f"excluded fact leakage {operation_id}")
        path = GITHUB / row["repo_root"] / row["relative_path"]
        if not path.is_file() or path.is_symlink():
            fail(f"path {operation_id}")
        start, end = int(row["line_start"]), int(row["line_end"])
        if start < 1 or end < start or end > len(path.read_bytes().splitlines()):
            fail(f"bounds {operation_id}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["content_sha256"]:
            fail(f"hash {operation_id}")
        record = index.get((row["repo_root"], row["relative_path"]))
        if record:
            expected = (record["repository_revision"], record["content_sha256"], record["tracked_state"])
            if (row["repository_revision"], row["content_sha256"], row["tracked_state"]) != expected:
                fail(f"index provenance {operation_id}")
        else:
            repo = GITHUB / row["repo_root"]
            tracked = "tracked" if subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", row["relative_path"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0 else "untracked"
            if row["repository_revision"] != git(["rev-parse", "HEAD"], repo) or row["tracked_state"] != tracked:
                fail(f"derived provenance {operation_id}")

    by_id = {row["operation_id"]: row for row in provenance}
    blocked_ids = {"op-0d608d4bd417c9e2", "op-6de1907f0b10714e", "op-0e4ea9c510a9beed", "op-c1b4aa8584cf2e9e"}
    if any(by_id[operation_id]["action"] != "blocked_unresolved" for operation_id in blocked_ids):
        fail("O036 blocked isolation")

    compare = [row for row in provenance if row["source_unit"] == "compare_claident_results::read-count-concordance" and row["action"] == "create_new"]
    expected_compare = {("op-2ea800c2af5e831a", "12", "22"), ("opv4-6b716750d3905340", "24", "24"), ("opv5-45c05437b8b271b2", "26", "34"), ("opv5-7c1a6d9df258c393", "36", "38")}
    if {(row["operation_id"], row["line_start"], row["line_end"]) for row in compare} != expected_compare:
        fail("comparison exact atoms")

    track = by_id["op-315dadf584c4d2b9"]
    if "portable waypoint date-window rule" in js(track["author_input_needed"], list, "track questions"):
        fail("unsupported track question")
    track_params = js(track["source_confirmed_parameters"], dict, "track params")
    if track_params.get("file_selection_regex") != "2025.+" or track_params.get("record_date_filter") is not False:
        fail("track regex semantics")

    evigene = by_id["op-4dde89e7853fddce"]
    if (evigene["line_start"], evigene["line_end"]) != ("163", "163"):
        fail("EvidentialGene atomic locator")
    if js(evigene["source_confirmed_parameters"], dict, "EvidentialGene params") != {"MAXMEM": 500000, "NCPU": 100, "debug": True, "logfile": True}:
        fail("EvidentialGene explicit invocation params")
    if js(evigene["author_input_needed"], list, "EvidentialGene questions") != ["accepted redundancy-reduction policy"]:
        fail("EvidentialGene question scope")
    if re.search(r"idprefix|tx2gene|publication|directory move", evigene["operation_summary"], re.I):
        fail("EvidentialGene mixed operation leakage")

    groups = defaultdict(list)
    for row in provenance:
        if row["action"] == "create_new":
            groups[row["canonical_family"]].append(row)
    if set(groups) != {row["canonical_family"] for row in catalog}:
        fail("family parity")
    order = {"PREP": 0, "VIZ": 1, "STAT": 2}
    for family_row in catalog:
        family = family_row["canonical_family"]
        variants = groups[family]
        modules = sorted({row["module"] for row in variants}, key=order.get)
        questions = js(family_row["author_input_needed"], list, family + ".questions")
        blocked = js(family_row["blocked_by"], list, family + ".blocked")
        implementations = js(family_row["implementation_variants"], dict, family + ".impl")
        ids = {row["operation_id"] for row in variants}
        if family_row["action"] != "create_new" or family_row["existing_skill"] or family_row["module_scope"].split("/") != modules:
            fail(f"catalog action/modules {family}")
        if set(implementations) != ids or int(family_row["operation_count"]) != len(ids):
            fail(f"variant count {family}")
        if family_row["source_units"].split(";") != sorted({row["source_unit"] for row in variants}):
            fail(f"source unit parity {family}")
        expected_questions = sorted({q for row in variants for q in json.loads(row["author_input_needed"])})
        if questions != expected_questions:
            fail(f"question parity {family}")
        readiness = "blocked" if "STAT" in modules and questions else ("review_required" if questions else "ready")
        if family_row["execution_readiness"] != readiness or blocked != (questions if readiness == "blocked" else []):
            fail(f"readiness {family}")
        for operation_id, variant in implementations.items():
            operation = by_id[operation_id]
            expected = {"disposition": operation["disposition"], "module": operation["module"], "source_confirmed_parameters": json.loads(operation["source_confirmed_parameters"]), "source_unit": operation["source_unit"]}
            if variant != expected:
                fail(f"implementation parity {operation_id}")

    compare_family = next(row for row in catalog if row["canonical_family"] == "bioinformatics-pipeline-output-comparison")
    fungal_family = next(row for row in catalog if row["canonical_family"] == "fungal-community-composition")
    track_family = next(row for row in catalog if row["canonical_family"] == "spatial-track-preparation")
    if compare_family["operation_count"] != "4" or compare_family["source_units"] != "compare_claident_results::read-count-concordance":
        fail("comparison family membership")
    if fungal_family["operation_count"] != "14" or "taxonomy-difference-export" in fungal_family["source_units"] or "sequence-export" in fungal_family["source_units"]:
        fail("fungal family membership")
    if "portable waypoint date-window rule" in track_family["author_input_needed"]:
        fail("track catalog question")

    catalog_families = {row["canonical_family"] for row in catalog if row["action"] == "create_new"}
    audit_families = [row["canonical_family"] for row in audit]
    if len(audit_families) != len(set(audit_families)) or set(audit_families) != catalog_families:
        fail("reuse audit family equality")
    gates = ["intent_gate", "semantic_input_output_gate", "canonical_operations_interpretation_gate", "invariant_scope_boundary_gate", "parameter_branch_fit_gate"]
    for row in audit:
        if not row["nearest_personal_skill_candidates"] or not row["evidence"] or any(not row[g] for g in gates):
            fail(f"empty reuse audit field {row['canonical_family']}")
        if any(row[g] not in {"pass", "partial", "fail"} for g in gates):
            fail(f"reuse gate vocabulary {row['canonical_family']}")
        all_pass = all(row[g] == "pass" for g in gates)
        if all_pass or row["catalog_action"] != "create_new" or row["reuse_decision"] != "not_reusable":
            fail(f"reuse decision mismatch {row['canonical_family']}")
        if row["nearest_personal_skill_candidates"] == "none":
            if not row["evidence"].startswith("deterministic-index:v1"):
                fail(f"missing indexed no-candidate reason {row['canonical_family']}")
        elif ".agents/skills/" not in row["evidence"] or "SKILL.md:" not in row["evidence"]:
            fail(f"missing concrete Skill evidence {row['canonical_family']}")

    actions = Counter(row["action"] for row in provenance)
    readiness = Counter(row["execution_readiness"] for row in catalog)
    if actions != Counter({"create_new": 361, "blocked_unresolved": 49, "excluded_nonanalysis": 5}):
        fail(f"action counts {dict(actions)}")
    print(
        f"PASS primary={len(primary)} synthetic={len(synthetic)} split_components={len(splits)} "
        f"provenance_rows={len(provenance)} catalog_families={len(catalog)} audit_families={len(audit)} "
        f"provenance_actions={dict(sorted(actions.items()))} catalog_readiness={dict(sorted(readiness.items()))}"
    )


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print("FAIL " + str(error), file=sys.stderr)
        raise SystemExit(1)
