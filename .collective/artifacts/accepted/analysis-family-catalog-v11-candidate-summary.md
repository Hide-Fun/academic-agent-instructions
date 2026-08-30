# Atomic analysis v11 candidate summary

O059 closes the independent O054 contradictions before any current-Skill reuse decision.
The build is static: no source analysis, model, plot, pipeline, import, download, or network operation was executed.

## Counts

- Base lineage rows preserved: 416
- Active contained split lineages: 35
- Active adjacent-source lineages: 1
- Locator-only blocked split lineages: 1
- Total provenance rows: 453
- Actions: `{"blocked_unresolved":358,"create_new":90,"excluded_nonanalysis":5}`
- Active atomic operations: 90
- Candidate atomic families: 66
- Modules: `{"PREP":31,"STAT":22,"VIZ":13}`
- Readiness: `{"blocked":22,"review_required":44}`
- Reconciliation dispositions: `{"block":12,"correct":22,"merge":8,"split":79}`

## Safety and atomicity

- All 84 v9 active operations are reconciled exactly once; superseded/conflicted parents remain locator-only and exact children retain parent lineage.
- The one active range extending before its v9 parent is recorded as an independent adjacent-source lineage with the substantive extension identified explicitly.
- The unclosed dbRDA function prefix is retained as a locator-only blocked STAT lineage and contributes no implementation facts.
- Every surviving operation maps to exactly one single-module atomic family.
- Duplicate or subset locators are variants, not sequential steps.
- Every STAT family is blocked on null experimental_unit, replicate_structure, block_role, and comparison_family.
- Dynamic delta, dynamic epsilon, and multiresponse isotope candidates remain undecided for the later five-gate reuse audit.
- Apparent SD/variance, raw/thresholded support, unresolved helper, provenance-gap contrast, taxon-helper overlap, and warning-state conflicts are blocked; penalty/prior uncertainty remains an explicit execution block in its STAT contract.

## Input fingerprints

- v9 catalog SHA256: `2d88afa998cc4432e57af3e1bf867a2d43a0baa36f2b07941d102bb418c01e1d`
- v9 provenance SHA256: `74ee3dc99a81f860a098b88e0ac5260dc7be5d15a8ce09be6e3a7c91c8d4fd27`
- semantic preflight A SHA256: `f0210a1d0765ae44e410adc29302b472363a48dba4371629a0510dc980337777`
- semantic preflight B SHA256: `a250418c027e374d15729a23eee0af55198fd7eba7eb45b4634546fd318dcb55`
- O054 verification SHA256: `7acd3e7dc1004defaf3a0f9022edb304fa240cfd99f8d213a15efa6875d77c7a`
