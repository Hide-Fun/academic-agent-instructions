# Final v11 catalog and reuse verification — O052 / I052

Disposition: **AUTHOR_MANIFESTS**. A fresh read-only operator found no current contradiction preventing specification authoring. This is not approval to execute an analysis or to resolve unknown scientific decisions by assumption.

## Confirmed

- Final catalog, provenance and reuse audit are byte-identical to their accepted candidate counterparts (3/3).
- There are 66 families: PREP 31, STAT 22, VIZ 13. Provenance has 453 rows: active 90, blocked 358, excluded 5.
- An independent harness checked all 453 source hashes and line bounds against 177 files.
- The current baseline has 27 personal Skills and 152 regular files. SKILL.md hashes, complete bundle hashes and inventory file lists agree.
- The 66-by-27 matrix has exactly 1,782 unique pairs: 13 plausible and 1,769 nonplausible. Fifty-five families have no plausible candidate. The first failed gate is intent for 1,769 pairs, canonical operations for 8, and invariant/scope for 5. Every later gate is unevaluated.
- No pair establishes all five reuse conditions or a proven backward-compatible extension. The 66 create_new decisions agree with the final catalog.
- All 22 STAT families remain blocked. Four required design fields are null in every variant. There are 155 STAT questions and 432 questions across all families.
- All five final outputs were independently regenerated through the builder's rendering functions in memory and matched exactly. The verifier did not create fresh rebuild files.

## Direct source and Skill checks

Source locators below are relative to the Github collection root. Skill locators are relative to this repository.

| Evidence | Independent observation |
| --- | --- |
| `.collective/artifacts/accepted/skill-packaging-contract.md:97-107` | Reuse requires all five conditions; packaging differences alone cannot justify duplication. Current rejection reasons do not rely on packaging. |
| `suetsugulab_bait2026/0224_habenaria/analysis.qmd:278-288` | Success/failure construction and approximate-integrality tolerance 1e-6, not a boundary audit. |
| `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:731-820` and `scripts/create_nmds_leader_lines_figure.R:249-260` in that repository | The former has hull/points/nudged labels/legend without leader segments; the latter has segments. Variant-dependent wording is correct. |
| `global_pattern_mhp/analysis.R:143-153` | Bind, nonmissing-latitude filter, display label and spatial conversion; paired/range/finite/duplicate policies remain input preconditions. |
| `temporal_turnover_of_sceptridium/script/01_preprocess_data.R:63-70` | Mapping and rename are implemented; uniqueness/collision confirmation is a separate precondition. |
| `.agents/skills/isotope-statistical-processing/scripts/isotope_statistical_processing.R:337-354` | A nonempty unique response subset is allowed; mandatory-all-four is not a valid rejection premise. |
| Same Skill script, `279-334,431-460` | The public fit runner attempts diagnostics, EMM, contrasts and CLD. Fit-only, supplied-model contrast-only and Welch are not equivalent operations. |
| Same Skill script, `91-96,279-284` | Interactions/covariates are rejected and the EMM grid is fixed to label with equal weights; factorial all-cell comparison is not established. |
| `.agents/skills/isotope-plot-delta/references/plot-spec.json:21-25` and `isotope20250227/script/analysis.R:425-426` | Fixed axes/ratio 0.6 differ from helper-based dynamic limits/ratio 0.65 with unresolved helper semantics. |
| `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:251-306,365-420` | Seasonal delta/epsilon views are both carbon-versus-nitrogen bivariate plots. Their scale/theme/annotation/uncertainty contracts are not proven equivalent to the current fixed Skills. |
| `.agents/skills/select-phylogeny-sequences/scripts/score_candidates.py:112-166` and `.agents/skills/unite-taxon-phylogeny/SKILL.md:10-24,54-78` | Tier/flag assignment and a mandatory two-outgroup ITS workflow do not establish the independent diversity-stratified sampler or record-preparation contract. |
| `.agents/skills/isotope-data-processing/SKILL.md:11-16,29-34` | Calibration/reference/epsilon construction is not an independent callable temporal-subsetting or response-table preparation contract. |
| `.agents/skills/optimize-map-labels/SKILL.md:14-20` | Existing-map label-coordinate optimization is not occurrence-point preparation or prepared-NMDS rendering. |

All 27 current triggers and all 66 semantic contracts were compared directly. Shared vocabulary alone did not make manuscript editing, submission audits, setup, artifact organization, tree drawing or rDNA workflow recommendation plausible atomic-analysis reuse candidates.

## Contradicted interpretations

No new contradiction was found in the frozen artifacts. Direct source checks contradict the superseded claims that all four isotope responses are mandatory, seasonal plots are univariate, every NMDS variant has leader lines, or source code implements paired-coordinate and label-collision auditing. Final v11 does not retain those claims.

## Evidence-backed but unverified and unresolved

- This was not a new word-by-word review of every active source block. Unchanged semantic source closure relies on the O065 accepted report (SHA-256 below) plus exact byte parity; the source groups listed above were read directly again.
- Dynamic-helper internals, model validity, rendered plots and source-pipeline behavior remain untested.
- The pre-experimental isotope preparation question about inclusion in a higher-level longitudinal contract remains an unresolved applicability decision. Its separate preparation path (`04_pre_experimental_normality_welch_audit.R:109-129` in its source repository) is not contradicted. Manifests must distinguish the standalone operation from higher-level inclusion and stop when the required decision is missing.
- A new extension's backward compatibility has not been demonstrated; no proposed extension is treated as an existing branch.
- Blocked locator-only rows and excluded nonanalysis rows are not authorized package implementations.

## Commands and checks

- `python3 .collective/artifacts/accepted/validate-analysis-family-catalog-v11.py --root . --phase pre-generation`: exit 0.
- The same command with `--phase frozen`: exit 0.
- Inherited structural, safety and semantic validators passed, including the four complete-ledger O062 regressions.
- Current reuse validation rejected 31 mutation fixtures. Each final-validation phase rejected 41 input/output/full-table mutations.
- Independent read-only harness passed parity, inventory, matrix closure, gate ordering, STAT null/blocking, source hash/bounds and in-memory rendering checks. Its initial run stopped because the verifier transcribed an unevaluated-status token incorrectly; after correcting the harness to the actual schema it passed. This was not an artifact defect.
- No source analysis, model, plot, pipeline, network request or installation was executed.

## Accepted bindings

- catalog: `05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561`
- provenance: `32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d`
- final reuse audit: `bc02dff05c494bb6df95f51f322272914d8b9fddd21908e95ad5d01ed5168a5d`
- final summary: `eeb99ae44cf61fca8c887b0c7c87b092f9e8594da71a72c778a6d2e710afa644`
- final corrections: `924a61004e8bdc2b8b16299dfddaf40678ae1b56ebdd351b1fdba7c92b54dc50`
- final validator: `369e85a8ce94614627bd4d171d8ec1159a9f8089bf587f9c0387e42331e0e438`
- reuse matrix: `2a5add3201659456b08f3756111ff1d29879bc6a43e9874247fd4d29ed2a851a`
- baseline inventory: `8f906f0362fe19ac92b360e8df1ea3f3d46be33dd57c642dfdb6dc4d20a93af3`
- O065 report: `61ddb7d4f0b70b44fd09c72fa2dce997a9866e77baa1e7a9a991f1c253b93c12`
- packaging contract: `7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2`

AUTHOR_MANIFESTS
