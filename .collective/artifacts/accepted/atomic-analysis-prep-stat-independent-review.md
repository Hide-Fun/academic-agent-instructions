# Independent PREP/STAT review (O073)

Disposition: RECONCILE_SHARDS. This is a static specification finding, not a finding that the source numerical results are wrong.

All 53 manifests and 73 active source blocks were inspected independently: PREP31/40blocks/156steps/305questions; STAT22/33blocks/106steps/222questions. In-memory generator schema checks and per-shard semantic lint passed. All source hashes/bounds matched, 527 unknown leaves matched 527 questions, every STAT design-null path was blocked, and all 27 baseline Skills/152 files remained unchanged. Scientific execution, VIZ review and rendered-package checks were outside this operation.

## Confirmed corrections

1. Medium: `poisson-mixed-count-model-analysis.json`, statistics first step, records link `log` as an explicit argument. `dasineura_pollination_of_smilax_insularis/scripts/02_breeding_system.R:153` calls `poisson()` with no link argument; log appears only in a default-related comment. Omit the default or keep it null with an author decision, and correct its source-confirmed catalog/provenance fact.
2. Medium: `binomial-zero-inflation-diagnostic-audit.json`, STAT-03 through STAT-05, derive rate, classify zero/nonzero and count observations. `kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:169-177` is an explicit observed-table transformation, independent of DHARMa calls at 163 and 166. Preserve these operations under PREP with an explicit handoff, not an out-of-scope PREP declaration.
3. Medium: `two-group-welch-audit.json`, STAT-01/02 and STAT-04, filter missing/group values, set factor order and compute descriptive group summaries. `time_course_isotope_of_sceptridium/scripts/04_pre_experimental_normality_welch_audit.R:48-55,62-75` supports these data operations; Welch inference at 57-60 and output extraction at 77-104 belong to STAT. Preserve all stages with aligned module assignments and input/output contracts.

The v11 family catalog had the same default/module-boundary defects. A versioned, bounded amendment is required; do not silently rewrite the frozen parent or delete the observed data operations.

## Refuted concerns

Cailliez correction is explicit in the source configuration; alternative header/Bray/binomial diagnostic paths are not blindly serialized; input safety preconditions are not represented as source-implemented audits; no material author-question loss or baseline isotope replacement was found.

## Unverified

Scientific design, model convergence, numerical results, helper runtime behavior, plot quality, generated packages and VIZ were not tested. Static structural success is not scientific acceptance.

Reviewed 53-manifest set digest: `cb2ffd1cd1f6e2ffce565f5ab55b02359b6fd3702ce7cf7bb77c82be1f252f88`, using sorted filename + NUL + raw SHA256(content) + LF before a final SHA256.

The initial no-write/temporary-render mismatch was resolved by revised O073: only in-memory generator validation and semantic checks were run with bytecode disabled. No temporary files, source analysis, network calls or commits were made by the reviewer.
