# Atomic analysis v11r3 candidate summary

O064 closes all four O062 findings without executing original analyses, models, plots, pipelines, downloads, or network actions.

## Preserved closure

- Provenance rows: 453; active operations: 90; families: 66.
- Actions: {"blocked_unresolved":358,"create_new":90,"excluded_nonanalysis":5}
- Family modules: {"PREP":31,"STAT":22,"VIZ":13}
- Active operation modules: {"PREP":40,"STAT":33,"VIZ":17}
- Lineage, locators, actions, memberships, scientific parameter values, author questions, readiness, and the reconciliation ledger are unchanged.

## Exact changes

- Four family semantic_contract cells changed; one NMDS implementation_variants cell changes only its no-leader stage_summary.
- One provenance operation_summary changed: opv3-85a0205415605dd8.
- Binomial denominator preparation claims approximate-integrality audit, not boundary audit.
- NMDS leader lines are variant-dependent; the no-leader alternative no longer claims them.
- Occurrence coordinate policies are unresolved input preconditions, not implemented source audits.
- Feature-map uniqueness and collision handling are independently confirmed input preconditions, not implemented guarantees.

## Input hashes

- analysis-family-catalog-v11r2-candidate-verification.md: c7fb80314dbaba65259df69b6a3ce2852cfe9090f5188ec43f7859e91c3e21af
- analysis-family-catalog-v11r2-candidate.tsv: 1f6f066523b1f9ec595664b251659704f12db3aea3693ba3dcd38dcbc0fcebfb
- analysis-operation-provenance-v11r2-candidate.tsv: 38aad9bf8c07611e8c574cad480d6f54e570e6c8c1d94fe56895be212ba16b15
- atomic-family-reconciliation-v11r2.tsv: 76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41

## Output ledger hashes

- analysis-family-catalog-v11r3-candidate.tsv: 05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561
- analysis-operation-provenance-v11r3-candidate.tsv: 32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d
- atomic-family-reconciliation-v11r3.tsv: 76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41

## Limits

This is a source-bound static specification candidate. Scientific runtime behavior and existing-Skill reuse are not validated.
