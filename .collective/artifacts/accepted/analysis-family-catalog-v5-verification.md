# Catalog v5 independent verification

## CONFIRMED

- Independent validator result:
  `PASS primary=370 synthetic=3 split_components=42 provenance_rows=415 catalog_families=138 provenance_actions={'blocked_unresolved': 45, 'create_new': 365, 'excluded_nonanalysis': 5} catalog_actions={'create_new': 138}`
- Catalog SHA-256: `96f57b9404a9d76170ea11b1bc7b11e0cac57d3093a77f34cc30a693ef0bbbc0`.
- Provenance SHA-256: `ed0d0df9a76488d4ead7c96869564107cfc58153d3fb1f8e06463d0b6e943016`.
- The UMAP, temporal-turnover, metadata/kingdom, camera, EvidentialGene parameter, and excluded-row corrections requested by O034 are present and structurally consistent.
- All five `excluded_nonanalysis` rows have empty parameters and questions, generic classification-only summaries, and no catalog variant.
- No catalog or provenance row has action `reuse_existing`; all 138 catalog rows are `create_new` and have an empty `existing_skill` field.

## CONTRADICTED

### 1. Bioinformatics output comparison still contains overlapping incomplete variants

- `op-0d608d4bd417c9e2`, `compare_claident_results/analysis.R:1-13`, contains package setup and only the start of a read operation; the complete conversion is already represented by `op-2ea800c2af5e831a` at lines 12-22.
- `op-6de1907f0b10714e`, lines 36-49, overlaps the count-total component at lines 36-38 and ends before the second comparison input is complete.
- This violates packaging contract sections 3.1, 3.2, and 15: each adopted variant must be one complete observable operation and duplicate implementations must not be counted separately.
- Minimal correction: retain only complete conversion/comparison/count components, and isolate the two incomplete primary rows as non-factual lineage records unless exact complete operations can be bounded.

### 2. Spatial track preparation retains an unsupported waypoint question

- `op-315dadf584c4d2b9`, `biodiversity-survey-repo-2025hiroshima_/scripts/r/clean_gpx.R:10-23`, selects files by filename regex, reads and transforms track points, drops missing columns, and combines them. It does not implement a waypoint record-date window.
- The row and `spatial-track-preparation` catalog family still ask for `portable waypoint date-window rule`.
- This violates packaging contract sections 3.1, 10.2, and 15 because author input must resolve a parameter that actually belongs to the adopted operation.
- Minimal correction: remove this question from the track family; keep waypoint-window decisions only in the waypoint family that implements them.

### 3. Transcriptome redundancy-reduction locator mixes multiple operations and I/O

- `op-4dde89e7853fddce`, `coralloid_rhizome_in_opatens/transcriptome/analysis.sh:153-173`, includes FASTA concatenation, the EvidentialGene reduction call, directory movement, publication-set conversion, and tx2gene-table generation.
- The summary claims only redundancy reduction.
- This violates packaging contract sections 3.1, 9.1, and 15.
- Minimal correction: narrow the adopted reduction block to the actual command and its explicit invocation settings; split other reusable transformations only when they have complete atomic blocks, and exclude file movement.

### 4. Fungal community composition retains two unsupported or I/O-mixed variants

- `op-0e4ea9c510a9beed`, `calypsoinae_mycorrhiza_association/scripts/02_export_taxonomy_diff.R:32-45`, ends one helper and starts a `git show` reader; it does not perform the claimed taxonomy-difference transformation.
- `op-c1b4aa8584cf2e9e`, `biogeo_monotropoideae/script/preprocess_data.R:309-322`, mixes write calls with a reusable sequence-selection/conversion block at lines 311-315.
- This violates packaging contract sections 3.1, 9.1, and 15.
- Minimal correction: block the unsupported taxonomy-difference row and narrow the sequence-selection conversion to lines 311-315, excluding write operations.

### 5. The zero-reuse claim lacks a complete five-condition comparison record

- `existing-skill-reuse-audit.tsv` covers only a subset of candidate families, while v5 contains 138 create-new families.
- An empty `existing_skill` field proves only the chosen action, not that every existing personal Skill failed all five reuse gates in packaging contract section 4.
- Minimal correction: add a deterministic one-row-per-v5-family audit recording the nearest plausible existing Skill candidates, all five gate outcomes, exact existing-Skill evidence, and the non-reuse conclusion.

## EVIDENCE_BUT_UNVERIFIED

- The v5 validator proves path/hash/bounds, coverage, JSON canonicality, readiness calculation, and blocked/excluded isolation; it does not prove semantic atomicity or scientific fitness.
- The corrected UMAP family is properly blocked because result-affecting embedding choices are not fixed in source.
- Temporal, camera, and new fungal splits are supported statically, but scientific applicability, join cardinality, independent-unit validity, label collision, and removal identity were not executed or tested.
- Readiness counts (`blocked=34`, `review_required=103`, `ready=1`) follow the catalog's mechanical rules but do not establish fitness for a new dataset.

## EXCLUDED

- Five non-analysis rows remain isolated with no workflow facts.
- No original analysis, model, plot, pipeline, download, or network operation was executed.

## UNRESOLVED

- Forty-five primary rows remain `blocked_unresolved` and do not enter catalog variants.
- The four contradiction groups above and the full reuse audit must be reconciled before manifest authoring.

RECONCILE
