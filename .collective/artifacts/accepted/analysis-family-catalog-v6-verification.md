# Catalog v6 independent verification

## CONFIRMED

- Independent validator result:
  `PASS primary=370 synthetic=3 split_components=42 provenance_rows=415 catalog_families=138 audit_families=138 provenance_actions={'blocked_unresolved': 49, 'create_new': 361, 'excluded_nonanalysis': 5} catalog_readiness={'blocked': 34, 'ready': 1, 'review_required': 103}`.
- Catalog, provenance, and reuse-audit hashes match the v6 summary.
- The comparison family retains only complete blocks at lines 12-22, 24, 26-34, and 36-38; both incomplete primaries are blocked.
- The track family no longer contains the unsupported waypoint-window question.
- The EvidentialGene row is exactly line 163 with `NCPU`, `MAXMEM`, `logfile`, and `debug`, without surrounding I/O or `idprefix`.
- Both unsupported fungal rows are blocked, including the sequence conversion whose complete expression cannot be separated from writing.
- The reuse audit has 138 unique rows equal to the catalog family set; five gate fields and evidence are nonempty, and no row claims all five gates passed.

## CONTRADICTED

### 1. One reuse-audit row cites the wrong family semantics

- The row for `accession-scientific-name-label-preparation` cites ancestral-state, clade, guild, and other rendering grammars, not accession-to-scientific-name label preparation.
- Source `terebrantia_tree/analysis.R:63-79` constructs labels from taxonomy metadata and accessions. The nearest `create-sciname-phylogeny` contract styles existing tree labels and removes suffixes but does not perform this metadata mapping.
- Packaging contract section 4 requires a concrete five-gate comparison for the actual candidate family.
- Minimal correction: keep or revise the action only after recording the correct input/output, operation, scope, and branch comparison against `create-sciname-phylogeny`.

### 2. A claimed matrix-construction locator only declares constants

- `op-bafcbf1699ae4763`, `vtx_from_amf/scripts/validate_dataset.py:15-28`, defines allowed values, a regular expression, and required-column constants; it constructs no matrix and produces no observable transformation.
- This violates packaging contract section 3.1.
- Minimal correction: isolate the row as `blocked_unresolved`; do not retain the `evidence-record-matrix-preparation` family unless another exact implementation block supports it.

### 3. Three VTX operations inherit unrelated ordination author questions

- `op-4945ee91687f81e8` is a fixed categorical-priority aggregation at `visualize_long_table.py:167-176`.
- `op-bafcbf1699ae4763` is the unsupported constant declaration above.
- `op-f116d79ad50f969d` validates a dataset schema and values.
- Their questions about distance metric, permutation strata, comparison family, and environmental vectors do not belong to these adopted operations.
- This violates packaging contract sections 10.2 and 11.
- Minimal correction: remove inherited ordination questions; retain only exact operation-specific applicability or role decisions, if statically justified.

### 4. Dataset validation locator mixes fixed-path I/O and reporting

- `op-f116d79ad50f969d`, `vtx_from_amf/scripts/validate_dataset.py:42-102`, includes a fixed-path read at lines 46-48 and report printing at lines 94-102.
- The actual row/schema/value validation core is lines 50-93.
- This violates PREP boundary section 9.1 and atomicity section 3.1.
- Minimal correction: narrow the locator and summary to the validation core, exclude I/O/reporting, preserve only source-supported validation rules, and replace inherited questions with exact role/applicability decisions.

## EVIDENCE_BUT_UNVERIFIED

- Validator checks prove structural parity and isolation, not the natural-language correctness of all 138 reuse decisions.
- Risk samples for isotope, phylogeny, map/spatial, table, and no-candidate groups generally support the non-reuse direction.
- Readiness remains a static specification property, not proof of fitness for a new dataset.

## EXCLUDED

- Five `excluded_nonanalysis` rows remain isolated.
- No original analysis, model, plot, pipeline, download, or network operation was executed.

## UNRESOLVED

- Forty-nine rows remain `blocked_unresolved`.
- The VTX operation boundaries/questions and one reuse row must be reconciled before manifest authoring.

RECONCILE
