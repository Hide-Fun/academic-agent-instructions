#!/usr/bin/env python3
import csv, hashlib, json, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]; ACC=ROOT/".collective/artifacts/accepted"; GITHUB=Path("/Users/hidefungi2/Github")
PROV=ACC/"analysis-operation-provenance-v3.tsv"; CAT=ACC/"analysis-family-catalog-v3.tsv"; V2=ACC/"analysis-operation-provenance.tsv"; INITIAL=ACC/"analysis-family-catalog.tsv"; INDEX=ACC/"analysis-source-provenance-index.tsv"
PF="operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF="canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
ACTIONS={"create_new","reuse_existing","blocked_unresolved","excluded_nonanalysis"}; DISP={"keep","split","merge","rename","reuse_existing","exclude_nonanalysis","blocked_unresolved"}; MODULES={"PREP","VIZ","STAT"}; ROLES={"primary","split_component","synthetic_addition"}; ORDER={"PREP":0,"VIZ":1,"STAT":2}
GENERIC="Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."

def fail(x): raise AssertionError(x)
def read(path, fields=None):
    with path.open(newline="",encoding="utf-8") as f:
        rd=csv.DictReader(f,delimiter="\t")
        if fields and rd.fieldnames!=fields: fail(f"wrong columns {path.name}")
        return list(rd)
def js(text, typ, where):
    try: v=json.loads(text)
    except json.JSONDecodeError as e: fail(f"invalid JSON {where}: {e}")
    if not isinstance(v,typ): fail(f"wrong JSON type {where}")
    if json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))!=text: fail(f"noncanonical JSON {where}")
    return v
def git(args,cwd): return subprocess.check_output(["git","-C",str(cwd),*args],text=True).strip()

def main():
    p=read(PROV,PF); c=read(CAT,CF); v2=read(V2,PF); initial=read(INITIAL); idx={(r['repo_root'],r['relative_path']):r for r in read(INDEX)}
    units=[u for r in initial for u in r['source_units'].split(';') if u]
    if len(units)!=370 or len(set(units))!=370: fail("initial unit cardinality")
    if [r['operation_id'] for r in p]!=sorted(r['operation_id'] for r in p): fail("provenance sort")
    if len({r['operation_id'] for r in p})!=len(p): fail("duplicate operation id")
    if [r['canonical_family'] for r in c]!=sorted(r['canonical_family'] for r in c): fail("catalog sort")
    primary=[r for r in p if r['source_unit_role']=='primary']; synth=[r for r in p if r['source_unit_role']=='synthetic_addition']; splits=[r for r in p if r['source_unit_role']=='split_component']
    if Counter(r['source_unit'] for r in primary)!=Counter(units): fail("one primary per initial unit")
    v2_primary={(r['operation_id'],r['source_unit']) for r in v2 if r['source_unit_role']=='primary'}
    if {(r['operation_id'],r['source_unit']) for r in primary}!=v2_primary: fail("primary identity changed")
    if {(r['operation_id'],r['source_unit']) for r in synth}!={(r['operation_id'],r['source_unit']) for r in v2 if r['source_unit_role']=='synthetic_addition'} or len(synth)!=3: fail("synthetic identity")
    old_split_ids={r['operation_id'] for r in v2 if r['source_unit_role']=='split_component'}; new_split_ids={r['operation_id'] for r in splits}
    if not old_split_ids<=new_split_ids or len(new_split_ids-old_split_ids)!=6 or len(splits)!=29: fail("v3 split accounting")
    prim_id={r['source_unit']:r['operation_id'] for r in primary}
    for r in splits:
        if f"split_component_of={prim_id[r['source_unit']]}" not in r['evidence_note']: fail(f"unlinked split {r['operation_id']}")

    for r in p:
        oid=r['operation_id']
        if r['action'] not in ACTIONS or r['disposition'] not in DISP or r['module'] not in MODULES or r['source_unit_role'] not in ROLES: fail(f"vocabulary {oid}")
        if ';' in r['canonical_family'] or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',r['canonical_family']): fail(f"family name {oid}")
        params=js(r['source_confirmed_parameters'],dict,oid+'.params'); js(r['author_input_needed'],list,oid+'.questions')
        if r['action']=='blocked_unresolved' and (params or r['operation_summary']!=GENERIC): fail(f"blocked fact leakage {oid}")
        path=GITHUB/r['repo_root']/r['relative_path']
        if not path.is_file() or path.is_symlink(): fail(f"path {oid}")
        try: start,end=int(r['line_start']),int(r['line_end'])
        except ValueError: fail(f"bounds type {oid}")
        n=len(path.read_bytes().splitlines())
        if start<1 or end<start or end>n: fail(f"bounds {oid} {start}-{end}/{n}")
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=r['content_sha256']: fail(f"hash {oid}")
        rec=idx.get((r['repo_root'],r['relative_path']))
        if rec:
            if (r['repository_revision'],r['content_sha256'],r['tracked_state'])!=(rec['repository_revision'],rec['content_sha256'],rec['tracked_state']): fail(f"index provenance {oid}")
        else:
            repo=GITHUB/r['repo_root']; tracked='tracked' if subprocess.run(['git','-C',str(repo),'ls-files','--error-unmatch',r['relative_path']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0 else 'untracked'
            if r['repository_revision']!=git(['rev-parse','HEAD'],repo) or r['tracked_state']!=tracked: fail(f"derived provenance {oid}")

    # Exact contradiction reconciliations.
    def rows(source): return [r for r in p if r['source_unit']==source and r['action'] in {'create_new','reuse_existing'}]
    expected={
      'suetsugulab_bait2026::timeline-plot':{('PREP','0517_smilax/plot_strata1_insect_timeline.R','11','32'),('VIZ','0517_smilax/plot_strata1_insect_timeline.R','34','108')},
      'pollination_of_Heterosmilax_japonica::fruit-and-seed-set-model':{('STAT','results/fruit_and_seed_set.qmd','121','143'),('STAT','results/fruit_and_seed_set.qmd','164','191')},
      'japanese_arisaema::community-table-statistical-rerun':{('PREP','scripts/rerun_table425_statistical_analyses.R','583','608'),('STAT','scripts/rerun_table425_statistical_analyses.R','613','684'),('VIZ','scripts/rerun_table425_statistical_analyses.R','703','820'),('STAT','scripts/rerun_table425_statistical_analyses.R','838','893')},
      'siz008::quality-control-plot':{('PREP','script/01_check_claident_params.R','94','172'),('VIZ','script/01_check_claident_params.R','174','194')},
    }
    for source,want in expected.items():
        got={(r['module'],r['relative_path'],r['line_start'],r['line_end']) for r in rows(source)}
        if got!=want: fail(f"correction blocks {source}: {got}")
    jap=rows('japanese_arisaema::nmds-ordination-plot')
    if len(jap)!=1 or (jap[0]['module'],jap[0]['line_start'],jap[0]['line_end'])!=('VIZ','229','331'): fail("Japanese plot correction")
    for source in ('time_course_isotope_of_sceptridium::welch-test','time_course_isotope_of_sceptridium::normality-test'):
        if any(r['canonical_family']=='longitudinal-mixed-response-analysis' for r in rows(source)): fail("pre-experimental audit contamination")
    if any(r['action']=='reuse_existing' and r['canonical_family'].startswith('isotope-') for r in p): fail("isotope reuse remains")
    reused=[r for r in p if r['action']=='reuse_existing']
    if len(reused)!=1 or reused[0]['source_unit']!='thrips_of_smilax_insularis::phylogenetic-tree-visualization' or reused[0]['canonical_family']!='scientific-name-phylogeny-rendering': fail("five-criterion reuse scope")
    amf=rows('amf_reference_phylogeny::phylogeny-plot')
    if len(amf)!=1 or (amf[0]['canonical_family'],amf[0]['relative_path'],amf[0]['line_start'],amf[0]['line_end'])!=('clade-annotated-phylogeny-rendering','scripts/render_sciname_phylogeny.R','445','714'): fail("AMF annotation correction")

    eligible=[r for r in p if r['action'] in {'create_new','reuse_existing'}]; groups=defaultdict(list)
    for r in eligible: groups[r['canonical_family']].append(r)
    if set(groups)!={r['canonical_family'] for r in c}: fail("family parity")
    allops={r['operation_id']:r for r in p}
    for r in c:
        fam=r['canonical_family']; variants=groups[fam]; mods=sorted({x['module'] for x in variants},key=ORDER.get)
        if r['action'] not in {'create_new','reuse_existing'} or r['module_scope'].split('/')!=mods: fail(f"catalog vocabulary/modules {fam}")
        q=js(r['author_input_needed'],list,fam+'.questions'); blocked=js(r['blocked_by'],list,fam+'.blocked'); impl=js(r['implementation_variants'],dict,fam+'.impl')
        ids={x['operation_id'] for x in variants}
        if set(impl)!=ids or int(r['operation_count'])!=len(ids): fail(f"variant count {fam}")
        if r['source_units'].split(';')!=sorted({x['source_unit'] for x in variants}): fail(f"source count {fam}")
        if {x['action'] for x in variants}!={r['action']}: fail(f"action parity {fam}")
        questions=sorted({z for x in variants for z in json.loads(x['author_input_needed'])})
        if q!=questions: fail(f"question parity {fam}")
        if 'STAT' in mods and q and (r['execution_readiness']!='blocked' or blocked!=q): fail(f"STAT readiness {fam}")
        for oid,v in impl.items():
            x=allops[oid]
            expected_v={'disposition':x['disposition'],'module':x['module'],'source_confirmed_parameters':json.loads(x['source_confirmed_parameters']),'source_unit':x['source_unit']}
            if v!=expected_v or x['action'] not in {'create_new','reuse_existing'}: fail(f"implementation parity {oid}")
        if r['action']=='reuse_existing' and (fam!='scientific-name-phylogeny-rendering' or r['existing_skill']!='create-sciname-phylogeny'): fail(f"reuse binding {fam}")
        if r['action']=='create_new' and r['existing_skill']: fail(f"unexpected existing skill {fam}")
        leak=fam+' '+r['semantic_contract']
        if re.search(r'(?:/Users/|\.(?:csv|tsv|xlsx|pdf|png|r|py|sh)\b|\b(?:Figure|panel|workbook|repository identifier)\b)',leak,re.I): fail(f"context leakage {fam}")

    print(f"PASS primary={len(primary)} synthetic={len(synth)} split_components={len(splits)} provenance_rows={len(p)} catalog_families={len(c)} provenance_actions={dict(sorted(Counter(r['action'] for r in p).items()))} catalog_actions={dict(sorted(Counter(r['action'] for r in c).items()))}")

if __name__=='__main__':
    try: main()
    except (AssertionError,OSError,ValueError,subprocess.CalledProcessError) as e:
        print('FAIL '+str(e),file=sys.stderr); raise SystemExit(1)
