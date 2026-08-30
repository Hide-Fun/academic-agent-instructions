# Independent verification of atomic catalog v11 candidate (O060)

## Disposition

`RECONCILE`

The candidate is structurally closed, source-bound, and reproducible, and it closes the counterexamples raised against v10. It is not yet safe to feed into the existing-Skill reuse audit because two family-level semantic contracts claim behavior outside their active operation evidence.

## Confirmed

- Exact lineage closure: 416 base rows + 35 contained active splits + 1 adjacent-source active row + 1 locator-only blocked row = 453 provenance rows.
- Action closure: 90 active `create_new`, 358 `blocked_unresolved`, and 5 `excluded_nonanalysis` rows.
- Every one of the 84 active v9 operations occurs exactly once in the reconciliation ledger.
- The 90 active operations form 66 families. Family modules are PREP 31, STAT 22, and VIZ 13; operation modules are PREP 40, STAT 33, and VIZ 17.
- All 453 provenance locators across 177 source files match the current file SHA-256 and recorded line bounds.
- The O054 counterexamples are closed at operation level:
  - `opv10-a3149271851bb2a2` is explicitly adjacent-source evidence for lines 37–53, not a false child of the 47–118 parent.
  - `opv11-4710ecb186ee1a52` records the contextual dbRDA lines 209–227 as locator-only blocked lineage with no semantic facts or questions.
  - The Bray `vegdist` operation at line 555 is PREP and retains eight unresolved composition, grain, and value-policy questions.
  - Fit, diagnostic, contrast, and letter stages are confined to their own operation summaries.
  - The eight named family-question sets exactly match their operation questions and blocked links.
- Fifteen prior overcluster names are absent, active locator overlap is zero, all eleven mandatory semantic conflicts are blocked, and every STAT family has the four critical design fields unresolved and blocked.

## Deterministic checks

All three candidate validators passed independently:

- structural: exact 453-row lineage, 90 active operations, 66 families, and parent-gap accounting;
- safety: 90 safe active bounds and hashes, the adjacent/blocked split rules, and eleven mandatory conflict blocks;
- semantic: exact family/operation closure, stage guards, named questions, four STAT design fields, and zero active overlap.

A fresh build under an isolated temporary directory was byte-identical for all five accepted outputs. Accepted SHA-256 values were:

- catalog: `8e441324c4f990703ab5a82e9aa60a270ecfb41d9d34da2492d1312c6c5f8155`
- provenance: `38aad9bf8c07611e8c574cad480d6f54e570e6c8c1d94fe56895be212ba16b15`
- reconciliation: `76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41`
- summary: `f82f7c9de25e0f45b184716759315806558dd0f53ba7e3755099d2e66e37f235`
- corrections: `15a2929d4c40fd74669e1050acfaac90bd6a290657000189ae1a469003833180`

## Contradicted family contracts

### 1. Occurrence-coordinate point preparation

The `occurrence-coordinate-point-preparation` family contract says that the operation resolves duplicates. Its active source block, `global_pattern_mhp/analysis.R:143-153`, binds rows, filters missing latitude, mutates a label, and converts coordinates to a spatial object. It does not resolve duplicates. The same family correctly retains `duplicate_record_policy` as an unresolved author question, so the asserted duplicate-resolution behavior is internally inconsistent as well as unsupported.

Minimum correction: remove duplicate resolution from the family semantic contract and keep duplicate policy as unresolved author input. Add a deterministic negative fixture that rejects family-contract claims unsupported by any active operation or contradicted by a required author question.

### 2. Nested random-intercept binomial count model

The `nested-random-intercept-binomial-count-model-analysis` family contract says “fit and diagnose”. Its active variants cover model fitting at lines 154–160 and contrasts at lines 194–196. Diagnostic lines 162–177 are intentionally assigned to the separate `binomial-zero-inflation-diagnostic-audit` family. The family contract therefore crosses an already-established stage boundary.

Minimum correction: narrow the contract to fit plus its bound contrast stage; do not mention diagnosis. Add a deterministic family-level stage-closure check so that fit/diagnose/contrast/letters terminology must be supported by the active variants in that same family.

## Verification limit

The three current validators constrain operation summaries but do not perform the equivalent stage/source closure check over the family `semantic_contract`. Natural-language equivalence still requires independent source review even after adding the two focused guards above.

