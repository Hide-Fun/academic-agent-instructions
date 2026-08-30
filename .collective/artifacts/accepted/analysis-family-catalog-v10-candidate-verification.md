# Independent verification of the atomic v10 candidate

## Disposition

`RECONCILE`

The candidate is structurally deterministic and substantially safer than v9, but it is not yet ready for the existing-Skill reuse audit. The independent verifier re-read source blocks without executing or importing original analysis code and found exact lineage, module, stage-summary, and author-question contradictions that the deterministic validators do not detect.

## Confirmed

- Structural validator: `PASS base_lineage=416 split_children=36 total_lineage=452 v9_active_reconciled_once=84 active=90 blocked=357 excluded=5 families=66 exact_family_closure=66`.
- Safety validator: `PASS active_safe_bounds=90 exact_hashes=90 split_children=36 mandatory_conflict_blocks=11 negative_fixtures=6`.
- Semantic validator: `PASS families=66 active=90 base_operations=84 split_children=36 mandatory_conflict_blocks=11 stat_design_fields=4 active_overlaps=0 negative_fixture_classes=7`.
- Independent lineage recomputation found 452 unique operation IDs over 177 source files. All current file hashes and bounds matched.
- A clean deterministic rebuild reproduced all five candidate artifacts byte-for-byte.
- All 23 STAT families are blocked and carry the four critical design fields. PREP and VIZ families are review-required.
- Eleven mandatory semantic-conflict rows are blocked with generic empty semantic payloads. No reuse decision has yet been made.

## Contradicted

### 1. One split child exceeds its claimed parent evidence

`opv10-a3149271851bb2a2` names `op-24a21d1cdf4dadeb` as its parent but spans `case_study1_amino_acids_mh/scripts/delta_lmm.R:37-53`; the v9 parent begins at line 47. Lines 37-46 contain substantive classification logic. The current structural validator checks parent existence but not child containment or explicit parent-gap accounting.

Required correction: narrow the child to evidence within the parent or introduce an explicitly sourced adjacent operation with its own lineage justification. Do not imply that lines 37-46 were contained by the parent.

### 2. dbRDA reconciliation omits the inferential stage

The builder describes the parent as replaced by PREP and STAT children, but only the PREP child at `biogeography_monotropastrum3/scripts/14_rus_dbrda_latlon_analysis.R:190-206` is present. Lines 209-227 contain the dbRDA fit and overall/term permutation tests. If the range cannot be accepted as a complete callable implementation, it still requires a blocked provenance child and an explicit catalog stop reason rather than disappearing from lineage.

Required correction: add a blocked STAT child for 209-227 with formula, experimental unit, conditioning, seed, permutation count, strata, and comparison family unresolved; account for its syntax/context limitation explicitly.

### 3. Bray distance calculation is assigned to STAT

`op-ec94ee68b286f0f5` only calculates `vegdist(..., method="bray")`. It is a derived distance object, not an inferential comparison, and belongs to PREP under the atomic prompt. The current STAT classification adds irrelevant experimental-design and comparison-family blockers.

Required correction: reclassify `compositional-bray-distance-calculation` as PREP/review-required and ask about composition identity, nonnegative/finite/NA policy, sample/feature grain, zero handling, and distance applicability.

### 4. Several operation summaries import neighboring stages

Representative contradictions:

- `op-a7984e7503e65285` at `kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:194-196` contains Tukey contrast/summary only but claims fitting and diagnosis.
- The associated fit at lines 154-160 contains no diagnosis; diagnosis is a separate 162-177 stage.
- Gamma contrast-only and letters-only children at `suetsugulab_bait2026/0224_habenaria/analysis.qmd:250-265` repeat a fit/diagnose/contrast summary.
- The beta-binomial posthoc child at lines 309-324 repeats fit and diagnosis claims.

Required correction: make every active operation summary exact to its own locator. Preserve ordered fit, diagnostic, contrast, and display stages without calling downstream stages complete alternative implementations.

### 5. Author questions are generic, stale, or incomplete

- Amplicon type-feature aggregation still asks whether filtering occurs before or after aggregation, although the source establishes post-aggregation filtering. Ask instead for type-code semantics, exclusion rationale, NA, and duplicate policy.
- Categorical evidence priority aggregation lacks explicit dictionary, precedence, empty fallback, unknown-code, and mixed-known/unknown questions.
- Occurrence coordinate preparation lacks explicit longitude and latitude missingness, finiteness, range, invalid-coordinate, duplicate, and unique-key decisions, and overstates duplicate resolution absent from source.
- Prepared-backbone rank subsetting has null target rank/value but no matching author decisions.
- Demultiplexed length summary lacks sample-key and length-field semantic questions.
- Dynamic delta/epsilon candidates record an unresolved helper but do not directly ask for its data-derived limit rule and fixed-versus-dynamic branch semantics.

Required correction: add the exact named questions and bind every null or unresolved contract value to readiness/blocked-by as appropriate.

## Evidence-backed but not yet certified

The remaining high-impact clusters generally follow the preflight split/block direction, and all current bounds and hashes are valid. Because the exact lineage and semantic closure assertions above are false, the other family contracts remain candidate-level until the corrected build and strengthened validators pass.

## Excluded from this verification

- Runtime scientific correctness and result validity.
- Execution of original analyses, models, plots, pipelines, external helpers, downloads, or network operations.
- Existing-Skill reuse or extension decisions.

## Validator corrections required

The next validator revision must reject:

1. an active child outside its stated parent without explicit adjacent-source lineage;
2. substantive parent gaps without a blocked or excluded reconciliation row;
3. non-inferential distance/embedding construction classified as STAT;
4. fit/diagnose claims on contrast-, marginal-mean-, or CLD-only locators;
5. generic policy questions where the preflight identified exact named unresolved decisions.
