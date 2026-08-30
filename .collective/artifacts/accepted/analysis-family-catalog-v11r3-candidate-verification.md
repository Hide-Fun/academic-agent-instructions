# Independent verification of atomic catalog v11r3 candidate (O065)

## Disposition

`REUSE_AUDIT`

The candidate closes all O062 source-to-contract findings and is accepted for the current-Skill reuse audit. This accepts static family/variant boundaries, not scientific runtime validity or any unresolved design/helper semantics.

## Confirmed corrections

- **Binomial denominator preparation:** catalog row 7 and provenance row 412, `opv10-48bb55cc5cf93653`, now claim success/failure construction and approximate-integrality checking only. `suetsugulab_bait2026/0224_habenaria/analysis.qmd:278-288` supports those operations and the `1e-6` integrality tolerance, not a boundary audit. `boundary_count_policy` remains unresolved.
- **NMDS alternatives:** catalog row 49 and provenance row 438, `opv3-85a0205415605dd8`, no longer claim leader lines. Its source `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:703-820` contains hulls, points, nudged labels, and a legend. The separate `op-b28ba1f5544a101b` variant remains unchanged and is bound to `create_nmds_leader_lines_figure.R:229-331`, including the segment layer at line 249. The family contract makes leader lines variant-dependent.
- **Occurrence coordinates:** catalog row 50 and provenance row 96, `op-44a316495a7aaf7c`, match binding, nonmissing-latitude filtering, display-label derivation, and spatial conversion in `global_pattern_mhp/analysis.R:143-153`. Paired-coordinate, range, finiteness, and duplicate policies are explicitly unresolved input preconditions, not implemented audits.
- **Feature labels:** catalog row 13 and provenance rows 448/454 match mapping construction and column renaming in `temporal_turnover_of_sceptridium/script/01_preprocess_data.R:63-70`. Independently confirmed uniqueness/collision policy is an input precondition and its author question remains null.

## Exact diff and source closure

Independent CSV/JSON comparison found exactly four `semantic_contract` cells, one catalog `implementation_variants` cell containing only the no-leader NMDS `stage_summary` change, and one matching provenance `operation_summary` change relative to v11r2. Reconciliation is byte-identical. All other values, order, questions, scientific parameters, source locators, and readiness fields are unchanged.

All 453 provenance rows were independently checked against 177 current source files; every SHA-256 and line bound matched.

- Lineage: 416 base + 35 contained active split + 1 adjacent-source active + 1 blocked split = 453.
- Actions: active 90, blocked 358, excluded 5.
- Families: 66, with PREP 31 / STAT 22 / VIZ 13.
- Active operations: PREP 40 / STAT 33 / VIZ 17.
- Every v9 active operation is reconciled once; active locator overlap is zero.
- All 22 STAT families retain the four unresolved design fields and blocked readiness.

## Deterministic and adversarial verification

All three validators completed with exit code 0. Structural validation confirmed 14 superseded-parent gap accounts. Safety validation confirmed active source hashes/bounds, eleven mandatory blocks, the blocked dbRDA prefix, and six safety fixtures. Semantic validation confirmed fourteen base summaries, thirty-six child summaries, seven stage guards, sixty-six family claim closures, question/design/module protection, and all four complete O062 mutated-ledger regressions.

Fourteen additional independent complete-ledger mutations were rejected: false adjacent containment, facts injected into blocked dbRDA, mandatory/conflicted or superseded parent activation, STAT readiness or design-question removal, false handoff, context leakage, fit/diagnosis injected into contrast-only evidence, Bray moved to STAT, named-question removal, active overlap, and both older nested-diagnosis and occurrence-duplicate regressions. High-impact semantic mutations also adjusted the prior-version side where needed so rejection reached the semantic guard rather than only an exact-diff mismatch.

An isolated fresh build reproduced catalog, provenance, reconciliation, summary, and corrections byte-for-byte.

## Hashes

- catalog: `05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561`
- provenance: `32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d`
- reconciliation: `76d105c5db6b147b51762e471db6f0ea30816e4360513401ac30e7d776eace41`
- summary: `1a97317f9c32cbfa8f64773f511c9a70f72d9488af290cc65f722367245d3129`
- corrections: `bb40d939a67cff327a9da3ee4e6d2b316ed17cefebed6afb70ac2927580641aa`
- builder: `e6a138e465debf2688c9529c81332251f8f4dc8a3b014467c5dd8344d9a47db4`
- structural validator: `b4875be89c6ab423d8792ac3e5681de063cf66f81579bbc5c3b14060c38b9c3d`
- safety validator: `8da96bfa03aa72ba68ec8807d9c4909f30622308fc6263fe5859af955e05dfa9`
- semantic validator: `859ce9979ee44e0b7afe2c381c09e87d5b979506e543a187d0c909f5446412fc`

## Verification limits

Current contracts and all ninety variant summaries were reconsidered. Unchanged portions are supported by the existing complete O062 source review and exact diff closure; this operation does not claim a new word-by-word audit of all ninety blocks. Additional join, GUniFrac, richness, integer-parse, and embedding-join checks treated “validated” and “after validation” as explicit input preconditions, not as evidence that the source implements those checks.

Dynamic isotope helper semantics, scientific runtime validity, dependency-helper completeness, and existing-Skill reuse suitability remain unverified. Regular-expression guards do not prove general natural-language equivalence. No repository/source files were edited and no original analysis, model, plot, pipeline, download, or network operation was executed.

