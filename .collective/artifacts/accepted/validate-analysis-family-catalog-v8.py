#!/usr/bin/env python3
"""Deterministic structural, lineage, source, catalog, and reuse validator for v8."""
import argparse,csv,hashlib,json,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]; ACC=ROOT/".collective/artifacts/accepted"; GITHUB=Path("/Users/hidefungi2/Github")
PF="operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF="canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
AF="canonical_family strongest_candidate_skill strongest_candidate_basis plausible_nearest_candidates intent_gate semantic_input_output_gate canonical_operations_interpretation_gate invariant_scope_boundary_gate parameter_branch_fit_gate first_decisive_mismatch catalog_action reuse_decision selected_skill_contract_sha256 pair_matrix_sha256 evidence".split()
GB="Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."
GE="Source unit is classified as a non-analysis adapter and is excluded from executable family variants."
def fail(m):raise AssertionError(m)
def read(p,fields=None):
    with p.open(newline="",encoding="utf-8") as h:
        r=csv.DictReader(h,delimiter="\t")
        if fields and r.fieldnames!=fields:fail("wrong columns "+p.name)
        return list(r)
def js(s,t,w):
    v=json.loads(s)
    if not isinstance(v,t):fail("JSON type "+w)
    if json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))!=s:fail("noncanonical JSON "+w)
    return v
def git(a,c):return subprocess.check_output(["git","-C",str(c),*a],text=True).strip()

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--artifact-dir",type=Path,default=ACC);ap.add_argument("--root",type=Path,default=ROOT);a=ap.parse_args()
    src=a.root/".collective/artifacts/accepted"; p=read(a.artifact_dir/"analysis-operation-provenance-v8.tsv",PF); c=read(a.artifact_dir/"analysis-family-catalog-v8.tsv",CF); au=read(a.artifact_dir/"existing-skill-reuse-audit-v8.tsv",AF)
    initial=read(src/"analysis-family-catalog.tsv"); units=[u for r in initial for u in r["source_units"].split(";") if u]
    idx={(r["repo_root"],r["relative_path"]):r for r in read(src/"analysis-source-provenance-index.tsv")}
    if len(units)!=370 or len(set(units))!=370:fail("initial units")
    if [r["operation_id"] for r in p]!=sorted(r["operation_id"] for r in p):fail("provenance sort")
    if len({r["operation_id"] for r in p})!=len(p):fail("operation IDs")
    primary=[r for r in p if r["source_unit_role"]=="primary"];synthetic=[r for r in p if r["source_unit_role"]=="synthetic_addition"];splits=[r for r in p if r["source_unit_role"]=="split_component"]
    if Counter(r["source_unit"] for r in primary)!=Counter(units):fail("primary coverage")
    if (len(primary),len(synthetic),len(splits),len(p))!=(370,3,43,416):fail("role counts")
    pids={r["source_unit"]:r["operation_id"] for r in primary}
    for r in splits:
        if "split_component_of="+pids[r["source_unit"]] not in r["evidence_note"]:fail("split link "+r["operation_id"])
    for r in p:
        oid=r["operation_id"]; params=js(r["source_confirmed_parameters"],dict,oid); qs=js(r["author_input_needed"],list,oid)
        if r["action"]=="blocked_unresolved" and (r["disposition"]!="blocked_unresolved" or params or qs or r["operation_summary"]!=GB):fail("blocked leakage "+oid)
        if r["action"]=="excluded_nonanalysis" and (params or qs or r["operation_summary"]!=GE):fail("excluded leakage "+oid)
        path=GITHUB/r["repo_root"]/r["relative_path"]
        if not path.is_file() or path.is_symlink():fail("path "+oid)
        start,end=int(r["line_start"]),int(r["line_end"])
        if start<1 or end<start or end>len(path.read_bytes().splitlines()):fail("bounds "+oid)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r["content_sha256"]:fail("hash "+oid)
        rec=idx.get((r["repo_root"],r["relative_path"]))
        if rec:
            if (r["repository_revision"],r["content_sha256"],r["tracked_state"])!=(rec["repository_revision"],rec["content_sha256"],rec["tracked_state"]):fail("index "+oid)
        else:
            repo=GITHUB/r["repo_root"]; tracked="tracked" if subprocess.run(["git","-C",str(repo),"ls-files","--error-unmatch",r["relative_path"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0 else "untracked"
            if r["repository_revision"]!=git(["rev-parse","HEAD"],repo) or r["tracked_state"]!=tracked:fail("derived provenance "+oid)
    by={r["operation_id"]:r for r in p}; groups=defaultdict(list)
    for r in p:
        if r["action"]=="create_new":groups[r["canonical_family"]].append(r)
    if [r["canonical_family"] for r in c]!=sorted(r["canonical_family"] for r in c):fail("catalog sort")
    if set(groups)!={r["canonical_family"] for r in c}:fail("family parity")
    order={"PREP":0,"VIZ":1,"STAT":2}
    for fr in c:
        f=fr["canonical_family"]; vs=groups[f]; mods=sorted({r["module"] for r in vs},key=order.get); q=js(fr["author_input_needed"],list,f); bl=js(fr["blocked_by"],list,f); impl=js(fr["implementation_variants"],dict,f)
        if fr["action"]!="create_new" or fr["existing_skill"] or fr["module_scope"].split("/")!=mods:fail("catalog vocabulary "+f)
        if set(impl)!={r["operation_id"] for r in vs} or int(fr["operation_count"])!=len(vs):fail("variant count "+f)
        if fr["source_units"].split(";")!=sorted({r["source_unit"] for r in vs}):fail("source units "+f)
        eq=sorted({x for r in vs for x in json.loads(r["author_input_needed"])})
        if q!=eq:fail("question parity "+f)
        if "STAT" in mods and q: expected="blocked"
        elif q or fr["verification_status"]=="source_review_required":expected="review_required"
        else:expected="ready"
        if fr["execution_readiness"]!=expected or bl!=(q if expected=="blocked" else []):fail("readiness "+f)
        for oid,v in impl.items():
            r=by[oid]; ex={"disposition":r["disposition"],"module":r["module"],"source_confirmed_parameters":json.loads(r["source_confirmed_parameters"]),"source_unit":r["source_unit"]}
            if v!=ex:fail("implementation "+oid)
    # Four O042 corrections.
    if c[[r["canonical_family"] for r in c].index("community-visualization-data-preparation")]["semantic_contract"].startswith("Render"):fail("O042 community contract")
    if "op-04c391e6d9a181ce" in by or (by["op-04c391e6d9a181ce-a"]["line_start"],by["op-04c391e6d9a181ce-b"]["line_start"])!=("583","597"):fail("O042 split")
    if (by["op-14059dccd7ee84b7"]["line_start"],by["op-14059dccd7ee84b7"]["line_end"])!=("152","187"):fail("O042 plot")
    # Reuse must be filtered from complete O045 evidence and backed by all 27 pairs.
    complete={r["canonical_family"]:r for r in read(src/"existing-skill-reuse-audit-v7-complete.tsv")}; pairs=read(src/"existing-skill-reuse-pair-matrix-v7.tsv"); pairgroups=defaultdict(list)
    for r in pairs:pairgroups[r["canonical_family"]].append(r)
    if [r["canonical_family"] for r in au]!=sorted(r["canonical_family"] for r in au) or {r["canonical_family"] for r in au}!=set(groups):fail("audit equality")
    for r in au:
        f=r["canonical_family"]
        if len(pairgroups[f])!=27 or any(x["pair_decision"]!="not_reusable" for x in pairgroups[f]):fail("pair evidence "+f)
        if r["catalog_action"]!="create_new" or r["reuse_decision"]!="create_new":fail("reuse action "+f)
        for k in AF:
            if not r[k]:fail("audit empty "+f+"."+k)
        for k in AF:
            if k=="evidence" and f=="community-visualization-data-preparation":continue
            if r[k]!=complete[f][k]:fail("O045 derivation "+f+"."+k)
    actions=Counter(r["action"] for r in p); readiness=Counter(r["execution_readiness"] for r in c)
    if actions!=Counter({"blocked_unresolved":264,"create_new":147,"excluded_nonanalysis":5}):fail("action counts "+str(dict(actions)))
    print(f"PASS v8 catalog: primary={len(primary)} synthetic={len(synthetic)} split_components={len(splits)} provenance_rows={len(p)} catalog_families={len(c)} audit_families={len(au)} actions={dict(sorted(actions.items()))} readiness={dict(sorted(readiness.items()))}")

if __name__=="__main__":
    try:main()
    except (AssertionError,OSError,ValueError,json.JSONDecodeError,subprocess.CalledProcessError) as e:print("FAIL "+str(e),file=sys.stderr);raise SystemExit(1)
