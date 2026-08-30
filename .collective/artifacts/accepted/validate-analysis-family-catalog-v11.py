#!/usr/bin/env python3
"""O051 final freeze validation, with explicit pre-generation versus frozen phases.

Only accepted audit/validation Python is imported or executed. Scientific source
files are read as bytes/text, never imported, evaluated, or executed.
"""
import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
from collections import Counter

sys.dont_write_bytecode=True
CAT='analysis-family-catalog-v11r3-candidate.tsv'
PROV='analysis-operation-provenance-v11r3-candidate.tsv'
AUDIT='existing-skill-reuse-audit-v11-candidate.tsv'
MATRIX='existing-skill-reuse-pair-matrix-v11.tsv'
INVENTORY='existing-skill-reuse-current-inventory-v11.json'
SUMMARY='analysis-family-catalog-v11-summary.md'
CORRECTIONS='analysis-family-catalog-v11-corrections.md'
PARITY={
    'analysis-family-catalog-v11.tsv':CAT,
    'analysis-operation-provenance-v11.tsv':PROV,
    'existing-skill-reuse-audit-v11.tsv':AUDIT,
}
HASHES={
    CAT:'05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561',
    PROV:'32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d',
    AUDIT:'bc02dff05c494bb6df95f51f322272914d8b9fddd21908e95ad5d01ed5168a5d',
    MATRIX:'2a5add3201659456b08f3756111ff1d29879bc6a43e9874247fd4d29ed2a851a',
    INVENTORY:'8f906f0362fe19ac92b360e8df1ea3f3d46be33dd57c642dfdb6dc4d20a93af3',
    'existing-skill-reuse-summary-v11-candidate.md':'166ce53176468387ff62dd2931952a331fa2d35bc8b88e5aaa4acee7686cc41f',
    'existing-skill-reuse-v11-contract.py':'34e18ca053f7179c9f73d32f92ab4d85fed8e6dd96735b2fe1ab328cd4951ecc',
    'validate-existing-skill-reuse-v11.py':'a100af4d97f7a9ba1adda5f6cd87a46522b9469d02f139b80b5f0b5930ccfbee',
    'skill-packaging-contract.md':'7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2',
    'analysis-family-catalog-v11r3-candidate-verification.md':'61ddb7d4f0b70b44fd09c72fa2dce997a9866e77baa1e7a9a991f1c253b93c12',
    'analysis-family-catalog-v11r3-candidate-corrections.md':'bb40d939a67cff327a9da3ee4e6d2b316ed17cefebed6afb70ac2927580641aa',
    'analysis-family-catalog-v11r3-candidate-summary.md':'1a97317f9c32cbfa8f64773f511c9a70f72d9488af290cc65f722367245d3129',
    'atomic-family-reconciliation-v11r3.tsv':'76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41',
    'validate-analysis-family-catalog-v11r3-candidate-structural.py':'b4875be89c6ab423d8792ac3e5681de063cf66f81579bbc5c3b14060c38b9c3d',
    'validate-analysis-family-catalog-v11r3-candidate-safety.py':'8da96bfa03aa72ba68ec8807d9c4909f30622308fc6263fe5859af955e05dfa9',
    'validate-analysis-family-catalog-v11r3-candidate-semantic.py':'859ce9979ee44e0b7afe2c381c09e87d5b979506e543a187d0c909f5446412fc',
    'validate-analysis-family-catalog-v9-candidate-safety.py':'2bfd988c7cb72ea4fa16f459aca82b1f60b060f368abe056b7f862c549b336a0',
    'analysis-operation-provenance-v9-candidate.tsv':'74ee3dc99a81f860a098b88e0ac5260dc7be5d15a8ce09be6e3a7c91c8d4fd27',
    'analysis-family-catalog-v11r2-candidate.tsv':'1f6f066523b1f9ec595664b251659704f12db3aea3693ba3dcd38dcbc0fcebfb',
    'analysis-operation-provenance-v11r2-candidate.tsv':'38aad9bf8c07611e8c574cad480d6f54e570e6c8c1d94fe56895be212ba16b15',
    'atomic-family-reconciliation-v11r2.tsv':'76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41',
}
BUILDER_SHA='e6a138e465debf2688c9529c81332251f8f4dc8a3b014467c5dd8344d9a47db4'
STAT_FIELDS={'experimental_unit','replicate_structure','block_role','comparison_family'}

def require(value,message):
    if not value: raise ValueError(message)

def sha(content):return hashlib.sha256(content).hexdigest()

def parse(content):
    return list(csv.DictReader(io.StringIO(content.decode()),delimiter='\t'))

def encode(rows):
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
    writer.writeheader();writer.writerows(rows);return stream.getvalue().encode()

def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def validate_input_bytes(inputs):
    require(set(inputs)==set(HASHES),'input closure')
    for name,expected in HASHES.items():require(sha(inputs[name])==expected,'input hash mismatch: '+name)

def inputs_at(root):
    directory=root/'.collective/artifacts/accepted'
    result={}
    for name in HASHES:
        path=directory/name
        require(not path.is_symlink() and path.is_file(),'input is not a regular nonsymlink file: '+name)
        result[name]=path.read_bytes()
    validate_input_bytes(result)
    return result

def validate_tables(cat,prov,audit,matrix,inventory):
    families={r['canonical_family']:r for r in cat}
    require(len(cat)==len(families)==66,'66 unique families')
    require({r['action'] for r in cat}=={'create_new'},'final family action')
    require(Counter(r['module_scope'] for r in cat)=={'PREP':31,'STAT':22,'VIZ':13},'atomic family modules')
    require(len(prov)==453 and len({r['operation_id'] for r in prov})==453,'453 unique provenance rows')
    require(Counter(r['action'] for r in prov)=={'create_new':90,'blocked_unresolved':358,'excluded_nonanalysis':5},'provenance action counts')
    active=[r for r in prov if r['action']=='create_new']
    require(Counter(r['module'] for r in active)=={'PREP':40,'STAT':33,'VIZ':17},'active modules')
    require({r['canonical_family'] for r in active}==set(families),'active family closure')
    for family in cat:
        members={r['operation_id']:r for r in active if r['canonical_family']==family['canonical_family']}
        variants=json.loads(family['implementation_variants'])
        require(len(members)==int(family['operation_count']) and set(variants)==set(members),'variant operation closure')
        for oid,variant in variants.items():
            require(variant['stage_summary']==members[oid]['operation_summary'],'source-bound summary equality')
            require(variant['module']==family['module_scope']==members[oid]['module'],'atomic module equality')
        if family['module_scope']=='STAT':
            q={x['field'] for x in json.loads(family['author_input_needed']) if x.get('value') is None}
            require(family['execution_readiness']=='blocked' and STAT_FIELDS<=q,'STAT design readiness must remain blocked')
            for variant in variants.values():
                design=variant['source_confirmed_parameters'].get('required_design')
                require(isinstance(design,dict) and set(design)==STAT_FIELDS and all(v is None for v in design.values()),'STAT variant unresolved design')
    require(len(audit)==66 and len({r['canonical_family'] for r in audit})==66 and {r['canonical_family'] for r in audit}==set(families),'one reuse decision per family')
    baseline=inventory['skills']
    require(len(baseline)==27,'frozen baseline 27 Skills')
    pair_keys=[(r['canonical_family'],r['existing_skill']) for r in matrix]
    require(len(pair_keys)==1782 and len(set(pair_keys))==1782 and set(pair_keys)=={(f,s) for f in families for s in baseline},'frozen reuse matrix closure')
    require(sum(r['plausible']=='yes' for r in matrix)==13,'13 frozen plausible pairs')
    for row in audit:
        family=families[row['canonical_family']]
        require(row['decision']==family['action']=='create_new' and row['eligible_candidates']=='[]','reuse action mismatch')
        require(row['matrix_sha256']==HASHES[MATRIX],'frozen matrix hash propagation')
        require(row['family_row_sha256']==sha(canonical(family).encode()),'frozen family row hash')
        require(row['catalog_sha256']==HASHES[CAT] and row['provenance_sha256']==HASHES[PROV],'reuse ledger hash')
        best=row['strongest_candidate_skill']
        if best=='none':require(row['selected_skill_md_sha256']==row['selected_bundle_sha256']=='','none selected hash')
        else:
            require(best in baseline,'strongest outside frozen baseline')
            require(row['selected_skill_md_sha256']==baseline[best]['skill_md_sha256'] and row['selected_bundle_sha256']==baseline[best]['bundle_sha256'],'frozen selected Skill hash')

def validate_sources(prov,source_root):
    cache={}
    for row in prov:
        relative=Path(row['repo_root'])/row['relative_path']
        require(not relative.is_absolute() and '..' not in relative.parts,'portable source locator')
        if relative not in cache:
            content=(source_root/relative).read_bytes()
            cache[relative]=(sha(content),len(content.decode().splitlines()))
        digest,count=cache[relative]
        require(digest==row['content_sha256'],'source hash mismatch '+str(relative))
        require(1<=int(row['line_start'])<=int(row['line_end'])<=count,'source locator bounds')
    require(len(cache)==177,'177 unique source-file closure')

def render(inputs):
    validate_input_bytes(inputs)
    outputs={final:inputs[candidate] for final,candidate in PARITY.items()}
    bindings=['## Exact input bindings','']+[f'- `{name}`: `{digest}`' for name,digest in HASHES.items()]
    finals=['## Final byte-parity bindings','']+[f'- `{final}` = `{candidate}`; SHA256 `{HASHES[candidate]}`.' for final,candidate in PARITY.items()]
    outputs[SUMMARY]=('\n'.join([
        '# Atomic analysis family catalog v11 — immutable freeze','',
        'O051 freezes accepted v11r3 and O055 without rewriting any TSV cell. Independent final verification O052 is still required before Skill generation.','',
        '- Families: 66; all actions create_new. Modules: PREP 31 / STAT 22 / VIZ 13.',
        '- Provenance: 453 rows; active 90 / blocked 358 / excluded 5. Active modules: PREP 40 / STAT 33 / VIZ 17.',
        '- Reuse: exactly 66 decisions; create_new 66 / reuse_existing 0 / extend_existing 0.',
        '- Pre-generation Skill baseline: 27 Skills; 1782 pairs; 13 plausible pairs across 11 families; 55 no-candidate families.',
        '- STAT: all 22 families remain blocked, with all four required design fields null and all author questions preserved.',
        '- Delta from accepted candidate: zero semantic, lineage, locator, action, parameter, question, readiness or ordering changes.','',
        *finals,'',*bindings,'',
        '## Validation phases','',
        '`validate-analysis-family-catalog-v11.py --phase pre-generation` runs the current 27-Skill O055 audit and complete inherited candidate validators. Use before creating new Skills; the pre-generation semantic validator requires the pinned O064 temporary builder.',
        '',
        '`--phase frozen` (default) validates immutable O055 evidence and the frozen 27-Skill inventory without comparing the current .agents/skills directory. Additional generated Skills therefore do not invalidate this historical reuse decision. It still validates final/candidate byte parity, source hashes/bounds, inherited structural/safety checks, atomic family-claim corrections, design blocks and negative fixtures. It does not claim a fresh reuse audit of a changed Skill inventory.',
        '',
        'The candidate verification_status/notes fields remain byte-identical historical fields. This freeze report and the external O055 audit record the completed stages; no status cell is silently rewritten.',
        '',
        '## Limits','',
        'Static contract validation is not scientific runtime validation. Author design/helper/policy questions remain unresolved. No analysis/model/plot/pipeline/network execution, existing Skill modification, manifest generation or deployment is authorized by this freeze. Original source files must remain locally readable for source verification.',''
    ])).encode()
    outputs[CORRECTIONS]=('\n'.join([
        '# v11 freeze corrections and preservation proof','',
        'No new correction is introduced by O051. The accepted v11r3 catalog, provenance and O055 candidate audit are copied byte-identically to their final v11 names.',
        '',
        '| Boundary | Change count |', '|---|---:|',
        '| Semantic contract / variant summary | 0 |', '| Provenance row / lineage / locator | 0 |',
        '| Family membership / action / module | 0 |', '| Scientific parameter / author question / readiness | 0 |',
        '| TSV header / row order / cell serialization | 0 |','',
        'Inherited verified corrections remain intact: denominator preparation claims construction and approximate integrality only; NMDS leader lines remain variant-dependent; occurrence coordinate quality/duplicate policies remain unresolved preconditions; feature-label uniqueness/collisions remain independently confirmed input preconditions; nested binomial fitting/contrast does not absorb the separate diagnostic family.',
        '',
        'The 453-row lineage and 90 active operations, exact 66-family closure and all 22 blocked STAT designs are retained. Reuse evidence is the immutable pre-generation 27-Skill baseline; new Skill creation later does not retroactively alter it.',
        '',*finals,'',*bindings,'',
        'Byte parity, direct structural/design checks, current source hashes, inherited safety/semantic guards and adversarial table mutations are checked by the final validator. Independent O052 acceptance is a separate requirement.',''
    ])).encode()
    return outputs

def validate_outputs(outputs,inputs):
    expected=render(inputs)
    require(set(outputs)==set(expected),'final output closure')
    for final,candidate in PARITY.items():require(outputs[final]==inputs[candidate],'final/candidate byte parity '+final)
    for name in expected:require(outputs[name]==expected[name],'deterministic output or report binding '+name)
    validate_tables(parse(outputs['analysis-family-catalog-v11.tsv']),parse(outputs['analysis-operation-provenance-v11.tsv']),parse(outputs['existing-skill-reuse-audit-v11.tsv']),parse(inputs[MATRIX]),json.loads(inputs[INVENTORY]))

def inherited_commands(root,phase):
    require(phase in {'pre-generation','frozen'},'unknown validation phase')
    directory=root/'.collective/artifacts/accepted'
    commands=[
        [sys.executable,'-B',str(directory/'validate-analysis-family-catalog-v11r3-candidate-structural.py'),'--candidate-root',str(directory),'--v9-root',str(directory)],
        [sys.executable,'-B',str(directory/'validate-analysis-family-catalog-v11r3-candidate-safety.py'),'--candidate-root',str(directory),'--source-root',str(root.parent),'--support-validator',str(directory/'validate-analysis-family-catalog-v9-candidate-safety.py')],
    ]
    if phase=='pre-generation':
        builder=root/'.collective/artifacts/temporary/build_atomic_v11r3_candidate.py'
        commands += [
            [sys.executable,'-B',str(directory/'validate-analysis-family-catalog-v11r3-candidate-semantic.py'),'--candidate-root',str(directory),'--builder',str(builder)],
            [sys.executable,'-B',str(directory/'validate-existing-skill-reuse-v11.py'),'--root',str(root)],
        ]
    return commands

def semantic_guards(root,cat,prov):
    support=runpy.run_path(str(root/'.collective/artifacts/accepted/validate-analysis-family-catalog-v11r3-candidate-semantic.py'),run_name='frozen_atomic_guards')
    support['validate_o062_claims'](cat,prov)
    by_id={r['operation_id']:r for r in prov}
    for family in cat:support['validate_family_claim_closure'](family,by_id)
    nested=next(r for r in cat if r['canonical_family']=='nested-random-intercept-binomial-count-model-analysis')
    require(nested['semantic_contract']=='Fit a binomial success/failure model with two declared nested or crossed random-intercept roles and compute its bound Tukey contrast.','inherited nested fit/contrast boundary')
    occurrence=next(r for r in cat if r['canonical_family']=='occurrence-coordinate-point-preparation')
    require('duplicate_record_policy' in {q['field'] for q in json.loads(occurrence['author_input_needed'])},'inherited unresolved duplicate policy')

def validate_inherited(root,phase,inputs):
    if phase=='pre-generation':
        require(sha((root/'.collective/artifacts/temporary/build_atomic_v11r3_candidate.py').read_bytes())==BUILDER_SHA,'pinned pre-generation O064 builder')
    for command in inherited_commands(root,phase):subprocess.run(command,check=True)
    semantic_guards(root,parse(inputs[CAT]),parse(inputs[PROV]))
    print('PASS O051 inherited structural/safety/atomic-correction guards; phase='+phase)

def negative_tests(root,inputs,outputs):
    names=[]
    def reject(name,action):
        try:action()
        except (ValueError,KeyError,TypeError):names.append(name)
        else:raise AssertionError('negative accepted: '+name)
    for name in HASHES:
        modified=dict(inputs);modified[name]+=b'\n'
        reject('input-hash:'+name,lambda value=modified:validate_input_bytes(value))
    for name in outputs:
        modified=dict(outputs);modified[name]+=b'\n'
        reject('output-byte:'+name,lambda value=modified:validate_outputs(value,inputs))
    base=[parse(inputs[CAT]),parse(inputs[PROV]),parse(inputs[AUDIT]),parse(inputs[MATRIX]),json.loads(inputs[INVENTORY])]
    def table_case(name,mutation,semantic=False):
        tables=copy.deepcopy(base);mutation(tables)
        reject(name,lambda:semantic_guards(root,tables[0],tables[1]) if semantic else validate_tables(*tables))
    table_case('missing-family',lambda x:x[0].pop())
    table_case('missing-reuse-decision',lambda x:x[2].pop())
    table_case('duplicate-reuse-decision',lambda x:x[2].append(copy.deepcopy(x[2][0])))
    table_case('changed-family-action',lambda x:x[0][0].update(action='reuse_existing'))
    table_case('changed-reuse-action',lambda x:x[2][0].update(decision='extend_existing'))
    table_case('missing-provenance',lambda x:x[1].pop())
    table_case('missing-reuse-pair',lambda x:x[3].pop())
    table_case('changed-baseline-count',lambda x:x[4]['skills'].pop(next(iter(x[4]['skills']))))
    table_case('STAT-readiness',lambda x:next(r for r in x[0] if r['module_scope']=='STAT').update(execution_readiness='ready'))
    table_case('STAT-question-removal',lambda x:next(r for r in x[0] if r['module_scope']=='STAT').update(author_input_needed='[]'))
    def mutate_contract(tables,family,text):next(r for r in tables[0] if r['canonical_family']==family).update(semantic_contract=text)
    table_case('denominator-boundary-audit',lambda x:mutate_contract(x,'binomial-denominator-count-preparation','Construct counts and audit count boundaries.'),True)
    table_case('occurrence-duplicate-resolution',lambda x:mutate_contract(x,'occurrence-coordinate-point-preparation','Validate coordinates and resolve duplicates.'),True)
    table_case('feature-uniqueness-guarantee',lambda x:mutate_contract(x,'community-feature-label-normalization','Construct a guaranteed unique mapping.'),True)
    table_case('nested-diagnosis-leak',lambda x:mutate_contract(x,'nested-random-intercept-binomial-count-model-analysis','Fit and diagnose a nested binomial model.'),True)
    table_case('no-leader-NMDS-transfer',lambda x:next(r for r in x[1] if r['operation_id']=='opv3-85a0205415605dd8').update(operation_summary='Render NMDS with leader lines.'),True)
    frozen=inherited_commands(root,'frozen')
    require(not any('validate-existing-skill-reuse-v11.py' in ' '.join(cmd) for cmd in frozen),'frozen phase must not demand current Skill inventory')
    require(any('validate-existing-skill-reuse-v11.py' in ' '.join(cmd) for cmd in inherited_commands(root,'pre-generation')),'pre-generation must validate current baseline')
    print('PASS O051 negative fixtures: '+str(len(names))+' input/output/full-table mutations rejected; phase separation verified')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('--artifact-dir',type=Path)
    parser.add_argument('--phase',choices=['pre-generation','frozen'],default='frozen')
    args=parser.parse_args();root=args.root.resolve()
    inputs=inputs_at(root);expected=render(inputs)
    directory=args.artifact_dir or root/'.collective/artifacts/accepted'
    outputs={name:(directory/name).read_bytes() for name in expected}
    validate_outputs(outputs,inputs)
    validate_sources(parse(inputs[PROV]),root.parent)
    validate_inherited(root,args.phase,inputs)
    negative_tests(root,inputs,outputs)
    print('PASS O051 final/candidate byte parity: catalog provenance reuse-audit = 3/3; semantic/lineage/action delta=0')
    print('PASS O051 closure: families=66 create_new=66 active=90 provenance=453 reuse_decisions=66 STAT_blocked=22 source_files=177')
    print('PASS O051 deterministic reports and exact input/final hash bindings')

if __name__=='__main__':main()
