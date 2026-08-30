# Canonical analysis family catalog summary

## Coverage

- In-scope source rows: 65
- Source-unit occurrences: 370 (exactly once)
- Unique adopted execution paths: 206 (all covered at least once)
- Canonical families: 65
- Catalog SHA-256: `aef85b3b786c7f9902aed785b9a424a0694c7683ef4361238ab745569a11c443`

## Counts

### Actions

- `create_new`: 57
- `reuse_existing`: 6
- `extension_review`: 1
- `blocked_unresolved_source`: 1

### Module scopes

- `PREP`: 19
- `PREP+STAT`: 3
- `PREP+VIZ`: 8
- `PREP+VIZ+STAT`: 20
- `STAT`: 2
- `VIZ`: 11
- `VIZ+STAT`: 2

## High-risk boundaries kept separate

- Amplicon library/index design, read denoising and clustering, taxonomy/community-table assembly, processing QC, and downstream fungal-community composition remain separate callable intents.
- Fungal reference-database curation and validation remain separate from sequence selection, generic alignment/tree inference, taxonomy annotation, and tree rendering.
- Spatial track preparation, spatial joins/overlays, survey-map rendering, occurrence retrieval/mapping, and environmental analogue screening are not collapsed into one map family.
- Gaussian, binomial fixed, binomial mixed, gamma, longitudinal mixed, factorial interaction, and heteroscedastic simulation designs remain distinct.
- Compositional CLR/Aitchison-style analysis remains separate from generic community ordination and permutation analysis.
- RNA-seq read QC/quantification, differential expression/enrichment, result-workbook integration, orthogroup integration, and cross-omics integration remain separate.
- Red-list harmonization, taxonomy-backbone normalization, and accession-taxonomy database preparation retain different output meanings.

## Action lists

### create_new

- `accession-taxonomy-database-preparation`
- `amplicon-library-index-design`
- `amplicon-processing-qc`
- `amplicon-read-denoising-and-clustering`
- `amplicon-taxonomy-community-table`
- `binomial-mixed-treatment-analysis`
- `binomial-reproductive-success-analysis`
- `binomial-response-model-analysis`
- `bioinformatics-pipeline-output-comparison`
- `camera-observation-time-series-analysis`
- `camera-trap-event-summarization`
- `community-distance-environment-association`
- `community-diversity-analysis`
- `community-matrix-visualization`
- `community-ordination-and-permutation`
- `comparative-genome-quality-summary`
- `compositional-multivariate-analysis`
- `ecological-bipartite-network-analysis`
- `event-timeline-visualization`
- `fungal-community-composition`
- `fungal-community-reference-sensitivity-analysis`
- `fungal-reference-database-validation`
- `fungal-reference-sequence-database-curation`
- `gamma-response-model-analysis`
- `gaussian-physiological-response-analysis`
- `generalized-mixed-response-model-analysis`
- `generalized-response-model-analysis`
- `genome-ortholog-phylogeny`
- `genome-tree-rendering`
- `heteroscedastic-regression-simulation`
- `isotope-enrichment-and-response-analysis`
- `isotope-factorial-interaction-analysis`
- `longitudinal-mixed-response-analysis`
- `metabolome-transcriptome-integration`
- `metabolomics-multivariate-analysis`
- `molecular-sequence-phylogeny-inference`
- `occurrence-distribution-mapping`
- `occurrence-environment-screening`
- `phylogenetic-trait-transition-analysis`
- `phylogenetic-tree-rendering`
- `phylogeny-input-preparation`
- `phylogeny-taxonomy-annotation`
- `pollinator-visitation-network-analysis`
- `red-list-taxon-harmonization`
- `rnaseq-differential-expression-and-enrichment`
- `rnaseq-read-qc-and-quantification`
- `rnaseq-result-workbook-integration`
- `scientific-result-table-reconciliation`
- `scientific-visual-composition`
- `spatial-sample-map-rendering`
- `spatial-survey-data-integration`
- `spatial-survey-map-rendering`
- `spatial-survey-track-preparation`
- `sra-cross-study-metadata-integration`
- `sra-submission-metadata-preparation`
- `taxonomy-backbone-normalization`
- `transcriptome-orthogroup-integration`

### reuse_existing

- `isotope-data-processing`
- `isotope-delta-plot`
- `isotope-epsilon-plot`
- `isotope-statistical-processing`
- `phylogeny-sequence-selection`
- `scientific-name-phylogeny-rendering`

### extension_review

- `phylogeny-input-curation-extension`

### blocked_unresolved_source

- `community-ordination-source-adoption`

## Semantic contracts

- `accession-taxonomy-database-preparation` (PREP, create_new): Canonical signature: Build a validated accession-to-taxonomy lookup from source records and taxonomic identifiers.
- `amplicon-library-index-design` (PREP, create_new): Shared canonical signature: Design or merge library/index metadata and produce a demultiplexing-ready sample contract.
- `amplicon-processing-qc` (VIZ, create_new): Shared canonical signature: Render stagewise amplicon retention and pipeline-comparison diagnostics from processing summaries.
- `amplicon-read-denoising-and-clustering` (PREP, create_new): Shared canonical signature: Transform raw amplicon reads through quality control, denoising, chimera/contaminant removal, and sequence clustering.
- `amplicon-taxonomy-community-table` (PREP, create_new): Shared canonical signature: Assign taxonomy and assemble validated sample-by-feature abundance and annotation tables.
- `binomial-mixed-treatment-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Fit a treatment-focused binomial mixed model and render observation-level and group summaries.
- `binomial-reproductive-success-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Clean pollination or reproductive count data, fit a binomial success model, and render group-level response summaries.
- `binomial-response-model-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Calculate proportions and compare groups with declared binomial fixed or mixed models and diagnostics.
- `bioinformatics-pipeline-output-comparison` (PREP+VIZ, create_new): Shared canonical signature: Compare read, chimera, and assignment outputs from alternative bioinformatics pipelines on matched units.
- `camera-observation-time-series-analysis` (PREP+VIZ, create_new): Shared canonical signature: Extract observation timestamps, normalize intervals, filter outliers, and render annotated diel or longitudinal series.
- `camera-trap-event-summarization` (PREP+VIZ, create_new): Canonical signature: Convert timestamped camera observations into independent event summaries and sampling-effort-aware visual outputs.
- `community-distance-environment-association` (PREP+VIZ+STAT, create_new): Shared canonical signature: Relate community distances to environmental, spatial, or host-distance matrices using Mantel and constrained ordination.
- `community-diversity-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Estimate rarefaction-aware alpha, Hill, or phylogenetic diversity and compare semantic groups.
- `community-matrix-visualization` (VIZ, create_new): Shared canonical signature: Render validated community matrices as heatmaps, stacked compositions, grouped bars, or set-overlap summaries using declared grammars.
- `community-ordination-and-permutation` (PREP+VIZ+STAT, create_new): Shared canonical signature: Prepare community matrices and evaluate group structure using ordination, PERMANOVA, dispersion, and optional environmental fitting.
- `community-ordination-source-adoption` (PREP+VIZ+STAT, blocked_unresolved_source): Shared canonical signature: Represent an unresolved ordination, envfit, PERMANOVA, dispersion, and plotting workflow without selecting an unverified source path.
- `comparative-genome-quality-summary` (PREP+VIZ, create_new): Shared canonical signature: Curate genome metadata and summarize quality, features, and orthogroup completeness across comparison groups.
- `compositional-multivariate-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Transform sparse compositional features and compare groups with ordination, permutation, dispersion, and contribution analyses.
- `ecological-bipartite-network-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Construct bipartite ecological networks and summarize host breadth, specialization, and turnover-aware structure.
- `event-timeline-visualization` (VIZ, create_new): Canonical signature: Render ordered event intervals and group annotations on a semantic timeline from validated event records.
- `fungal-community-composition` (PREP+VIZ, create_new): Shared canonical signature: Normalize fungal community annotations and render grouped taxonomic or guild composition summaries.
- `fungal-community-reference-sensitivity-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Summarize fungal communities and test whether model conclusions change across reference-definition branches.
- `fungal-reference-database-validation` (PREP+STAT, create_new): Shared canonical signature: Calibrate sequence search and test curated fungal reference sets against explicit phylogenetic and QC criteria.
- `fungal-reference-sequence-database-curation` (PREP, create_new): Shared canonical signature: Curate accession, taxonomy, marker-region, and sequence-QC evidence into a reusable fungal reference database.
- `gamma-response-model-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Fit a gamma response model for positive continuous outcomes and report multiplicity-aware contrasts and distributions.
- `gaussian-physiological-response-analysis` (PREP+VIZ+STAT, create_new): Canonical signature: Compare physiological responses with a declared Gaussian model and estimated marginal means.
- `generalized-mixed-response-model-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Clean repeated or grouped responses, fit generalized fixed and mixed models, and report diagnostics and comparisons.
- `generalized-response-model-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Reshape grouped responses, fit a declared generalized model, and report diagnostics, marginal means, and effects.
- `genome-ortholog-phylogeny` (PREP+STAT, create_new): Shared canonical signature: Filter ortholog gene trees and infer a species tree with explicit locus and support criteria.
- `genome-tree-rendering` (VIZ, create_new): Canonical signature: Render genome-scale species trees with genome-quality and orthogroup annotation tracks.
- `heteroscedastic-regression-simulation` (VIZ+STAT, create_new): Shared canonical signature: Simulate heteroscedastic regression designs and estimate error, power, and interval-coverage operating characteristics.
- `isotope-data-processing` (PREP, reuse_existing): Shared canonical signature: Reuse the established single-project isotope normalization, reference selection, epsilon calculation, and summary contract.
- `isotope-delta-plot` (VIZ, reuse_existing): Shared canonical signature: Reuse the established single-project delta plotting contract with fixed semantic axes and layers.
- `isotope-enrichment-and-response-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Calculate isotope enrichment or ratios and fit source-specific Gaussian or mixed response models with diagnostics and contrasts.
- `isotope-epsilon-plot` (VIZ, reuse_existing): Shared canonical signature: Reuse the established single-project epsilon plotting contract with reference boxes and zero lines.
- `isotope-factorial-interaction-analysis` (STAT, create_new): Shared canonical signature: Fit a factorial isotope interaction model and compute conditional estimated-marginal-mean comparisons.
- `isotope-statistical-processing` (STAT, reuse_existing): Shared canonical signature: Reuse the established design-first isotope model, diagnostic, EMM, comparison, and keyed-output contract.
- `longitudinal-mixed-response-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Normalize repeated measurements, fit a longitudinal mixed model, and report diagnostics, marginal means, and time contrasts.
- `metabolome-transcriptome-integration` (PREP+VIZ+STAT, create_new): Canonical signature: Integrate metabolite and expression features under matched samples and explicit cross-omics association criteria.
- `metabolomics-multivariate-analysis` (PREP+VIZ+STAT, create_new): Shared canonical signature: Filter and normalize metabolomic peaks, fit PCA or supervised discrimination, and test differential abundance.
- `molecular-sequence-phylogeny-inference` (PREP+STAT, create_new): Shared canonical signature: Align marker sequences, apply justified trimming, and infer a molecular phylogeny with explicit branch support.
- `occurrence-distribution-mapping` (PREP+VIZ, create_new): Shared canonical signature: Retrieve and normalize taxon occurrences, aggregate them by semantic groups, and render distribution maps.
- `occurrence-environment-screening` (PREP+VIZ, create_new): Shared canonical signature: Filter occurrence records against spatial and environmental analogue criteria and map accepted candidates.
- `phylogenetic-trait-transition-analysis` (VIZ+STAT, create_new): Shared canonical signature: Reconstruct ancestral states and compare transition models with sensitivity-aware phylogenetic visualization.
- `phylogenetic-tree-rendering` (VIZ, create_new): Shared canonical signature: Render an already inferred tree under an explicit non-cophylogeny plot grammar and annotation contract.
- `phylogeny-input-curation-extension` (PREP, extension_review): Shared canonical signature: Extend evidence-tiered sequence selection only if it can emit a normalized inference-ready handoff without changing selection invariants.
- `phylogeny-input-preparation` (PREP, create_new): Shared canonical signature: Ingest, filter, cluster, annotate, and export sequence records as an inference-ready alignment manifest.
- `phylogeny-sequence-selection` (PREP, reuse_existing): Shared canonical signature: Select auditable ingroup, outgroup, and reference records using the existing evidence-tiered contract.
- `phylogeny-taxonomy-annotation` (PREP, create_new): Shared canonical signature: Resolve and normalize taxonomic labels and metadata for an inferred phylogenetic tree.
- `pollinator-visitation-network-analysis` (PREP+VIZ+STAT, create_new): Canonical signature: Construct and summarize pollinator visitation networks from effort-aware observation records.
- `red-list-taxon-harmonization` (PREP, create_new): Shared canonical signature: Extract conservation-status sources, normalize taxon names, and reconcile statuses across authorities.
- `rnaseq-differential-expression-and-enrichment` (PREP+VIZ+STAT, create_new): Shared canonical signature: Fit differential-expression contrasts and produce PCA, heatmap, and gene-set enrichment outputs from count-level inputs.
- `rnaseq-read-qc-and-quantification` (PREP, create_new): Canonical signature: Validate RNA-seq reads and produce sample-level transcript or gene quantification with QC summaries.
- `rnaseq-result-workbook-integration` (PREP, create_new): Shared canonical signature: Reconcile RNA-seq result tables and export a validated multi-sheet analysis workbook.
- `scientific-name-phylogeny-rendering` (VIZ, reuse_existing): Canonical signature: Render an inferred scientific-name tree with the existing clipping, support-label, and scale-bar checks.
- `scientific-result-table-reconciliation` (PREP, create_new): Shared canonical signature: Reconcile rerun outputs with manuscript or supplementary tables using explicit row identity and correction provenance.
- `scientific-visual-composition` (VIZ, create_new): Shared canonical signature: Compose already generated scientific visual outputs under explicit alignment, sizing, and shared-legend rules.
- `spatial-sample-map-rendering` (VIZ, create_new): Canonical signature: Render sampling locations and grouping annotations from a validated coordinate table.
- `spatial-survey-data-integration` (PREP, create_new): Shared canonical signature: Overlay cleaned tracks and waypoints, calculate spatial differences, and join observations to survey units.
- `spatial-survey-map-rendering` (VIZ, create_new): Shared canonical signature: Render tracks, waypoints, and raster or basemap context from validated survey spatial objects.
- `spatial-survey-track-preparation` (PREP, create_new): Shared canonical signature: Clean survey coordinates and tracks, assign track identities, and convert them to a validated spatial representation.
- `sra-cross-study-metadata-integration` (PREP, create_new): Shared canonical signature: Normalize run metadata, filter eligible accessions, and integrate comparable samples across studies.
- `sra-submission-metadata-preparation` (PREP, create_new): Canonical signature: Prepare and validate sequence-read archive submission metadata from sample and library records.
- `taxonomy-backbone-normalization` (PREP, create_new): Shared canonical signature: Resolve synonyms and prepare a normalized taxonomic backbone with auditable accepted-name links.
- `transcriptome-orthogroup-integration` (PREP+VIZ, create_new): Canonical signature: Join expression summaries to orthogroup membership and compare homologous expression profiles.

## Source review and author decisions

- `accession-taxonomy-database-preparation` — status `source_review_required`; author input: identifier source; version or snapshot; duplicate accession policy
- `amplicon-library-index-design` — status `verified_family`; author input: index and primer layout; sample-sheet key policy
- `amplicon-processing-qc` — status `source_review_required`; author input: comparison denominator; retained-read metric
- `amplicon-read-denoising-and-clustering` — status `source_review_required`; author input: quality thresholds; truncation policy; clustering identity; contaminant reference
- `amplicon-taxonomy-community-table` — status `source_review_required`; author input: taxonomy reference; assignment confidence; sample metadata keys
- `binomial-mixed-treatment-analysis` — status `source_review_required`; author input: experimental unit; numerator and denominator; random-effects structure; treatment contrast family
- `binomial-reproductive-success-analysis` — status `source_review_required`; author input: experimental unit; numerator and denominator; overdispersion policy; repeated or blocked structure; comparison family
- `binomial-response-model-analysis` — status `source_review_required`; author input: experimental unit; numerator and denominator; random-effects structure; overdispersion policy; comparison family
- `bioinformatics-pipeline-output-comparison` — status `source_review_required`; author input: matching key; denominator; comparable pipeline stages; discordance tolerance
- `camera-observation-time-series-analysis` — status `source_review_required`; author input: timezone; interval definition; outlier rule; night-window definition; grouping roles
- `camera-trap-event-summarization` — status `source_review_required`; author input: event independence interval; timezone; effort denominator; grouping roles
- `community-distance-environment-association` — status `source_review_required`; author input: experimental unit; distance metrics; permutation strata; conditioning variables
- `community-diversity-analysis` — status `source_review_required`; author input: experimental unit; sampling depth; diversity order; phylogeny handling; comparison family
- `community-matrix-visualization` — status `source_review_required`; author input: matrix grain; ordering rule; plot grammar; denominator
- `community-ordination-and-permutation` — status `source_review_required`; author input: experimental unit; transformation; distance metric; permutation strata; comparison family; environmental vectors
- `community-ordination-source-adoption` — status `blocked`; author input: adopted execution path; experimental unit; permutation strata; comparison family
- `comparative-genome-quality-summary` — status `source_review_required`; author input: genome inclusion; quality thresholds; comparison grouping
- `compositional-multivariate-analysis` — status `source_review_required`; author input: experimental unit; zero replacement; distance geometry; permutation strata; comparison family
- `ecological-bipartite-network-analysis` — status `source_review_required`; author input: interaction unit; edge-weight definition; null model; comparison family
- `event-timeline-visualization` — status `source_review_required`; author input: time origin; interval semantics; grouping roles; annotation grammar
- `fungal-community-composition` — status `source_review_required`; author input: taxonomic rank; denominator; grouping roles; unassigned-category policy
- `fungal-community-reference-sensitivity-analysis` — status `source_review_required`; author input: experimental unit; reference definitions; response model; comparison family
- `fungal-reference-database-validation` — status `source_review_required`; author input: validation reference set; search calibration rule; acceptance thresholds
- `fungal-reference-sequence-database-curation` — status `source_review_required`; author input: target marker; accession inclusion rules; duplicate policy; taxonomy authority
- `gamma-response-model-analysis` — status `source_review_required`; author input: experimental unit; link; zero handling; repeated or blocked structure; comparison family
- `gaussian-physiological-response-analysis` — status `source_review_required`; author input: experimental unit; repeated or blocked structure; variance model; comparison family
- `generalized-mixed-response-model-analysis` — status `source_review_required`; author input: experimental unit; response distribution; link; random-effects structure; comparison family
- `generalized-response-model-analysis` — status `source_review_required`; author input: experimental unit; response distribution; link; repeated or blocked structure; comparison family
- `genome-ortholog-phylogeny` — status `source_review_required`; author input: ortholog eligibility; gene-tree filtering; species-tree method; support criterion
- `genome-tree-rendering` — status `source_review_required`; author input: annotation tracks; support-label rule; tree layout
- `heteroscedastic-regression-simulation` — status `source_review_required`; author input: simulation design; variance function; replication grid; decision threshold
- `isotope-enrichment-and-response-analysis` — status `source_review_required`; author input: experimental unit; reference group; repeated or blocked structure; response scale; comparison family
- `isotope-factorial-interaction-analysis` — status `source_review_required`; author input: experimental unit; repeated or blocked structure; factor coding; conditional comparison family
- `longitudinal-mixed-response-analysis` — status `source_review_required`; author input: experimental unit; repeated-measure covariance; time coding; random effects; comparison family
- `metabolome-transcriptome-integration` — status `source_review_required`; author input: sample matching key; feature scaling; association family; multiplicity control
- `metabolomics-multivariate-analysis` — status `source_review_required`; author input: experimental unit; normalization; scaling; supervised validation; comparison family; multiplicity control
- `molecular-sequence-phylogeny-inference` — status `source_review_required`; author input: marker type; partition scheme; trimming rule; substitution model search; support criterion
- `occurrence-distribution-mapping` — status `source_review_required`; author input: taxon authority; duplicate policy; coordinate reference system; grouping roles
- `occurrence-environment-screening` — status `source_review_required`; author input: occurrence deduplication; spatial resolution; environmental thresholds; sensitivity grid
- `phylogenetic-trait-transition-analysis` — status `source_review_required`; author input: trait coding; tree uncertainty; transition model set; root treatment
- `phylogenetic-tree-rendering` — status `source_review_required`; author input: tree plot grammar; support-label rule; annotation tracks
- `phylogeny-input-curation-extension` — status `source_review_required`; author input: whether ingestion or sequence transformation exceeds selection; curated FASTA handoff contract
- `phylogeny-input-preparation` — status `source_review_required`; author input: marker boundaries; record inclusion; clustering policy; metadata authority
- `phylogeny-taxonomy-annotation` — status `source_review_required`; author input: taxonomy authority; unresolved-name policy; label disambiguation
- `pollinator-visitation-network-analysis` — status `source_review_required`; author input: interaction unit; effort normalization; edge weight; null or comparison family
- `red-list-taxon-harmonization` — status `source_review_required`; author input: source authority precedence; synonym policy; conflict resolution
- `rnaseq-differential-expression-and-enrichment` — status `source_review_required`; author input: experimental unit; design formula; repeated or blocked structure; contrast family; gene-set universe
- `rnaseq-read-qc-and-quantification` — status `source_review_required`; author input: reference transcriptome; sample manifest; read-QC thresholds; quantification unit
- `rnaseq-result-workbook-integration` — status `source_review_required`; author input: row identity; join cardinality; sheet semantics; duplicate-gene policy
- `scientific-result-table-reconciliation` — status `source_review_required`; author input: row identity; source-of-truth precedence; correction acceptance rule
- `scientific-visual-composition` — status `source_review_required`; author input: visual semantics; layout; shared scales and legends
- `spatial-sample-map-rendering` — status `source_review_required`; author input: coordinate reference system; grouping roles; map extent
- `spatial-survey-data-integration` — status `source_review_required`; author input: coordinate reference system; spatial matching tolerance; join cardinality
- `spatial-survey-map-rendering` — status `source_review_required`; author input: map extent; coordinate reference system; basemap provenance; layer grammar
- `spatial-survey-track-preparation` — status `source_review_required`; author input: coordinate reference system; timestamp timezone; track segmentation; invalid-fix policy
- `sra-cross-study-metadata-integration` — status `source_review_required`; author input: sample identity; eligibility criteria; study harmonization; duplicate-run policy
- `sra-submission-metadata-preparation` — status `source_review_required`; author input: submission schema; sample-library keys; controlled vocabularies
- `taxonomy-backbone-normalization` — status `source_review_required`; author input: taxonomy authority; synonym precedence; unresolved-name policy
- `transcriptome-orthogroup-integration` — status `source_review_required`; author input: orthogroup authority; gene identifier mapping; aggregation rule

## Unresolved adoption rows excluded from automatic Skill generation

- `(non-git)` — Synthetic bucket combines unrelated non-git paths, so no single adopted execution path can be verified
- `biodiversity-survey-repo-2025hiroshima` — All candidate scripts are untracked and duplicate a second similarly named repository; no adopted path is identified.
- `cophylogenetic_signals` — Multiple plausible paths without adoption evidence
- `mikawaDSM` — Multiple unrelated executable sections and duplicated example code exist without a driver or provenance selecting the adopted analysis
- `modelingskills` — Both candidates are untracked and no README or output identifies the adopted path.
- `rhizoctonia_backbone_phylogeney_mini` — The sole analysis script is untracked and the adopted output path is not documented.
- `sasaki_glmm_20251119` — Three untracked alternatives exist with no README or adopted-output evidence.
- `tmp_creato` — Single untracked script with no README or output contract.

The 8 O006 unresolved rows above are excluded. `kimotoFattyacid` is the ninth unresolved-adoption case: it is retained in the exact source-unit and execution-path coverage as `community-ordination-source-adoption`, but its action is blocked until the adopted source is confirmed.

## Verification boundary

This catalog was produced by static source inspection. Original analyses, models, permutations, simulations, and figures were not rerun. `source_review_required` therefore means that the workflow family boundary is supported by source structure but scientific design parameters still require confirmation before execution.
