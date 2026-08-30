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
PROV = ACC / "analysis-operation-provenance-v4.tsv"
CAT = ACC / "analysis-family-catalog-v4.tsv"
V3 = ACC / "analysis-operation-provenance-v3.tsv"
INITIAL = ACC / "analysis-family-catalog.tsv"
INDEX = ACC / "analysis-source-provenance-index.tsv"
PF = "operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF = "canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
ACTIONS = {"create_new", "reuse_existing", "blocked_unresolved", "excluded_nonanalysis"}
DISPOSITIONS = {"keep", "split", "merge", "rename", "reuse_existing", "exclude_nonanalysis", "blocked_unresolved"}
MODULES = {"PREP", "VIZ", "STAT"}
ROLES = {"primary", "split_component", "synthetic_addition"}
ORDER = {"PREP": 0, "VIZ": 1, "STAT": 2}
GENERIC = "Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."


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
    provenance = read(PROV, PF)
    catalog = read(CAT, CF)
    v3 = read(V3, PF)
    initial = read(INITIAL)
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
        fail("one primary per initial unit")
    v3_primary = {(row["operation_id"], row["source_unit"]) for row in v3 if row["source_unit_role"] == "primary"}
    if {(row["operation_id"], row["source_unit"]) for row in primary} != v3_primary:
        fail("primary identity changed")
    v3_synthetic = {(row["operation_id"], row["source_unit"]) for row in v3 if row["source_unit_role"] == "synthetic_addition"}
    if len(synthetic) != 3 or {(row["operation_id"], row["source_unit"]) for row in synthetic} != v3_synthetic:
        fail("synthetic identity")
    old_splits = {row["operation_id"] for row in v3 if row["source_unit_role"] == "split_component"}
    new_splits = {row["operation_id"] for row in splits}
    if not old_splits <= new_splits or len(new_splits - old_splits) != 5 or len(splits) != 34:
        fail("v4 split accounting")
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
        js(row["author_input_needed"], list, operation_id + ".questions")
        if row["action"] == "blocked_unresolved" and (params or row["operation_summary"] != GENERIC):
            fail(f"blocked fact leakage {operation_id}")
        path = GITHUB / row["repo_root"] / row["relative_path"]
        if not path.is_file() or path.is_symlink():
            fail(f"path {operation_id}")
        try:
            start, end = int(row["line_start"]), int(row["line_end"])
        except ValueError:
            fail(f"bounds type {operation_id}")
        line_count = len(path.read_bytes().splitlines())
        if start < 1 or end < start or end > line_count:
            fail(f"bounds {operation_id} {start}-{end}/{line_count}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["content_sha256"]:
            fail(f"hash {operation_id}")
        record = index.get((row["repo_root"], row["relative_path"]))
        if record:
            observed = (row["repository_revision"], row["content_sha256"], row["tracked_state"])
            expected = (record["repository_revision"], record["content_sha256"], record["tracked_state"])
            if observed != expected:
                fail(f"index provenance {operation_id}")
        else:
            repo = GITHUB / row["repo_root"]
            tracked = "tracked" if subprocess.run(
                ["git", "-C", str(repo), "ls-files", "--error-unmatch", row["relative_path"]],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode == 0 else "untracked"
            if row["repository_revision"] != git(["rev-parse", "HEAD"], repo) or row["tracked_state"] != tracked:
                fail(f"derived provenance {operation_id}")

    by_id = {row["operation_id"]: row for row in provenance}
    tree = by_id["op-d20da573ad65da04"]
    if tree["action"] != "create_new" or tree["canonical_family"] != "unfiltered-support-scientific-name-tree-visualization":
        fail("tree reuse not revoked")
    tree_params = js(tree["source_confirmed_parameters"], dict, "tree params")
    if tree_params.get("node_support_behavior") != "unfiltered source label text" or "support_thresholds" in tree_params:
        fail("tree support behavior")
    if any(row["action"] == "reuse_existing" for row in provenance) or any(row["action"] == "reuse_existing" for row in catalog):
        fail("reuse remains")
    if any(row["existing_skill"] for row in catalog):
        fail("existing Skill binding remains")

    epsilon = by_id["op-e46dd836a1a51255"]
    if epsilon["action"] != "blocked_unresolved" or epsilon["source_confirmed_parameters"] != "{}":
        fail("unsupported epsilon component")

    pcoa = by_id["op-2152d9b8fd3f3d20"]
    if (pcoa["module"], pcoa["relative_path"], pcoa["line_start"], pcoa["line_end"]) != ("STAT", "scripts/community_analysis_helpers.R", "1980", "2098"):
        fail("PCoA locator")
    if js(pcoa["source_confirmed_parameters"], dict, "pcoa params").get("correction") != "cailliez":
        fail("PCoA correction")

    distance = by_id["op-a1bdb3b8e626cdaf"]
    if (distance["module"], distance["relative_path"], distance["line_start"], distance["line_end"]) != ("PREP", "script/02_fungal_community.R", "430", "448"):
        fail("community distance locator")
    branches = js(distance["source_confirmed_parameters"], dict, "distance params").get("distance_branches")
    if branches != ["bray", "binary_jaccard", "weighted_unifrac", "unweighted_unifrac"]:
        fail("community distance branches")

    audit_rows = [row for row in provenance if row["source_unit"] == "time_course_isotope_of_sceptridium::normality-test" and row["action"] == "create_new"]
    audit_blocks = {(row["source_unit_role"], row["module"], row["line_start"], row["line_end"]) for row in audit_rows}
    if audit_blocks != {("primary", "PREP", "107", "130"), ("split_component", "STAT", "131", "142")}:
        fail("pre-experimental module split")
    if {row["canonical_family"] for row in audit_rows} != {"pre-experimental-isotope-distribution-audit"}:
        fail("pre-experimental family")

    simulation = by_id["op-85b8295f7848997c"]
    simulation_params = js(simulation["source_confirmed_parameters"], dict, "simulation params")
    if simulation_params.get("mu_auto") != 0 or simulation_params.get("sigma_myco") != 1 or simulation_params.get("sigma_ratio_definition") != "sd_auto / sd_myco":
        fail("simulation baselines or ratio")

    guild = by_id["op-4a66843b28f690e0"]
    if (guild["line_start"], guild["line_end"]) != ("99", "146"):
        fail("guild tree locator")
    guild_params = js(guild["source_confirmed_parameters"], dict, "guild params")
    if guild_params.get("node_support_layer") is not False or guild_params.get("layers") != ["guild-colored tip points", "guild-colored aligned tip labels", "tree scale"]:
        fail("guild tree grammar")
    if re.search(r"support-aware|support-label", guild["operation_summary"] + " " + guild["author_input_needed"], re.I):
        fail("guild support overclaim")

    challenged_blocked = {
        "op-2f985d3cb1925966", "op-3b6c17afb2f35fc6", "op-4b8bbffa66f47019",
        "op-55e729515c39b09e", "op-5f76297a534b1e07", "op-919bc983b3fc1567",
        "op-ac664d1cbc804aac", "op-e75037c0660907a8", "op-f50c3cacacd60605",
        "op-f6aef7873bbb7e03", "op-39c3a52c7a6d8459", "op-d208af20bdb80230",
        "op-0f6d9022ca32a715", "op-dc090c438db49640", "op-ffe7a45ebc430304",
    }
    if any(by_id[operation_id]["action"] != "blocked_unresolved" for operation_id in challenged_blocked):
        fail("fresh-challenge unsupported row remains eligible")

    concordance_rows = [row for row in provenance if row["source_unit"] == "compare_claident_results::read-count-concordance" and row["action"] == "create_new"]
    if {(row["module"], row["line_start"], row["line_end"]) for row in concordance_rows} != {("PREP", "7", "20"), ("PREP", "24", "39")}:
        fail("FASTA concordance split")
    lineplot_params = js(by_id["op-85a64d3ce505cca9"]["source_confirmed_parameters"], dict, "lineplot params")
    if lineplot_params != {"x": "sigma_ratio", "y": "reject_rate"}:
        fail("simulation plot mappings")
    for operation_id in ("op-619ed4bd0e5d9f62", "op-bab23fd89d375214", "op-bfc4054417d57b06", "op-fed44b9303368530", "op-59f4afb4c9e35d5b"):
        if by_id[operation_id]["module"] != "PREP":
            fail(f"fresh-challenge PREP boundary {operation_id}")
    if {by_id[operation_id]["canonical_family"] for operation_id in ("op-502fed2d7abbc31e", "op-d3b4dc344cdd613d")} != {"camera-event-interval-outlier-filtering"}:
        fail("camera interval duplicate reconciliation")

    occurrence_params = js(by_id["op-0e886aaae9f4fa8a"]["source_confirmed_parameters"], dict, "occurrence params")
    if occurrence_params.get("point_geometry") != "longitude_latitude_columns" or occurrence_params.get("coordinate_crs") != 4326:
        fail("ordinary occurrence point geometry")
    if by_id["op-71d78f166ffa91e1"]["canonical_family"] != "genome-family-scope-summary":
        fail("genome family summary")
    orthogroup_rows = [row for row in provenance if row["source_unit"] == "omf_genome_analysis::orthogroup-summary" and row["action"] == "create_new"]
    orthogroup_blocks = {(row["canonical_family"], row["module"], row["line_start"], row["line_end"]) for row in orthogroup_rows}
    if orthogroup_blocks != {
        ("orthogroup-count-matrix-preparation", "PREP", "201", "209"),
        ("orthogroup-umap-visualization", "PREP", "210", "218"),
        ("orthogroup-umap-visualization", "VIZ", "220", "230"),
    }:
        fail("orthogroup matrix/embedding split")
    track_params = js(by_id["op-315dadf584c4d2b9"]["source_confirmed_parameters"], dict, "track params")
    if track_params.get("file_selection_regex") != "2025.+" or track_params.get("date_filter") is not False:
        fail("track regex semantics")
    waypoint_params = js(by_id["op-557606e49104ed36"]["source_confirmed_parameters"], dict, "waypoint params")
    if waypoint_params.get("date_time_interval") != ["2025-09-30", "2025-10-04"] or waypoint_params.get("timezone_argument_specified") is not False:
        fail("waypoint source variant")
    if by_id["op-b5441cb3e0fb02a2"]["canonical_family"] != "habitat-screening-helper-preparation":
        fail("habitat helper boundary")
    baseline = by_id["op-8e6bb531bbd03814"]
    if baseline["canonical_family"] != "ancestral-state-artifact-audit" or (baseline["line_start"], baseline["line_end"]) != ("56", "319"):
        fail("ASR artifact audit")
    transition_rows = [row for row in provenance if row["source_unit"] == "mycoheterotrophy_in_calypsoinae::transition-model-comparison" and row["action"] == "create_new"]
    if {(row["module"], row["line_start"], row["line_end"]) for row in transition_rows} != {("STAT", "40", "178"), ("VIZ", "179", "204")}:
        fail("transition sensitivity split")
    wgcna_params = js(by_id["op-3f24b4e938d5054b"]["source_confirmed_parameters"], dict, "WGCNA params")
    required_wgcna = {"top_variable_genes_max": 5000, "power": 6, "network_type": "signed", "tom_type": "signed", "min_module_size": 30, "reassign_threshold": 0, "merge_cut_height": 0.25, "pam_respects_dendro": False}
    if any(wgcna_params.get(key) != value for key, value in required_wgcna.items()):
        fail("WGCNA fixed parameters")
    seasonal_params = js(by_id["op-7802ba6432e62ff6"]["source_confirmed_parameters"], dict, "seasonal model params")
    if len(seasonal_params.get("responses", [])) != 6 or seasonal_params.get("missing_action") != "na.fail" or "overwritten" not in seasonal_params.get("source_defect", ""):
        fail("seasonal model parameters or source defect")
    epsilon_params = js(by_id["op-a636e76264393cc7"]["source_confirmed_parameters"], dict, "seasonal epsilon params")
    if epsilon_params.get("season_views") != ["Jan.", "Aug."] or epsilon_params.get("label_offsets") != {"x": 1, "y": 1.2}:
        fail("seasonal epsilon grammar")
    evigene_params = js(by_id["op-4dde89e7853fddce"]["source_confirmed_parameters"], dict, "EvidentialGene params")
    if (evigene_params.get("NCPU"), evigene_params.get("MAXMEM"), evigene_params.get("idprefix")) != (100, 500000, "OpEVm") or evigene_params.get("identity_threshold_explicit") is not False:
        fail("EvidentialGene parameters")
    fastp_params = js(by_id["op-a6b32d9d81a12db4"]["source_confirmed_parameters"], dict, "fastp params")
    if (fastp_params.get("threads"), fastp_params.get("quality_threshold"), fastp_params.get("front_trim_r1"), fastp_params.get("front_trim_r2")) != (16, 15, 9, 9):
        fail("fastp parameters")
    trinity_params = js(by_id["op-6a2332a5dec59753"]["source_confirmed_parameters"], dict, "Trinity params")
    if len(trinity_params.get("tissue_pool_roles", [])) != 7 or trinity_params.get("strand_specific_library") != "FR" or trinity_params.get("max_memory") != "500G":
        fail("Trinity parameters")
    busco_params = js(by_id["op-b2d3340721ec3247"]["source_confirmed_parameters"], dict, "BUSCO params")
    if busco_params.get("lineages") != ["viridiplantae_odb10", "basidiomycota_odb10"] or busco_params.get("force") is not True:
        fail("BUSCO parameters")
    salmon_params = js(by_id["op-5f86cc4c027efe2c"]["source_confirmed_parameters"], dict, "Salmon params")
    if salmon_params.get("quantification_index") != "public transcript index" or not salmon_params.get("unused_quantification_index"):
        fail("Salmon index isolation")

    eligible = [row for row in provenance if row["action"] == "create_new"]
    groups = defaultdict(list)
    for row in eligible:
        groups[row["canonical_family"]].append(row)
    if set(groups) != {row["canonical_family"] for row in catalog}:
        fail("family parity")
    all_operations = {row["operation_id"]: row for row in provenance}
    for family_row in catalog:
        family = family_row["canonical_family"]
        variants = groups[family]
        modules = sorted({row["module"] for row in variants}, key=ORDER.get)
        if family_row["action"] != "create_new" or family_row["module_scope"].split("/") != modules:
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
            if family_row["execution_readiness"] != "blocked" or blocked != questions:
                fail(f"STAT readiness {family}")
        elif questions:
            if family_row["execution_readiness"] != "review_required" or blocked:
                fail(f"review readiness {family}")
        elif family_row["execution_readiness"] != "ready" or blocked:
            fail(f"ready family {family}")
        for operation_id, variant in implementations.items():
            operation = all_operations[operation_id]
            expected_variant = {
                "disposition": operation["disposition"],
                "module": operation["module"],
                "source_confirmed_parameters": json.loads(operation["source_confirmed_parameters"]),
                "source_unit": operation["source_unit"],
            }
            if variant != expected_variant or operation["action"] != "create_new":
                fail(f"implementation parity {operation_id}")
        leakage = family + " " + family_row["semantic_contract"]
        if re.search(r"(?:/Users/|\.(?:csv|tsv|xlsx|pdf|png|r|py|sh)\b|\b(?:Figure|panel|workbook|repository identifier)\b)", leakage, re.I):
            fail(f"context leakage {family}")

    audit_family = next(row for row in catalog if row["canonical_family"] == "pre-experimental-isotope-distribution-audit")
    if audit_family["module_scope"] != "PREP/STAT":
        fail("audit family module scope")
    simulation_family = next(row for row in catalog if row["canonical_family"] == "heteroscedastic-regression-simulation")
    if simulation_family["execution_readiness"] != "blocked":
        fail("simulation readiness")
    if any(row["canonical_family"] == "scientific-name-phylogeny-rendering" for row in catalog):
        fail("obsolete reuse family remains")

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
