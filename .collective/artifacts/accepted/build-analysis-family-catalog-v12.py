#!/usr/bin/env python3
"""O075 bounded v12 amendment. Reads source evidence only; never executes analyses."""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
ART=ROOT/'.collective/artifacts/accepted'
MROOT=ART/'atomic-analysis-manifests'
POISSON='poisson-mixed-count-model-analysis'
ZERO='binomial-zero-inflation-diagnostic-audit'
WELCH='two-group-welch-audit'
AFFECTED={POISSON,ZERO,WELCH}
OLD_IDS={POISSON:'op-ba7c92b5f3f91802',ZERO:'opv10-c3036f6ad64e822d',WELCH:'op-f523415d70b94656'}
PARENT_HASHES={
 'analysis-family-catalog-v11.tsv':'05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561',
 'analysis-operation-provenance-v11.tsv':'32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d',
 'existing-skill-reuse-audit-v11.tsv':'bc02dff05c494bb6df95f51f322272914d8b9fddd21908e95ad5d01ed5168a5d',
 'existing-skill-reuse-pair-matrix-v11.tsv':'2a5add3201659456b08f3756111ff1d29879bc6a43e9874247fd4d29ed2a851a',
 'existing-skill-reuse-current-inventory-v11.json':'8f906f0362fe19ac92b360e8df1ea3f3d46be33dd57c642dfdb6dc4d20a93af3',
 'skill-packaging-contract.md':'7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2',
 'analysis-family-catalog-v11-verification.md':'babc0a0ee7e9128976df482d8af10ac74281a64346de38eb1d5b01092b7f64fe',
}
OUTPUT_TABLES=('analysis-family-catalog-v12.tsv','analysis-operation-provenance-v12.tsv','existing-skill-reuse-audit-v12.tsv','existing-skill-reuse-pair-matrix-v12.tsv')
CRITICAL={'experimental_unit','replicate_structure','block_role','comparison_family'}

def sha(data):return hashlib.sha256(data).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def rowhash(row):return sha(canonical(row).encode())
def jsonbytes(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
def semantic_digest(value):
    value=copy.deepcopy(value);value.pop('bindings',None);return rowhash(value)
def parse(data):return list(csv.DictReader(io.StringIO(data.decode()),delimiter='\t'))
def encode(rows):
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(rows);return out.getvalue().encode()
def load_parents():
    values={name:(ART/name).read_bytes() for name in PARENT_HASHES}
    for name,data in values.items():
        if sha(data)!=PARENT_HASHES[name]:raise ValueError('Frozen parent changed: '+name)
    return values
def child_id(family,module,start,end):
    return 'opv12-'+sha(f'{OLD_IDS[family]}\0{module}\0{start}\0{end}'.encode())[:16]
ZERO_PREP=child_id(ZERO,'PREP',169,177)
WELCH_SAMPLE=child_id(WELCH,'PREP',48,55)
WELCH_SUMMARY=child_id(WELCH,'PREP',62,75)
WELCH_RESULT=child_id(WELCH,'STAT',77,104)

def question(field,text):return {'field':field,'question':text,'value':None}
def locator(row):return f"{row['repo_root']}/{row['relative_path']}:{row['line_start']}-{row['line_end']}"

def render_tables(parents):
    catalog=parse(parents['analysis-family-catalog-v11.tsv']);provenance=parse(parents['analysis-operation-provenance-v11.tsv'])
    parent_by_id={r['operation_id']:copy.deepcopy(r) for r in provenance}
    lineage=[];newrows=[]
    def split(parent,family,module,start,end,summary,params,questions,keep=False):
        row=copy.deepcopy(parent);oid=parent['operation_id'] if keep else child_id(family,module,start,end)
        row.update(operation_id=oid,module=module,line_start=str(start),line_end=str(end),operation_summary=summary,source_confirmed_parameters=canonical(params),author_input_needed=canonical(questions))
        if not keep:row.update(source_unit=parent['source_unit']+f'::v12-{module.lower()}-{start}-{end}',source_unit_role='split_component')
        row['evidence_note']=parent['evidence_note']+f" O075 bounded module reconciliation; parent_operation_id={parent['operation_id']}; parent_bounds={parent['line_start']}-{parent['line_end']}; relation={'narrowed_same_id' if keep else 'contained_split'}; exact_stage={module}:{start}-{end}."
        lineage.append({'parent_operation_id':parent['operation_id'],'operation_id':oid,'module':module,'line_start':start,'line_end':end,'relation':'narrowed_same_id' if keep else 'contained_split'})
        return row
    for index,row in enumerate(provenance):
        family=row['canonical_family']
        if row['operation_id']!=OLD_IDS.get(family):continue
        params=json.loads(row['source_confirmed_parameters']);qs=json.loads(row['author_input_needed'])
        if family==POISSON:
            params.pop('link');params.update(link_argument_specified=False,link=None)
            qs.append(question('link','Specify the Poisson link; the source calls poisson() without an explicit link argument.'))
            row['source_confirmed_parameters']=canonical(params);row['author_input_needed']=canonical(qs)
            row['evidence_note']+=' O075 F1: poisson() at line 153 has no explicit link argument; the default-related comment is not a source-confirmed setting.'
        elif family==ZERO:
            statqs=[q for q in qs if q['field'] not in {'zero_denominator','group_roles'}]
            provenance[index]=split(row,family,'STAT',163,166,'Simulate residuals and test zero inflation in the supplied fitted binomial model; observed-rate transformations are a separate PREP branch.',{'diagnostic':'DHARMa_zero_inflation','required_design':params['required_design']},statqs,True)
            newrows.append(split(row,family,'PREP',169,177,'Calculate success/(success+failure), classify zero versus nonzero rates, and count observed rows by group, block, cluster and rate class.',{'rate_formula':'success / (success + failure)','class_predicate':'rate == 0','group_by':['group','block','cluster','zero_rate_class'],'aggregation':'n()'},[q for q in qs if q['field'] in {'zero_denominator','group_roles'}]))
        else:
            provenance[index]=split(row,family,'STAT',57,60,'Compute the Welch test from the supplied nonmissing, two-group factor-ordered sample; no filtering or descriptive aggregation belongs to this stage.',params,qs,True)
            newrows.extend([
                split(row,family,'PREP',48,55,'Filter nonmissing responses to the declared two-group pair, then set the factor levels to the declared ordered pair.',{'missing_response':'exclude','filter':'group in ordered_group_pair','factor_order':'ordered_group_pair'},[question('ordered_group_pair','Specify the ordered pair of groups to retain.')]),
                split(row,family,'PREP',62,75,'Summarize row count, mean and sample standard deviation by group, then extract the mean of each declared group.',{'group_by':['group'],'statistics':['n()','mean(response)','sd(response)'],'mean_extraction':'one mean for each ordered group'},[question('ordered_group_pair','Specify the ordered pair of groups to retain.')]),
                split(row,family,'STAT',77,104,'Assemble the Welch audit from the test and observed summaries, retaining mean_a-mean_b, group n/mean/sd, t, df, p-value and confidence limits.',{'mean_difference':'mean_a - mean_b','retained':['group_n','group_mean','group_sd','mean_difference','t','df','p_value','confidence_low','confidence_high'],'required_design':params['required_design']},qs)])
    provenance.extend(newrows);provenance.sort(key=lambda r:r['operation_id'])
    byfamily={r['canonical_family']:[p for p in provenance if p['action']=='create_new' and p['canonical_family']==r['canonical_family']] for r in catalog}
    for row in catalog:
        family=row['canonical_family']
        if family not in AFFECTED:continue
        members=byfamily[family];oldvars=json.loads(row['implementation_variants'])
        if family!=POISSON:row['module_scope']='PREP/STAT'
        row['operation_count']=str(len(members));row['source_units']=';'.join(sorted(p['source_unit'] for p in members))
        variants={}
        for p in members:
            if family==POISSON:variant=copy.deepcopy(oldvars[p['operation_id']])
            else:
                order={ZERO:{OLD_IDS[ZERO]:1,ZERO_PREP:2},WELCH:{WELCH_SAMPLE:1,OLD_IDS[WELCH]:2,WELCH_SUMMARY:3,WELCH_RESULT:4}}[family][p['operation_id']]
                variant={'evidence_order':order,'variant_relationship':'source_bound_stage'}
            variant.update(module=p['module'],source_confirmed_parameters=json.loads(p['source_confirmed_parameters']),source_locator=locator(p),source_unit=p['source_unit'],stage_summary=p['operation_summary'])
            variants[p['operation_id']]=variant
        row['implementation_variants']=canonical(variants)
        qs=json.loads(row['author_input_needed'])
        if family==POISSON:qs.append(question('link','Specify the Poisson link; the source calls poisson() without an explicit link argument.'))
        if family==WELCH:qs.append(question('ordered_group_pair','Specify the ordered pair of groups to retain.'))
        row['author_input_needed']=canonical(qs);row['blocked_by']=canonical([q['question'] for q in qs])
        row['verification_status']='v12_amendment_pending_independent_acceptance'
        row['notes']+=' O075: only the independently confirmed default/module-boundary defect is amended; parent scientific intent and unresolved design are retained. Source evidence_order records code order, not an invented serial dependency between PREP summaries and inference.'
    catbytes=encode(catalog);provbytes=encode(provenance);catmap={r['canonical_family']:r for r in catalog}
    matrix=parse(parents['existing-skill-reuse-pair-matrix-v11.tsv'])
    for pair in matrix:
        family=pair['canonical_family'];pair.update(catalog_sha256=sha(catbytes),provenance_sha256=sha(provbytes),verification_sha256=PARENT_HASHES['analysis-family-catalog-v11-verification.md'],family_row_sha256=rowhash(catmap[family]))
        if family not in AFFECTED:continue
        pair['module_scope']=catmap[family]['module_scope'];pair['family_evidence']='.collective/artifacts/accepted/analysis-family-catalog-v12.tsv:'+str(catalog.index(catmap[family])+2)
        pair['active_operations']=canonical([{'citation':'.collective/artifacts/accepted/analysis-operation-provenance-v12.tsv:'+str(provenance.index(p)+2),'module':p['module'],'operation_id':p['operation_id'],'row_sha256':rowhash(p),'source_content_sha256':p['content_sha256'],'source_locator':locator(p)} for p in byfamily[family]])
        for gate in ['intent','semantic_io','canonical_operations','invariant_scope','parameter_branch']:
            key=gate+'_evidence'
            if pair[key].startswith('{'):
                evidence=json.loads(pair[key]);evidence['family_citation']=pair['family_evidence']
                evidence['amendment_scope']='O075 rechecked only this affected family against the unchanged baseline; module correction does not add a new inferential intent.'
                if family==WELCH and pair['existing_skill']=='isotope-statistical-processing':
                    if gate=='semantic_io':evidence['reason']='The family now explicitly exposes filtered/factored observations and descriptive group summaries as PREP handoffs; its Welch CI/test result still differs from the model/EMM/CLD bundle.'
                    if gate=='canonical_operations':evidence['reason']='Moving filtering and n/mean/sd to PREP preserves the source Welch unequal-variance comparison. The current runner fits lm or Gaussian mixed models and computes EMM Tukey/CLD; it has no Welch branch.'
                if pair['existing_skill']=='isotope-data-processing' and gate=='intent':evidence['reason']='This corrected family includes its own narrow observed-data preparation, but the existing skill performs isotope reference normalization and epsilon enrichment rather than the required count diagnostic or Welch inference. Shared summaries do not make the callable intents equivalent.'
                pair[key]=canonical(evidence)
        if family==WELCH and pair['existing_skill']=='isotope-statistical-processing':pair['unmatched_contract']='Ordered-pair filtering and descriptive group preparation followed by Welch unequal-variance inference and an audit result, without isotope model/EMM/CLD execution.'
    matrixbytes=encode(matrix)
    audit=parse(parents['existing-skill-reuse-audit-v11.tsv'])
    for row in audit:
        family=row['canonical_family'];row.update(matrix_sha256=sha(matrixbytes),family_row_sha256=rowhash(catmap[family]),catalog_sha256=sha(catbytes),provenance_sha256=sha(provbytes),verification_sha256=PARENT_HASHES['analysis-family-catalog-v11-verification.md'])
        if family in AFFECTED:
            row['unresolved_author_input']=catmap[family]['author_input_needed']
            row['conclusion']='O075 affected-family reassessment: no baseline skill or proven narrow extension contains the corrected source contract. create_new retained; independent v12 acceptance and all design decisions remain pending.'
    evidence={'schema_version':'1.0','operation':'O075','status':'pending_independent_acceptance','parent_sha256':PARENT_HASHES,'amended_families':sorted(AFFECTED),'inherited_decisions':63,'baseline_skills':27,'baseline_pairs':1782,'source_lineage':lineage,'source_coverage_exclusions':{
       ZERO:{'parent_bounds':[162,177],'outside_child_bounds':[162,167,168],'reason':'Comment or blank lines; diagnostic plot at 164 is within the source block but remains outside all executable module steps.'},
       WELCH:{'parent_bounds':[40,105],'outside_child_bounds':list(range(40,48))+[56,61,76,105],'reason':'Function signature, blank separators and closing brace; every source analytical data/inference statement is preserved.'}},
       'reuse_reassessment':{POISSON:'No plausible baseline callable Poisson mixed-count contract; removing an unconfirmed default does not change this intent.',ZERO:'No plausible baseline supplied-binomial-model zero-inflation plus observed-count audit; explicit PREP rate/count operations do not add isotope enrichment intent.',WELCH:'The one plausible isotope-statistical-processing pair remains canonical-operations fail; nonempty response subsets are supported but do not implement Welch. isotope-data-processing remains intent-fail because enrichment preparation cannot contain Welch inference.'},
       'review_limit':'Only the three affected family decisions were reassessed against the unchanged baseline scopes and the plausible current isotope runner. The other 63 decisions and their gate evidence are inherited, not re-audited.',
       'artifact_sha256':dict(zip(OUTPUT_TABLES,[sha(catbytes),sha(provbytes),sha(encode(audit)),sha(matrixbytes)]))}
    return dict(zip(OUTPUT_TABLES,[catbytes,provbytes,encode(audit),matrixbytes])) | {'analysis-family-amendment-v12.json':jsonbytes(evidence)}

def role(name,columns,key):return {'role':name,'required_columns':columns,'unique_key':key}
def atom(title,inp,operation,out,params,condition,stop):return {'id':'','title':title,'input':inp,'operation':operation,'output':out,'parameters':params,'condition':condition,'stop':stop}
def numbered(steps,prefix):
    for i,s in enumerate(steps,1):s['id']=f'{prefix}-{i:02d}'
    return steps
def qpath(field,text):return {'path':field,'question':'AUTHOR_INPUT_NEEDED: '+text}
def set_stat_question(stat,field,text):
    stat['design_parameters'][field]=None
    stat['author_input_needed']=[q for q in stat['author_input_needed'] if q['path']!='design_parameters.'+field]+[qpath('design_parameters.'+field,text)]
    stat['execution_readiness']={'status':'blocked','blocked_by':['design_parameters.'+k for k,v in stat['design_parameters'].items() if v is None]}
def prep_module(scope,inputs,outputs,steps,questions,notes):
    return {'applicability':'applicable','reason':None,'scope':scope,'input_contract_text':notes,'steps':numbered(steps,'PREP'),'output_contract_text':'Expose '+', '.join(outputs)+' with the exact declared roles and keys. No input row is asserted to be an independent replicate.','completion_text':'Declared data transformations and keys match the source; unresolved data-role decisions prevent execution.','out_of_scope_text':'No model fitting, residual simulation, statistical tests, drawing or saving.','author_input_needed_text':'Resolve each listed data selection or validity decision before preprocessing.','column_roles':{c:c for r in inputs.values() for c in r.get('required_columns',[])},'input_contract':inputs,'output_contract':outputs,'validation_parameters':{'author_decisions':{k:None for k in questions}},'author_input_needed':[qpath('validation_parameters.author_decisions.'+k,v) for k,v in questions.items()]}

def correct_manifest(manifest,provenance):
    m=copy.deepcopy(manifest);family=m['name'];stat=m['modules']['statistics']
    if family==POISSON:
        stat['steps'][0]['parameters'].pop('link',None);stat['steps'][0]['parameters']['link_ref']='design_parameters.link'
        stat['steps'][0]['operation']='Fit count ~ group + (1 | cluster) with glmmTMB and Poisson family only after the author supplies the link. The source calls poisson() without a link argument; do not promote its default-related comment to an explicit setting.'
        set_stat_question(stat,'link','Specify the Poisson link; no explicit link argument is present in the source call.')
        m['provenance']['sources'][0]['evidence']='Lines 149-163: Poisson mixed fit, summary, residual simulation, overdispersion and group contrasts. Line 153 calls poisson() without an explicit link; no default is expanded.'
    elif family==ZERO:
        # Source rate/class/count is independent of the diagnostic model branch.
        stat['steps']=numbered([s for s in stat['steps'] if s['title'] in ['Simulate model residuals','Test zero inflation']],'STAT')
        sourcecols=['success','failure','group','block','cluster','observation_id']
        data=role('analysis_ready_data',sourcecols+['rate','zero_rate_class'],['observation_id'])
        counts=role('zero_rate_counts',['group','block','cluster','zero_rate_class','n'],['group','block','cluster','zero_rate_class'])
        prepquestions={'zero_denominator':'Specify handling of success + failure equal to zero before calculating rates.','group_roles':'Identify the grouping roles used in the observed zero-rate count table.','missing_data_policy':'Specify the missing/nonfinite-data policy for the observed count input.'}
        psteps=[atom('Calculate observed success rates','observed_count_data','Calculate success / (success + failure) without fitting or simulating any model.','observed_rate_data',{'expression':'success / (success + failure)','zero_denominator_policy_ref':'validation_parameters.author_decisions.zero_denominator'},'Count roles and denominator policy are resolved.','Stop for invalid counts or unresolved zero-denominator handling; do not drop observations silently.'),atom('Classify zero success rates','observed_rate_data','Classify rate == 0 as zero and each other valid rate as nonzero, retaining the original observation and grouping columns.','analysis_ready_data',{'predicate':'rate == 0','classes':['zero','nonzero']},'The observed rate column is valid.','Stop when missing/nonfinite rate handling is unresolved.'),atom('Count observed zero-rate classes','analysis_ready_data','Count rows by group, block, cluster and zero-rate class; the count is descriptive, not an independent-replicate count.','zero_rate_counts',{'group_by':['group','block','cluster','zero_rate_class'],'summary':'n()'},'Grouping roles are resolved.','Stop if grouping metadata are absent or ambiguous.')]
        m['modules']['preprocessing']=prep_module('Derive observed success rates, zero/nonzero classes and descriptive grouped row counts.',{'observed_count_data':role('observed_count_data',sourcecols,['observation_id'])},{'analysis_ready_data':data,'zero_rate_counts':counts},psteps,prepquestions,'Use the observed count rows associated with the supplied fitted model. The source performs this branch after the DHARMa calls, but neither branch consumes the other’s result. analysis_ready_data is the actual rate/class intermediate, not an invented passthrough transformation.')
        for key in prepquestions:stat['design_parameters'].pop(key,None)
        stat['author_input_needed']=[q for q in stat['author_input_needed'] if q['path'].split('.')[-1] not in prepquestions]
        stat['execution_readiness']['blocked_by']=['design_parameters.'+k for k,v in stat['design_parameters'].items() if v is None]
        stat['scope']='Simulate residuals and test zero inflation in the supplied fitted binomial model; no observed-data transformation is an inference step.'
        stat['input_contract']['analysis_ready_data']=copy.deepcopy(data)
        stat['input_contract']['zero_rate_counts']=copy.deepcopy(counts)
        stat['input_contract_text']='fitted_model is the sole computational input to DHARMa; analysis_ready_data and zero_rate_counts are associated observed-data evidence, never substituted for the fitted-model response or simulation result. PREP and STAT are independent branches sharing model/sample provenance; the source orders STAT before PREP.'
        stat['output_contract'].pop('zero_rate_counts',None)
        stat['output_contract_text']='Return simulated_residuals and zero_inflation_diagnostic only; observed zero_rate_counts remains a PREP output.'
        stat['out_of_scope_text']='No rate calculation, classification, aggregation, model fitting, model replacement, contrast, letter display or plotting.'
        m['provenance']['sources'][0]['evidence']='Lines 163-166: supplied-model residual simulation and zero-inflation test (STAT). Lines 169-177: rate formula, zero/nonzero classification and grouped row count (PREP); the observed branch does not feed DHARMa.'
    else:
        oldsteps={s['title']:s for mod in m['modules'].values() for s in mod['steps']}
        test=copy.deepcopy(oldsteps['Compute the Welch comparison']);test['input']='analysis_ready_data'
        audit=copy.deepcopy(oldsteps['Assemble the Welch audit row']);audit['input']='welch_test_result, welch_group_summary and ordered_group_means'
        difference=atom('Calculate the ordered mean difference','ordered_group_means','Calculate mean_a - mean_b from the two extracted observed group means; preserve the direction used by the ordered Welch comparison.','ordered_mean_difference',{'formula':'mean_a - mean_b'},'Both group means and the declared ordering are available.','Stop if either group mean is absent or the test uses a different group order.')
        audit['input']='welch_test_result, welch_group_summary and ordered_mean_difference'
        stat['steps']=numbered([test,difference,audit],'STAT')
        data=role('analysis_ready_data',['response','group','observation_id'],['observation_id'])
        summaries=role('welch_group_summary',['group','n','mean','sd'],['group'])
        means=role('ordered_group_means',['group_position','group','mean'],['group_position'])
        pairref='validation_parameters.author_decisions.ordered_group_pair'
        psteps=[atom('Select the two-group nonmissing test sample','observed_response_data','Retain rows with nonmissing response and group in the declared ordered pair only.','selected_welch_sample',{'missing_response':'exclude','ordered_group_pair_ref':pairref},'The ordered group pair is supplied.','Stop for unresolved pair membership, nonfinite retained values or unauthorized longitudinal pooling.'),atom('Order the test-group factor','selected_welch_sample','Set group factor levels to group_a then group_b, preserving every selected row.','analysis_ready_data',{'ordered_roles':['group_a','group_b'],'ordered_group_pair_ref':pairref},'The selected sample contains both declared groups.','Stop if either required group is absent or ordering is unresolved.'),atom('Summarize the two test groups','analysis_ready_data','Compute row count, mean and sample standard deviation by group; row count does not establish independent replication.','welch_group_summary',{'group_by':['group'],'statistics':['n()','mean(response)','sd(response)']},'The same filtered/factored data used by the Welch test are available.','Stop if summary rows refer to a different sample or independent units are inferred from row count.'),atom('Extract the ordered group means','welch_group_summary','Select the mean for group_a and the mean for group_b according to the declared pair, retaining each group identity and position without calculating an inferential result.','ordered_group_means',{'ordered_group_pair_ref':pairref,'value_column':'mean'},'Exactly one summary row exists for each declared group.','Stop if either mean is missing or duplicated.')]
        m['modules']['preprocessing']=prep_module('Prepare the ordered two-group sample and its descriptive summaries and extracted means.',{'observed_response_data':role('observed_response_data',['response','group','observation_id'],['observation_id'])},{'analysis_ready_data':data,'welch_group_summary':summaries,'ordered_group_means':means},psteps,{'ordered_group_pair':'Specify the ordered pair group_a then group_b to retain.'},'The source filters/factors at lines 48-55, tests at 57-60, summarizes/extracts means at 62-75, then assembles results at 77-104. Both descriptive summaries and Welch inference depend on the same prepared sample, not on each other; grouping PREP steps here expresses that partial dependency rather than claiming a different adopted source order.')
        stat['input_contract']={'analysis_ready_data':copy.deepcopy(data),'welch_group_summary':copy.deepcopy(summaries),'ordered_group_means':copy.deepcopy(means)}
        stat['input_contract_text']='The Welch test consumes analysis_ready_data. Result assembly consumes that test and the PREP summaries/extracted means from the identical ordered sample. Source order is filter/factor, test, group summaries/mean extraction, result assembly; the summaries are logically independent of the test result.'
        for q in stat['author_input_needed']:
            if q['path']=='design_parameters.comparison_family':q['question']='AUTHOR_INPUT_NEEDED: Define the comparison-family identity and intended inferential scope for the PREP-selected ordered pair.'
        stat['out_of_scope_text']='Filtering, factor ordering, descriptive aggregation and group-mean extraction belong to PREP. No normality test, repeated-measures inference, model fitting, multiplicity adjustment, EMM or letters. Unresolved upper-longitudinal applicability remains a stop, not evidence against standalone Welch validity.'
        m['provenance']['sources'][0]['evidence']='Lines 48-55 PREP: nonmissing pair filter and factor order; 57-60 STAT: Welch test; 62-75 PREP: group n/mean/sd and mean extraction; 77-104 STAT: ordered mean difference and complete audit result. Source stage order is preserved as provenance; no test result is used to compute descriptive summaries.'
    if family in {ZERO,WELCH}:
        rows=[p for p in provenance if p['canonical_family']==family and p['action']=='create_new'];sid=m['provenance']['sources'][0]['source_id']
        stepids={module:[s['id'] for s in m['modules'][module]['steps']] for module in ['preprocessing','statistics']}
        mapping={ZERO:{OLD_IDS[ZERO]:stepids['statistics'],ZERO_PREP:stepids['preprocessing']},WELCH:{WELCH_SAMPLE:stepids['preprocessing'][:2],WELCH_SUMMARY:stepids['preprocessing'][2:],OLD_IDS[WELCH]:stepids['statistics'][:1],WELCH_RESULT:stepids['statistics'][1:]}}[family]
        m['operation_step_coverage']=[{'operation_id':p['operation_id'],'canonical_step_ids':mapping[p['operation_id']],'evidence_source_ids':[sid]} for p in rows]
        m['provenance']['implementation_variants']=[{'variant_id':'variant-'+sha(p['operation_id'].encode())[:16],'operation_ids':[p['operation_id']],'evidence_source_ids':[sid],'compatibility':'compatible','applicability':p['operation_summary']+' Apply only with resolved input roles and design; source stage order does not impose a dependency absent from the source.'} for p in rows]
    return m

def correct_roster(roster,manifests):
    result=copy.deepcopy(roster)
    for entry in result['families']:
        family=entry['family']
        if family not in AFFECTED:continue
        m=manifests[family];entry['operation_ids']=sorted(c['operation_id'] for c in m['operation_step_coverage'])
        for review in entry['review_items']:
            review.update(status='completed')
            if review['code'] in {'semantic-step-ordering','semantic-step-consolidation','module-contract-roles','module-contract-unique-keys','source-parameter-context-normalization'}:
                review['evidence']='O075 bounded correction: explicit PREP/STAT stage assignments and exact handoff shapes preserve source operations, arithmetic and partial dependencies; Poisson link is author-supplied rather than inferred from a default comment.'
            if review['code']=='scientific-readiness':review['evidence']='All unresolved STAT design leaves remain singly author-linked and blocked; PREP selection/validity decisions have their own singly linked null leaves. Independent v12 verification remains pending.'
        entry['amendment_review']={'operation':'O075','independent_acceptance':'pending','module_step_counts':{k:len(v['steps']) for k,v in m['modules'].items()},'question_migration':'Zero count-data validity/grouping questions move to PREP; Welch pair ordering is separate from STAT comparison-family scope. No source question is answered or discarded.'}
        if family==WELCH:
            for item in entry.get('author_decision_consolidations',[]):
                if item['source_field']=='confirm_the_intended_pre_experimental_comparison_pairs_and_family':
                    item['resolved_paths']=['modules.preprocessing.validation_parameters.author_decisions.ordered_group_pair','modules.statistics.design_parameters.comparison_family']
                    item['rationale']='O075 separates source group-pair/order selection from comparison-family identity, retaining both unanswered decisions in their owning modules.'
    return result

def capture_baseline(parents):
    path=ART/'atomic-analysis-v12-authoring-baseline.json'
    if path.exists():raise ValueError('Baseline already exists; never replace an authoring baseline.')
    families=[r['canonical_family'] for r in parse(parents['analysis-family-catalog-v11.tsv'])]
    documents={name:json.loads((MROOT/(name+'.json')).read_text()) for name in families}
    keys=['manifest_schema_version','name','description','display_name','short_description','default_prompt','bindings']
    preserved={name:{key:documents[name][key] for key in keys} | {'family_decisions':documents[name]['provenance']['family_decisions'],'source_locators':[{k:v for k,v in s.items() if k!='evidence'} for s in documents[name]['provenance']['sources']]} for name in sorted(AFFECTED)}
    roster=json.loads((ART/'atomic-analysis-review-statistics.json').read_text())
    result={'schema_version':'1.0','operation':'O075','parent_manifest_semantic_sha256':{name:semantic_digest(value) for name,value in sorted(documents.items())},'preserved_affected_fields':preserved,'unaffected_statistics_roster_sha256':{entry['family']:rowhash(entry) for entry in roster['families'] if entry['family'] not in AFFECTED},'parent_question_paths':{name:{module:[q['path'] for q in value['author_input_needed']] for module,value in documents[name]['modules'].items()} for name in sorted(AFFECTED)},'scope':'Read-only baseline for exact preservation of the other 63 manifests and 19 unaffected statistics roster entries; manifest binding hashes may later be updated only by the accepting coordinator.'}
    path.write_bytes(jsonbytes(result))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');parser.add_argument('--correct-manifests',action='store_true');parser.add_argument('--capture-baseline',action='store_true');args=parser.parse_args()
    parents=load_parents();outputs=render_tables(parents)
    if args.capture_baseline:capture_baseline(parents)
    if args.write:
        for name,content in outputs.items():(ART/name).write_bytes(content)
    if args.correct_manifests:
        provenance=parse(outputs['analysis-operation-provenance-v12.tsv']);fixed={}
        for family in sorted(AFFECTED):
            path=MROOT/(family+'.json');fixed[family]=correct_manifest(json.loads(path.read_text()),provenance);path.write_bytes(jsonbytes(fixed[family]))
        path=ART/'atomic-analysis-review-statistics.json';path.write_bytes(jsonbytes(correct_roster(json.loads(path.read_text()),fixed)))
    print(json.dumps({name:sha(content) for name,content in outputs.items()},indent=2))

if __name__=='__main__':main()
