# Atomic analysis v11r2 candidate summary

O061 applies exactly the two family-contract corrections required by the independent O060 verification before current-Skill reuse review.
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

## O060 reconciliation

- `occurrence-coordinate-point-preparation` no longer claims duplicate resolution; duplicate handling remains unresolved in `duplicate_record_policy`.
- `nested-random-intercept-binomial-count-model-analysis` claims only its bound fit and Tukey-contrast stages; diagnosis remains in `binomial-zero-inflation-diagnostic-audit`.
- Provenance and reconciliation ledgers are identical to immutable v11; exactly two catalog fields changed, both `semantic_contract`.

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
- v11 catalog SHA256: `8e441324c4f990703ab5a82e9aa60a270ecfb41d9d34da2492d1312c6c5f8155`
- v11 provenance SHA256: `38aad9bf8c07611e8c574cad480d6f54e570e6c8c1d94fe56895be212ba16b15`
- v11 reconciliation SHA256: `76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41`
- O060 verification SHA256: `0a271bf6d696f478fd4f1690158a221ad5c221562cb46332acf2d21c1ac9c6a9`
