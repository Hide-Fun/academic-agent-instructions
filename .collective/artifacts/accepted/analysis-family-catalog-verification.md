# Independent verification of the canonical analysis-family catalog

Operation: `O010`  
Disposition: **reject for automatic Skill generation**

The verifier inspected source entrypoints statically. It did not execute source
analyses, models, plots, or pipelines.

## Deterministic coverage

- Catalog rows: 65.
- Source-unit occurrences: 370; unique: 370; duplicates: 0.
- Catalog execution-path occurrences: 578; unique: 206.
- Accepted in-scope execution paths: 206; catalog set difference in either
  direction: 0.
- The provenance index resolves all 206 execution paths. Its additional 207th
  locator is a configuration file, not an execution path.
- Catalog SHA-256 agrees with the summary:
  `aef85b3b786c7f9902aed785b9a424a0694c7683ef4361238ab745569a11c443`.

These checks confirm set-level coverage only. They do not verify the semantic
relation between an individual source unit and the entrypoints attributed to its
family. The catalog frequently copied every adopted path for a repository onto
each family from that repository. An operation-level source-unit-to-path map is
therefore required before package provenance can be generated safely.

## Contradicted family boundaries

### Community matrix visualization

`community-matrix-visualization` incorrectly merges composition charts,
heatmaps, set-overlap plots, and host-breadth bars. These have incompatible input
roles, output meanings, and plot grammars. Evidence includes
`temporal_turnover_of_sceptridium/script/02_fungal_community.R:96-122`,
`:179-226`, and `:365-419`, plus
`vtx_from_amf/scripts/visualize_long_table.py:470-491`.

Required correction: split at least composition, heatmap, and set-overlap
visualization; reassess host-breadth summaries against network or diversity
families.

### Bipartite network analysis

`ecological-bipartite-network-analysis` merges ordinary bipartite metrics and
rendering with phylogeny-aware analysis that additionally requires two trees and
produces phylogenetic-signal results. Evidence includes
`biogeography_monotropastrum3/scripts/04_cophylo_signal.R:62-143` and
`scripts/11_host_breadth_metrics.R:204-281`.

Required correction: separate ordinary ecological-network analysis from
phylogeny-aware bipartite-network analysis. Do not adopt the unresolved
`cophylogenetic_signals` repository as evidence.

### Generalized response models

`generalized-response-model-analysis` is a repository-level lexical merge, not a
canonical model family. Its source contains Gamma-log duration, Poisson-log
counts, binomial mixed models, Poisson mixed models, and Gamma-log bioassays
(`dasineura_pollination_of_smilax_insularis/scripts/01_pollinator_behavior.R:43-80`,
`scripts/02_breeding_system.R:97-154`, and `scripts/03_bioassay.R:58-62`).

Required correction: move compatible Gamma variants into the Gamma family,
compatible reproductive-binomial variants into a binomial family, and retain a
separate count-response family only where its input and model contract is
source-compatible. Remove the catch-all family.

### Binomial response families

The three proposed binomial families are redundantly split by repository or
study wording. Their shared intent is a numerator/denominator reproductive or
treatment response with explicit fixed, mixed, and optional zero-inflation
sensitivity branches. The Kawashima implementation, for example, uses
`cbind(success, failure) ~ treatment + (1|site) + (1|site_tree)` and a
zero-inflated sensitivity branch
(`kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:145-190`).

Required correction: compare source-level formulas and normally consolidate to
one semantically named binomial reproductive-response family with explicit
branches. Retain a split only when the unit, numerator/denominator, or output
contract is actually incompatible.

### Phylogeny input and tree rendering

`phylogeny-input-curation-extension` duplicates selection already handled by
`phylogeny-sequence-selection` and the post-selection preparation represented by
`phylogeny-input-preparation`. Remove the extension family and route its two
parts accordingly.

`phylogenetic-tree-rendering` was promoted despite an unresolved plot grammar.
It mixes scientific-name trees potentially covered by
`create-sciname-phylogeny` with cophylogeny, ancestral-state, and genome-tree
variants. Split by required inputs and layer grammar, reuse the existing Skill
where its contract matches, and create only the remaining compatible family or
families.

### Community ordination

`community-ordination-and-permutation` contains a simulated teaching workflow
(`suetsugulab_bait2026/0430_nmds/analysis.qmd:2,44-55`) and metabolomic NMDS.
Exclude the synthetic method demonstration and move metabolomic ordination to
the metabolomics family. Ecological NMDS/PCoA/PERMANOVA branches may remain
together when their source contracts agree.

### RNA-seq integration naming

`rnaseq-result-workbook-integration` makes a save format part of the family
identity. The semantic core is keyed result-table integration with provenance;
workbook sheet creation and saving are output adapters. Rename it to
`rnaseq-result-table-integration`.

## Source-confirmed design values that must not remain unknown

- Gamma response: source-confirmed log link and fixed group design
  (`suetsugulab2025/20250908_bioassay/analysis.qmd:124`).
- Longitudinal response: `individual_id` primary unit,
  `sampling_time * treatment + locality + (1|individual_id)`, plot-level random
  intercept as a sensitivity branch, and Tukey treatment-within-time contrasts
  (`time_course_isotope_of_sceptridium/scripts/01_reanalysis.R:533-636`).
- Factorial isotope response: `species * organ/tissue`, optional `data_source`
  random intercept, interaction-versus-combined-label comparison, and Tukey
  pairs (`isotope_of_two_cremastra/stat_interaction_vs_label.qmd:200-235,309-313`).
- Binomial response: observed random structures and zero-inflation sensitivity
  branches must be recorded as source variants rather than erased.
- RNA-seq integration: topic plus orthogroup identity and source-sheet
  provenance are source-confirmed semantic roles; sheet format is not the
  family identity.

Where source variants conflict, keep their observed values as named variants.
Only the applicability rule that cannot be resolved from the source should be
`null` and block execution.

## Reuse and unresolved-source findings

The six whole-family reuse decisions remain supported: four isotope Skills,
`select-phylogeny-sequences`, and `create-sciname-phylogeny`. No seventh complete
family reuse is supported, though compatible variants inside the broad tree
cluster may route to the existing renderer after the cluster is split.

The eight `unresolved_execution_path` repository identifiers do not occur in
catalog source units. `kimotoFattyacid` is represented only by the blocked
`community-ordination-source-adoption` row and must not generate a Skill.

## Confirmed independent intents

`scientific-visual-composition` is more than a save wrapper: it composes existing
plots with explicit layout, alignment, sizing, tags, and shared-legend rules.
`scientific-result-table-reconciliation` is more than export: it full-joins
generated and publication tables by semantic keys and checks count, p-value, and
FDR agreement. Both can remain narrowly described callable intents.

## Conclusion

The catalog passes arithmetic coverage checks but fails semantic-family and
operation-level provenance checks. Automatic Skill generation must remain
stopped until the contradicted merges and splits are reconciled and every
source-unit-to-entrypoint relationship is reconstructed at operation level.
