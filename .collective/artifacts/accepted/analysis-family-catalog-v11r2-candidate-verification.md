# Independent verification of atomic catalog v11r2 candidate (O062)

## Disposition

`RECONCILE`

All 66 family contracts were compared with the 90 active operation summaries and every active source block. Structural closure, source binding, deterministic reproduction, and the two O060 corrections are confirmed. Two additional source mismatches remain, and two output-guarantee phrases should be separated from unresolved input preconditions before reuse analysis.

## Confirmed

- Provenance has 453 rows: 416 base, 35 contained active splits, one adjacent-source active row, and one blocked locator-only split.
- Actions are active 90, blocked 358, and excluded 5.
- The 66 families contain PREP 31, STAT 22, and VIZ 13; active operation counts are PREP 40, STAT 33, and VIZ 17.
- All 453 locators across 177 source files match current SHA-256 and line bounds. There are no overlapping active locators.
- Every v9 active operation is reconciled exactly once. All 22 STAT families retain four unresolved design fields and blocked readiness.
- Relative to v11, only two catalog `semantic_contract` cells changed. Provenance and reconciliation are byte-identical.
- Both O060 contradictions are closed: occurrence no longer claims duplicate resolution, and nested-binomial claims only fitting and bound Tukey contrasts, with diagnosis retained in its separate family.

## Confirmed source mismatches

### 1. Unsupported boundary audit in binomial denominator preparation

`binomial-denominator-count-preparation`, catalog row 7, says “integer and boundary audits”. Its sole active operation is `opv10-48bb55cc5cf93653` at provenance row 412, bound to `suetsugulab_bait2026/0224_habenaria/analysis.qmd:278-288`. The source constructs success and `100 - success`, then warns when counts are not approximately integral. It contains no lower/upper-bound or negative-failure audit. `boundary_count_policy` remains unresolved, and the operation summary correctly limits the implemented audit to approximate integrality.

Minimum correction: make the family contract “Construct success/failure counts under a declared denominator assumption and audit approximate integrality.” Keep boundary policy as author input.

### 2. Leader lines transferred into the wrong NMDS alternative

`nmds-group-hull-visualization`, catalog row 49, has two alternatives. `op-b28ba1f5544a101b` is bound to `japanese_arisaema/scripts/create_nmds_leader_lines_figure.R:249-261`, which contains leader coordinates and `geom_segment`. `opv3-85a0205415605dd8`, provenance row 438, is bound to `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:703-820`, which has hulls, points, nudged labels, and a legend but no leader-line layer. Both current stage summaries nevertheless claim leader lines.

Minimum correction: remove leader lines from the latter operation summary and its catalog variant `stage_summary`; mark leader lines as variant-dependent in the family contract. Do not alter locator membership or add a new plotting operation.

## Output-guarantee ambiguities requiring clarification

These are distinguished from the two confirmed mismatches above because they could be read as required input conditions rather than source-implemented audits.

- `occurrence-coordinate-point-preparation`, catalog row 50, says “Validate paired longitude/latitude values”. The explicit source at `global_pattern_mhp/analysis.R:143-153` filters nonmissing latitude and calls `st_as_sf`; it does not implement a separate paired-coordinate, range, or finiteness policy. Library-internal validation is not denied. Separate supplied-coordinate conversion from the unresolved validation-policy precondition.
- `community-feature-label-normalization`, catalog row 13, says “Build a unique identifier-to-label mapping”. The source at `temporal_turnover_of_sceptridium/script/01_preprocess_data.R:63-70` builds a `set_names` mapping and renames columns without explicitly checking or resolving mapping uniqueness. Separate mapping construction from independently confirmed uniqueness and collision preconditions.

Phrases such as “with validated keys”, “after key and collision validation”, and “after binary and missingness validation” can legitimately state input preconditions. They were not counted as confirmed implemented functionality or as additional source mismatches. Dynamic isotope helper semantics remain unresolved and gated; this review does not establish them as implemented facts.

## Deterministic and adversarial checks

The structural, safety, and semantic validators all passed. An isolated fresh build reproduced all five accepted outputs byte-for-byte.

Independent in-memory ledger mutations were rejected for false adjacent-source containment, facts injected into blocked dbRDA, Bray distance moved to STAT, conflicted-parent activation, fit/diagnosis injected into a contrast-only summary, mandatory-block removal, STAT readiness removal, named-question deletion, and false PREP-to-STAT handoff. Both O060 family-claim regressions were also rejected.

The current family guard primarily recognizes fit, diagnosis, contrast, letters, and duplicate-resolution language. It does not reject the boundary-audit and NMDS-alternative defects above. Some of its 13 negative fixture classes are constant/regular-expression assertions rather than complete mutated-ledger runs; those were not treated as equivalent to the independent end-to-end mutation checks.

## Hashes

- catalog: `1f6f066523b1f9ec595664b251659704f12db3aea3693ba3dcd38dcbc0fcebfb`
- provenance: `38aad9bf8c07611e8c574cad480d6f54e570e6c8c1d94fe56895be212ba16b15`
- reconciliation: `76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41`
- summary: `27436bab0b9930c120e0fa043a61894f3c346aee2ec6704f02b452b0afd01538`
- corrections: `363b803ecac3e05676a31054eed65961789dfcc91a8a072dad2b3c7d325d4575`
- builder: `1abd58a17c0bd04dc601624058fcba7e4f806e5451cc1d443497df390b2c1463`

Selected source SHA-256 values:

- binomial denominator: `bde3e45b4377e57e61ed2e0220e831e579da535021bf6ce154c598e27b529771`
- nested/diagnostic: `05065f291c8ab9862445727949103b49e57bece3ca9fc86dd2e3868db3af131b`
- NMDS without leader lines: `965a4f93822107198fee8116f803c3ba44191e4bcf7d5243e6043a9fa97f53c7`
- occurrence: `3a8d4e61c99b895bc0a744da0a06e1a7549f373dc5284f3c0685fd16f0038300`
- feature-label mapping: `421b6ec9bd02f7d4f5fdcd8881ea1eb0c103b9bff7af8980db2c068701eb3241`

No repository or source files were edited. Original analyses, models, plots, pipelines, downloads, and network actions were not executed. Scientific runtime validity and existing-Skill reuse remain unverified.

