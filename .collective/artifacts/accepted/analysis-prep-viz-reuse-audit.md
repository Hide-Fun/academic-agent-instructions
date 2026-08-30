# PREP, VIZ, and reuse family audit

Operation: `O017`  
Disposition: **reject for direct package generation**

This audit was read-only. It did not execute an analysis, plot, or pipeline.

## Deterministic checks

- Exactly 38 catalog families contain no STAT module.
- Their 158 unique execution paths all exist in the provenance index and on
  disk; no content hash differs.
- Hash agreement proves file identity, not semantic membership. Multiple
  families still cite repository-wide path sets, README text, or line 1 rather
  than the source block that implements the atomic operation.
- The orthology README names three adopted scripts missing from the catalog and
  provenance index:
  `transcriptome/orthology/02_run_orthofinder.sh`,
  `03_summarize_orthogroups.R`, and
  `04_integrate_symbiosis_expression_orthology.R`.
- Family names and merge descriptions contain no Figure, panel, or filename
  extension. `rnaseq-result-workbook-integration` and sheet semantics retain an
  output-format identity that the packaging contract excludes.

## Family dispositions

### Boundary confirmed

- `accession-taxonomy-database-preparation`
- `bioinformatics-pipeline-output-comparison`
- `event-timeline-visualization`
- `fungal-reference-sequence-database-curation`
- `isotope-data-processing`
- `isotope-delta-plot`
- `isotope-epsilon-plot`
- `occurrence-distribution-mapping`
- `occurrence-environment-screening`
- `phylogeny-input-preparation`
- `red-list-taxon-harmonization`
- `scientific-name-phylogeny-rendering`
- `scientific-visual-composition`
- `spatial-sample-map-rendering`
- `sra-cross-study-metadata-integration`

### Contradicted or correction required

Twenty-two rows require a split, merge, rename, scope correction, provenance
correction, or reuse correction. The high-impact corrections are specified
below. `phylogeny-input-curation-extension` remains unresolved: an extension is
permitted only if source evidence shows that it ends at a curated manifest or
sequence handoff and does not duplicate extraction, transformation, or
clustering.

## High-impact corrections

### Amplicon stages

`amplicon-library-index-design` is a false merge:

- `an002/scripts/01_create_index_primer.R:7-104` creates an index and primer
  manifest;
- `an003/scripts/analysis.sh:18-32` demultiplexes reads;
- `merge_siz001_0010/_setup.R:4-7` row-binds sample metadata.

Split these into `amplicon-index-primer-manifest-preparation`,
`amplicon-read-demultiplexing`, and `amplicon-sample-metadata-merge`.

The processing family is also too broad. Static source blocks separately perform
read QC/filtering, denoising, chimera and contaminant removal, sequence
clustering, taxonomy assignment, community-table assembly, and optional trait
annotation. These stages have different handoff contracts and must be separate
families or explicitly source-compatible branches. `amplicon-processing-qc`
must be PREP+VIZ because it aggregates, joins, and completes the retention table
before drawing (`siz008/script/01_check_claident_params.R:94-196`).

### Community visualizations

`community-matrix-visualization` falsely merges stacked composition, heatmaps,
set-intersection/UpSet plots, and host-breadth summaries
(`temporal_turnover_of_sceptridium/script/02_fungal_community.R:95-124,175-228,365-389`;
`vtx_from_amf/scripts/visualize_long_table.py:322-510`).

Split into community composition, community heatmap, community set-overlap, and
host-breadth summary families. Any aggregation is PREP; only rendering belongs in
VIZ.

### Camera observations

The two camera families are a redundant split. Both perform EXIF timestamp
extraction, interval normalization, independent-event derivation, and grouped
summaries
(`suetsugulab_bait2025/0417_balanophora/extract_metadata.r:25-130,184-247`;
`pollination_of_Smilax_nervomarginata/scripts/analysis.R:24-77,250-375,520-551,789-889`).

Merge them as `camera-observation-event-analysis` with named event-summary and
diel/time-series visualization branches.

### Genome and orthology

`comparative-genome-quality-summary` combines candidate-metadata curation, BUSCO
quality summaries, species-tree rendering, and orthogroup embedding
(`omf_genome_analysis/scripts/analysis.R:39-230`). Split candidate metadata,
comparative genome quality, and orthogroup composition/embedding.

`transcriptome-orthogroup-integration` lacks adopted source paths. Static source
supports distinct contracts for OrthoFinder input/run, orthogroup membership
summarization, and expression-to-orthology join/ranking. The confirmed integration
scope is PREP; no VIZ evidence was found. Add the missing three paths and split by
stable input/output contracts.

### Tree grammars and reuse

Standard scientific-name tree rendering should reuse
`create-sciname-phylogeny`. Cophylogeny/network alignment and tree-ordered
matrices are incompatible grammars and must be separate. The current
`genome-tree-rendering` annotation-track claim is unsupported; its source is an
ordinary support/tip tree and normally routes to the existing renderer.

`phylogeny-sequence-selection` does not satisfy whole-family reuse with
`select-phylogeny-sequences`. Its sources instead implement BLAST identity and
coverage filtering or class/length/genus-stratified outgroup sampling
(`seed_baiting_caphylla/scripts/01_phylogeny.R:62-102`;
`amf_reference_phylogeny/scripts/prepare_base_tree_inputs.py:251-350,475-502`).
Withdraw the reuse decision and create source-compatible candidate-filtering and
diversity-stratified sampling families or explicit branches.

`phylogeny-taxonomy-annotation` falsely merges a topology/support-aware taxonomic
placement audit with simple accession-to-display-label mapping. Split the audit;
simple label mapping may be PREP inside the renderer.

### RNA-seq stages

`rnaseq-read-qc-and-quantification` loses most of the adopted pipeline. The source
separately performs raw QC, trimming, rRNA removal, assembly, redundancy
reduction, BUSCO assessment, quantification, and functional annotation
(`coralloid_rhizome_in_opatens/transcriptome/analysis.sh:43-245`).

Split these into stable stage contracts. `rnaseq-result-workbook-integration`
must become a semantic result-table reconciliation family. Topic/orthogroup
annotation reconciliation and claim ranking are PREP; worksheet creation,
styling, and saving are delivery I/O and not a family identity.

### Result-table reconciliation

Keep the keyed audit between rerun and publication tables
(`japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:1154-1236`).
Exclude the sheet-to-CSV copy wrapper. The separate date/taxon normalization and
reshape source block can become a supplementary-table normalization PREP family
if it has an independent handoff contract.

`scientific-visual-composition` is confirmed: layout, tagging, widths, and row
composition transform existing plot objects before the excluded save step.

### Spatial operations

`spatial-survey-data-integration` falsely merges waypoint-to-survey assignment,
line/polygon difference, and waypoint observation-table preparation. Split by
geometry and output meaning. Point waypoint and line-track preparation also need
separate geometry invariants.

`spatial-survey-map-rendering` performs basemap acquisition and grayscale
transformation before rendering. Either declare a supplied basemap and keep the
family VIZ-only, or represent the source workflow as PREP+VIZ with basemap
provenance.

### SRA and taxonomy scope

`sra-submission-metadata-preparation` only selects a worksheet, filters template
rows by sample prefix, and writes a subset. Rename it
`sra-submission-template-row-filtering` unless a true submission-schema
construction and validation source is added.

`taxonomy-backbone-normalization` downloads and subsets a GBIF backbone and keeps
accepted-name links; it does not resolve synonym conflicts. Rename it
`taxonomy-backbone-snapshot-and-subset-preparation`. Parameterize the target
filter and authority snapshot without copying study-specific taxa.

## Reuse decisions

Five whole-family reuse decisions remain supported: four isotope Skills and
scientific-name phylogeny rendering. The phylogeny sequence-selection reuse is
rejected. Ordinary variants from broad tree clusters may add reuse instances,
but cophylogeny, tree-ordered matrices, and special annotation tracks remain
separate or extension-review cases.

The prior decisions not to reuse `unite-taxon-phylogeny` for generic fungal
reference curation and not to reuse `rdna-phylogeny` for generic inference remain
supported.

## Main unresolved author inputs

- Amplicon: barcode/index contract, mismatch policy, QC and truncation rules,
  chimera/contaminant/clustering thresholds, taxonomy authority.
- Camera: timezone, event-independence interval, outlier and night-window rules,
  effort denominator.
- Community VIZ: denominator, matrix grain, ordering, set universe, plot grammar.
- Genome/orthology: inclusion threshold, BUSCO lineage, orthogroup transform,
  gene-identifier mapping.
- Phylogeny: marker boundary, reference/outgroup sampling, taxonomy authority,
  support-label grammar.
- RNA-seq: read layout, rRNA reference, assembler, redundancy/QC criteria,
  quantification unit, annotation database.
- Reconciliation: row identity, join cardinality, source precedence, claim/topic
  rule.
- Spatial: geometry type, CRS, timezone, segmentation, intersection tolerance,
  basemap provenance and layer grammar.
- SRA/taxonomy: template or schema snapshot, target filter, authority snapshot,
  synonym policy.

## Conclusion

Fifteen boundaries are accepted, twenty-two require correction, and one remains
source-review dependent. The immediate blockers are over-integrated amplicon and
RNA-seq stages, tree-grammar and reuse errors, false spatial merges, and missing
orthology provenance. Direct generation from the initial catalog is rejected.
