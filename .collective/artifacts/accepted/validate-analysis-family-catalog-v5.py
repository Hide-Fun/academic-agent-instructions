#!/usr/bin/env python3
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ACC = ROOT / ".collective/artifacts/accepted"
GITHUB = Path("/Users/hidefungi2/Github")
PROV = ACC / "analysis-operation-provenance-v5.tsv"
CAT = ACC / "analysis-family-catalog-v5.tsv"
V4 = ACC / "analysis-operation-provenance-v4.tsv"
INITIAL = ACC / "analysis-family-catalog.tsv"
INDEX = ACC / "analysis-source-provenance-index.tsv"
PF = "operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF = "canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
ACTIONS = {"create_new", "reuse_existing", "blocked_unresolved", "excluded_nonanalysis"}
DISPOSITIONS = {"keep", "split", "merge", "rename", "reuse_existing", "exclude_nonanalysis", "blocked_unresolved"}
MODULES = {"PREP", "VIZ", "STAT"}
ROLES = {"primary", "split_component", "synthetic_addition"}
ORDER = {"PREP": 0, "VIZ": 1, "STAT": 2}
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
    provenance = read(PROV, PF); catalog = read(CAT, CF); v4 = read(V4, PF); initial = read(INITIAL)
    index = {(row["repo_root"], row["relative_path"]): row for row in read(INDEX)}
    units = [unit for row in initial for unit in row["source_units"].split(";") if unit]
    if len(units) != 370 or len(set(units)) != 370:
        fail("initial unit cardinality")
    if [row["operation_id"] for row in provenance] != sorted(row["operation_id"] for row in provenance):
        fail("provenance sort")
    if len({row["operation_id"] for row in provenance}) != len(provenance):
        fail("duplicate operation id")
    if [row["canonical_family"] for row in catalog] != sorted(row["canonical_family"] for row in catalog):
        fail("catalog sort")

    primary = [row for row in provenance if row["source_unit_role"] == "primary"]
    synthetic = [row for row in provenance if row["source_unit_role"] == "synthetic_addition"]
    splits = [row for row in provenance if row["source_unit_role"] == "split_component"]
    if Counter(row["source_unit"] for row in primary) != Counter(units):
        fail("one primary per initial source unit")
    if {(row["operation_id"], row["source_unit"]) for row in primary} != {(row["operation_id"], row["source_unit"]) for row in v4 if row["source_unit_role"] == "primary"}:
        fail("primary lineage changed")
    if len(synthetic) != 3 or {(row["operation_id"], row["source_unit"]) for row in synthetic} != {(row["operation_id"], row["source_unit"]) for row in v4 if row["source_unit_role"] == "synthetic_addition"}:
        fail("synthetic lineage changed")
    v4_split_ids = {row["operation_id"] for row in v4 if row["source_unit_role"] == "split_component"}
    v5_split_ids = {row["operation_id"] for row in splits}
    if not v4_split_ids <= v5_split_ids or len(v5_split_ids - v4_split_ids) != 8 or len(splits) != 42:
        fail("v5 split accounting")
    primary_ids = {row["source_unit"]: row["operation_id"] for row in primary}
    for row in splits:
        if f"split_component_of={primary_ids[row['source_unit']]}" not in row["evidence_note"]:
            fail(f"unlinked split {row['operation_id']}")

    for row in provenance:
        operation_id = row["operation_id"]
        if row["action"] not in ACTIONS or row["disposition"] not in DISPOSITIONS or row["module"] not in MODULES or row["source_unit_role"] not in ROLES:
            fail(f"vocabulary {operation_id}")
        if ";" in row["canonical_family"] or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["canonical_family"]):
            fail(f"family name {operation_id}")
        params = js(row["source_confirmed_parameters"], dict, operation_id + ".params")
        questions = js(row["author_input_needed"], list, operation_id + ".questions")
        if row["action"] == "blocked_unresolved" and (params or row["operation_summary"] != GENERIC_BLOCKED):
            fail(f"blocked fact leakage {operation_id}")
        if row["action"] == "excluded_nonanalysis" and (params or questions or row["operation_summary"] != GENERIC_EXCLUDED):
            fail(f"excluded fact leakage {operation_id}")
        path = GITHUB / row["repo_root"] / row["relative_path"]
        if not path.is_file() or path.is_symlink():
            fail(f"path {operation_id}")
        try:
            start, end = int(row["line_start"]), int(row["line_end"])
        except ValueError:
            fail(f"bounds type {operation_id}")
        if start < 1 or end < start or end > len(path.read_bytes().splitlines()):
            fail(f"bounds {operation_id}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["content_sha256"]:
            fail(f"hash {operation_id}")
        record = index.get((row["repo_root"], row["relative_path"]))
        if record:
            if (row["repository_revision"], row["content_sha256"], row["tracked_state"]) != (record["repository_revision"], record["content_sha256"], record["tracked_state"]):
                fail(f"index provenance {operation_id}")
        else:
            repo = GITHUB / row["repo_root"]
            tracked = "tracked" if subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", row["relative_path"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0 else "untracked"
            if row["repository_revision"] != git(["rev-parse", "HEAD"], repo) or row["tracked_state"] != tracked:
                fail(f"derived provenance {operation_id}")

    by_id = {row["operation_id"]: row for row in provenance}

    # O034-1: four exact comparison atoms.
    compare_rows = [row for row in provenance if row["source_unit"] == "compare_claident_results::read-count-concordance" and row["action"] == "create_new"]
    if {(row["module"], row["line_start"], row["line_end"]) for row in compare_rows} != {("PREP", "12", "22"), ("PREP", "24", "24"), ("PREP", "26", "34"), ("PREP", "36", "38")}:
        fail("comparison atomization")

    # O034-2 and 3: summaries and parameters contain only executed facts.
    track = by_id["op-315dadf584c4d2b9"]
    track_params = js(track["source_confirmed_parameters"], dict, "track params")
    if track_params.get("file_selection_regex") != "2025.+" or track_params.get("record_date_filter") is not False or "date filter" in track["operation_summary"].lower():
        fail("track regex/date semantics")
    evigene = by_id["op-4dde89e7853fddce"]
    evigene_params = js(evigene["source_confirmed_parameters"], dict, "EvidentialGene params")
    if evigene_params != {"MAXMEM": 500000, "NCPU": 100, "idprefix": "OpEVm"} or re.search(r"identity|coverage", evigene["operation_summary"], re.I):
        fail("EvidentialGene explicit settings")

    # O034-4: UMAP STAT, metadata PREP, VIZ; family must block.
    umap_rows = [row for row in provenance if row["source_unit"] == "omf_genome_analysis::orthogroup-summary" and row["canonical_family"] == "orthogroup-umap-visualization" and row["action"] == "create_new"]
    if {(row["module"], row["line_start"], row["line_end"]) for row in umap_rows} != {("STAT", "210", "210"), ("PREP", "212", "218"), ("VIZ", "220", "230")}:
        fail("UMAP module atomization")

    # O034-5: temporal turnover has four distinct operations.
    temporal_rows = [row for row in provenance if row["source_unit"] == "temporal_turnover_of_sceptridium::reference-group-aggregation" and row["action"] == "create_new"]
    if {(row["canonical_family"], row["line_start"], row["line_end"]) for row in temporal_rows} != {
        ("community-presence-absence-preparation", "48", "56"),
        ("community-richness-extrema-audit", "58", "59"),
        ("community-feature-label-normalization", "63", "66"),
        ("community-feature-label-normalization", "68", "70"),
    }:
        fail("temporal preprocessing atomization")

    # O034-6: metadata and aggregation blocks exclude I/O.
    fungal_rows = [row for row in provenance if row["source_unit"] == "biogeo_monotropoideae::composition-barplot" and row["action"] == "create_new"]
    if {(row["canonical_family"], row["line_start"], row["line_end"]) for row in fungal_rows} != {("fungal-community-metadata-assembly", "47", "58"), ("fungal-community-composition", "66", "69")}:
        fail("fungal metadata/aggregation atomization")

    # O034-7: one factual lineage plus one non-factual alias.
    camera_rows = [row for row in provenance if row["source_unit"] == "pollination_of_Smilax_nervomarginata::grouped-summary" and row["action"] == "create_new"]
    if {(row["line_start"], row["line_end"]) for row in camera_rows} != {("271", "284"), ("286", "290")}:
        fail("camera outlier atomization")
    alias = by_id["op-d3b4dc344cdd613d"]
    if alias["action"] != "blocked_unresolved" or "lineage_alias_of=op-502fed2d7abbc31e" not in alias["evidence_note"]:
        fail("camera lineage alias")

    excluded = [row for row in provenance if row["action"] == "excluded_nonanalysis"]
    if len(excluded) != 5:
        fail("excluded count")

    eligible = [row for row in provenance if row["action"] == "create_new"]
    groups = defaultdict(list)
    for row in eligible:
        groups[row["canonical_family"]].append(row)
    if set(groups) != {row["canonical_family"] for row in catalog}:
        fail("family parity")
    all_operations = {row["operation_id"]: row for row in provenance}
    for family_row in catalog:
        family = family_row["canonical_family"]; variants = groups[family]
        modules = sorted({row["module"] for row in variants}, key=ORDER.get)
        if family_row["action"] != "create_new" or family_row["existing_skill"] or family_row["module_scope"].split("/") != modules:
            fail(f"catalog vocabulary/modules {family}")
        questions = js(family_row["author_input_needed"], list, family + ".questions")
        blocked = js(family_row["blocked_by"], list, family + ".blocked")
        implementations = js(family_row["implementation_variants"], dict, family + ".impl")
        ids = {row["operation_id"] for row in variants}
        if set(implementations) != ids or int(family_row["operation_count"]) != len(ids):
            fail(f"variant count {family}")
        if family_row["source_units"].split(";") != sorted({row["source_unit"] for row in variants}):
            fail(f"source count {family}")
        expected_questions = sorted({question for row in variants for question in json.loads(row["author_input_needed"])})
        if questions != expected_questions:
            fail(f"question parity {family}")
        if "STAT" in modules and questions:
            expected_readiness = "blocked"
        elif questions:
            expected_readiness = "review_required"
        else:
            expected_readiness = "ready"
        if family_row["execution_readiness"] != expected_readiness or blocked != (questions if expected_readiness == "blocked" else []):
            fail(f"readiness {family}")
        for operation_id, variant in implementations.items():
            operation = all_operations[operation_id]
            expected = {"disposition": operation["disposition"], "module": operation["module"], "source_confirmed_parameters": json.loads(operation["source_confirmed_parameters"]), "source_unit": operation["source_unit"]}
            if variant != expected or operation["action"] != "create_new":
                fail(f"implementation parity {operation_id}")
        if re.search(r"(?:/Users/|\.(?:csv|tsv|xlsx|pdf|png|r|py|sh)\b|\b(?:Figure|panel|workbook|repository identifier)\b)", family + " " + family_row["semantic_contract"], re.I):
            fail(f"context leakage {family}")

    umap_family = next(row for row in catalog if row["canonical_family"] == "orthogroup-umap-visualization")
    if umap_family["module_scope"] != "PREP/VIZ/STAT" or umap_family["execution_readiness"] != "blocked":
        fail("UMAP family readiness")
    if any(row["action"] == "reuse_existing" for row in provenance + catalog):
        fail("reuse remains")

    print(
        f"PASS primary={len(primary)} synthetic={len(synthetic)} split_components={len(splits)} "
        f"provenance_rows={len(provenance)} catalog_families={len(catalog)} "
        f"provenance_actions={dict(sorted(Counter(row['action'] for row in provenance).items()))} "
        f"catalog_actions={dict(sorted(Counter(row['action'] for row in catalog).items()))}"
    )


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print("FAIL " + str(error), file=sys.stderr)
        raise SystemExit(1)
