# Analysis family catalog v3 independent verification

## Disposition

`RECONCILE`

The v3 validator passed, but independent static-source verification found remaining source-operation, module-boundary, parameter-retention, and reuse contradictions. Catalog v3 is not accepted for manifest authoring. No original analysis, model, plot, permutation, pipeline, or network request was executed.

## Confirmed

- Validator result: `PASS primary=370 synthetic=3 split_components=29 provenance_rows=402 catalog_families=128 provenance_actions={'blocked_unresolved': 28, 'create_new': 368, 'excluded_nonanalysis': 5, 'reuse_existing': 1} catalog_actions={'create_new': 127, 'reuse_existing': 1}`.
- The corrected event timeline PREP/VIZ blocks, Heterosmilax ordinary and penalized branches, Japanese Arisaema matrix/NMDS/VIZ/PERMANOVA blocks, dedicated leader-line visualization, amplicon QC PREP/VIZ split, AMF annotated renderer, ASTRAL/local-posterior renderer, and accession-label preparation match their recorded static blocks.
- Revoking the prior isotope reuse decisions was correct: their grouping, response, engine, and panel contracts are not contained by the existing isotope Skills.
- Five ambiguous ordinary-tree operations remain blocked, and no blocked or excluded row directly supplies a catalog implementation variant.

## Contradictions requiring v4 reconciliation

### Retained `create-sciname-phylogeny` reuse

- Family/operation: `scientific-name-phylogeny-rendering`, `op-d20da573ad65da04`.
- Source: `thrips_of_smilax_insularis/scripts/analysis.R:132-142` computes thresholded `label2`, but the executed layer at lines 162-168 maps unfiltered `label`.
- Existing Skill: `.agents/skills/create-sciname-phylogeny/scripts/render_sciname_phylogeny.R:268-278` applies the threshold rule.
- Contract impact: the operation sequence is not equivalent, so reuse criteria 3 and 4 are not established. The family is also VIZ-only while its semantic contract says it resolves scientific names; accession mapping occurs separately at source lines 81-118.
- Minimum correction: revoke reuse unless an executed thresholded-support block is found; narrow VIZ wording to already-resolved labels and represent actual unfiltered support behavior.

### Unsupported epsilon component

- Family/operation: `data-source-isotope-composite-visualization`, `op-e46dd836a1a51255`.
- Source: `isotope_of_two_cremastra/scripts/analysis.R:97-203,264-289` renders delta-carbon/delta-nitrogen panels. Epsilon fields occur only in a summary at lines 61-70; no epsilon plot layer exists in the recorded block.
- Contract impact: the epsilon plot grammar is unsupported and falsely merged with the delta variant.
- Minimum correction: move the epsilon row to unresolved unless a real rendering block is identified; keep only the supported delta component.

### Community ordination source mismatches

- `op-2152d9b8fd3f3d20`: `mycorrhizal_association_sceptridium/scripts/run_paper_figures.R:884-897` computes plot padding/subsets/limits from existing PCoA scores, not PCoA itself. Reclassify as VIZ preparation or replace with an exact PCoA block.
- `op-a1bdb3b8e626cdaf`: `temporal_turnover_of_sceptridium/script/01_preprocess_data.R:63-76` renames OTU labels and writes a matrix summary; no community-distance calculation occurs. Replace with an exact distance block or mark unresolved.
- Contract impact: the current PREP/STAT operation claims and locators are unsupported.

### Pre-experimental isotope audit module boundary

- Family/operation: `pre-experimental-isotope-distribution-audit`, `op-8022e4fb79d4f73f`.
- Source: `time_course_isotope_of_sceptridium/scripts/04_pre_experimental_normality_welch_audit.R:107-130` performs time filtering, reshaping, missing-value exclusion, and group-role recoding; only lines 131-142 perform the Shapiro audit.
- Contract impact: the family is correctly separated from the longitudinal model but incorrectly STAT-only.
- Minimum correction: split PREP 107-130 from STAT 131-142 and change scope to PREP/STAT.

### Incomplete ready simulation parameters

- Family/operation: `heteroscedastic-regression-simulation`, `op-85b8295f7848997c`.
- Source: `dispformula_in_isotopic_data/simulate_dispformula.R:41-45,82-94` fixes `mu_auto = 0` and `sigma_myco = 1` and uses them in random generation.
- Contract impact: result-affecting source values are absent from source-confirmed parameters, so `ready/verified` is premature.
- Minimum correction: retain both baseline values, review the ratio-column naming caveat, and remove verified readiness until the corrected specification is independently checked.

### Fungal guild tree grammar overclaim

- Family/operation: `fungal-guild-annotated-phylogeny-visualization`, `op-4a66843b28f690e0`.
- Source: `biogeography_monotropastrum3/scripts/25_plot_ecm_erm_fungal_tree.R:99-146` draws guild-colored tip points, guild-colored aligned labels, and a tree scale; it does not draw node support.
- Contract impact: the support-aware claim is unsupported while implemented layer facts are omitted.
- Minimum correction: remove the support claim/question and retain the actual tip-point, guild-color, aligned-label, and scale grammar.

## Evidence-backed but not fully verified

- The v3 event, Heterosmilax, Japanese Arisaema, amplicon, annotated-tree, local-posterior-tree, and accession-mapping corrections are supported statically; their scientific fitness for new data was not tested.
- Replacement isotope families other than the contradicted epsilon component reflect real grouping, response, engine, or composition differences, but no original output was regenerated.
- Source blocks support most recorded simulation grid settings, but readiness remains unapproved until all result-affecting settings are retained.

## Excluded and unresolved

- Confirmed excluded: five non-analysis adapters remain outside executable families.
- Confirmed unresolved: 28 primary rows supply no package facts.
- Ninety-four review-required families are not semantically proven merely by validator success.
- Blocked statistical design choices remain author inputs.

## Decision

Catalog v3 is rejected as a manifest-authoring input. Reconcile the listed rows into v4, recompute all bindings and counts, and run another fresh-context verification.
