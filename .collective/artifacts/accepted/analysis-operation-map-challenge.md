# Independent challenge of operation-source maps

Operation: `O023`  
Disposition: **reject direct catalog synthesis until corrected**

The three maps cover the expected source-unit keys, but several source blocks,
cross-partition family assignments, and one-to-many operations still require
correction. This review was static and read-only.

## Mandatory structural corrections

The two semicolon-valued pseudo-families are invalid. Expand the broad RNA-seq
source unit into separate split components for raw QC (`analysis.sh:43-49`), read
filtering (`:72-96`), rRNA filtering (`:98-127`), assembly (`:129-150`),
redundancy reduction (`:153-173`), quality assessment (`:175-198`),
quantification (`:200-224`), and annotation (`:226-245`). Split the broad spatial
GPX unit into line/polygon track and point-waypoint components.

## Distribution-specific response families

The generalized-response map retained only some source blocks. Add separate
components for Dasineura Gamma (`01_pollinator_behavior.R:43-58`), Poisson fixed
(`:61-80`), binomial mixed (`02_breeding_system.R:97-118`), and Poisson mixed
(`:149-163`). Add the beta-binomial mixed branch in
`0224_habenaria/analysis.qmd:270-324`. Split source contrasts into binomial,
Gamma, and beta-binomial blocks.

Merge source-compatible fixed and mixed Gamma-log variants under one Gamma
family with an explicit design branch. Merge all source-compatible binomial
count variants under one binomial family. Keep beta-binomial and Poisson or
negative-binomial count families separate. Shared cleaning and summaries are
family PREP components, not ambiguous “distribution-specific” callable
families. Random structure, zero handling, offsets, and comparison families
remain source variants or blocking author decisions.

## Locator corrections

- `merge_siz001_0010`: quality filtering is `analysis.sh:45-57`, denoising
  `:59-67`, chimera removal `:69-79`, and contaminant filtering `:81-90`.
- `siz008`: denoising is `analysis_008.sh:99-104`, chimera removal `:106-113`;
  contaminant branches at `:127-158` conflict with downstream naming and remain
  blocked until adoption is resolved.
- `ampliconseq_temprate`: quality/truncation is `temprate.qmd:76-85`, denoising
  `:89-93`, chimera `:97-104`, contamination `:108-112`, and clustering
  `:116-120`.
- A fruit/seed-set family locator pointing only to the first 40 lines of its QMD
  does not support model fitting or contrasts and must be replaced by the actual
  model block.
- An ordination family locator that points to community-input preparation does
  not support PERMANOVA and must be replaced by the permutation-model block.

## Remaining visualization and network splits

VTX evidence-record bars and host-breadth matrices are not ordinary community
composition or abundance heatmaps. Separate evidence-record categorical
summaries, host-breadth matrix heatmaps, and host-breadth summaries. Keep the
multi-grammar paper renderer blocked.

Move VTX schema, categorical aggregation, and matrix construction out of the
ordination family because those blocks do not perform ordination. Correct NMDS
fits to STAT and ordination plots to VIZ.

Tree reuse must be decided per variant. Base scientific-name trees with the
existing tip, support, and scale contract may reuse
`create-sciname-phylogeny`. Fungal-group tip annotations, cophylogeny layouts,
network-linked trees, ancestral-state overlays, and tree-ordered matrices do
not share that whole-family contract.

Visitor-event summaries are not network analyses. Keep the unresolved
visitation row out of the ecological bipartite family; consider it only as an
event-summary variant if its timestamp and effort contract matches. Descriptive
host-breadth summaries derived from a confirmed edge list may remain an ordinary
network PREP/VIZ branch.

## Isotope corrections

Do not keep all enrichment visualizations in one family. Separate at least
category distributions, amino-acid signal scatter, delta/epsilon scatter,
uncertainty summaries, and regression visualization. A source block that merely
embeds precomputed plots is a report adapter and is excluded.

Only standard reference-profile and epsilon preparation that satisfies the
existing single-project contract may reuse `isotope-data-processing`. Amino-acid
joins, ratio calculations, and nonstandard responses require their own
source-compatible family. Reuse of `isotope-statistical-processing` remains
execution-blocked until label levels, experimental unit, technical-replicate
policy, plot role, singleton policy, and branch are declared.

The factorial isotope source performs all-cell Tukey pairs, not the claimed
conditional simple effects. Conditional EMM and CLD remain blocked until the
direction and multiplicity family are declared. Pre-experimental normality and
Welch audits should not be presented as steps of the main longitudinal mixed
model. The longitudinal design remains blocked on plot-level treatment
assignment and main clustering.

## RNA-seq and orthology

All eight RNA-seq stages remain review-required until their read layout,
reference, assembly grouping, redundancy policy, quality lineage, quantification
unit, and annotation authority are declared. The source-fixed differential
expression formula is retained, but repeated-tissue subject blocking is
unresolved, so DE and downstream ranked enrichment are blocked.

Orthogroup inference, support summarization, and expression-to-orthology ranking
have separate source-backed PREP contracts and should not be collapsed.

## Safe aggregation candidates

After the corrections above, static evidence supports accession-taxonomy lookup,
bioinformatics output comparison, camera event analysis, event timelines,
fungal reference curation, compositional multivariate analysis, community
diversity, cleaned ecological ordination, Gamma response branches, binomial
count branches, metabolomics multivariate analysis, result-table
reconciliations, scientific visual composition, and the three separate orthology
families. Red-list, occurrence, and confirmed spatial/map families also retain
independent contracts.

## Unresolved sources retained

Keep the five `kimotoFattyacid` units, unresolved Mantel source block, unresolved
alignment and tree-inference rows, multi-grammar renderer, visitor-event network
adoption, missing Dasineura effect/EMM implementations, and conflicting `siz008`
contaminant branch explicitly blocked. Do not use them to populate a generated
workflow.

## Conclusion

Coverage alone is insufficient. Catalog synthesis is acceptable only after
component expansion, distribution-specific redistribution, locator correction,
per-variant reuse review, visualization grammar splits, and explicit STAT
blocked states are reflected in the reconciled artifacts.
