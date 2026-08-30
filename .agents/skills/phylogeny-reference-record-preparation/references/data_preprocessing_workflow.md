# 対象範囲

Normalize supplied reference headers and metadata into labeled sequence records using one explicit header-format branch. Use before tree-input construction, without retrieval, clustering or inference.

# 入力契約

Supply reference_records and explicitly select one header-format branch. Supply accession_metadata only for accession_header; taxonomy_path does not consume it. Resolve branch-applicable helper and input decisions before execution.

# 番号付きの原子的処理

## PREP-01 Select the reference-format branch

- 入力：reference_records
- 操作：Select the explicitly declared accession-header or taxonomy-path branch; do not run both transformations on the same record.
- 出力：format_branch
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Split accession headers

- 入力：reference_records
- 操作：Split each header on the vertical bar delimiter.
- 出力：header_parts
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Check accession header structure

- 入力：header_parts
- 操作：Raise an error if fewer than two header parts are present.
- 出力：header_structure_check
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Extract the accession

- 入力：header_parts
- 操作：Use the second header part as accession.
- 出力：accession_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Look up accession metadata

- 入力：accession_records; accession_metadata
- 操作：Look up metadata by accession, using an empty metadata record when absent.
- 出力：metadata_linked_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Resolve the current taxon name

- 入力：metadata_linked_records
- 操作：Use a nonempty current_name metadata value or the first header part with underscores replaced by spaces.
- 出力：current_name_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Split current name roles

- 入力：current_name_records
- 操作：Call split_current_name to derive genus and species without expanding its internal rules.
- 出力：current_binomial_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Parse the original binomial

- 入力：metadata_linked_records
- 操作：Call extract_original_binomial on original_name or the empty-string fallback.
- 出力：original_binomial_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Retain only changed original names

- 入力：current_binomial_records; original_binomial_records
- 操作：Set old_name to a nonempty original binomial only if it differs from genus plus space plus species; otherwise set it empty.
- 出力：name_history_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

## PREP-10 Resolve the accession-record marker

- 入力：metadata_linked_records; header_parts
- 操作：Use a nonempty metadata marker, otherwise the third header part when present, otherwise nrDNA.
- 出力：marker_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-10`

## PREP-11 Create accession-record labels

- 入力：name_history_records; accession_records
- 操作：Call make_labels with genus, species, old_name and accession.
- 出力：accession_record_labels
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-11`

## PREP-12 Assemble accession reference records

- 入力：accession_record_labels; marker_records; reference_records
- 操作：Construct labeled records with unchanged sequence/header, accession as original_id, inclusion in the backbone and exclusion as a fragment.
- 出力：prepared_reference_records
- 実行条件：selected_branch is accession_header.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-12`

## PREP-13 Parse taxonomy-path headers

- 入力：reference_records
- 操作：Call parse_taxonomy_path on the supplied header without inventing parser internals.
- 出力：taxonomy_path_records
- 実行条件：selected_branch is taxonomy_path.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-13`

## PREP-14 Extract taxonomy-record identity

- 入力：reference_records
- 操作：Use the header segment before its first semicolon as original_id.
- 出力：taxonomy_record_ids
- 実行条件：selected_branch is taxonomy_path.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-14`

## PREP-15 Normalize missing taxonomic names

- 入力：taxonomy_path_records
- 操作：Replace missing or empty genus by unclassified; replace missing or empty species by sp and also normalize unclassified, uncultured or sp. to sp.
- 出力：normalized_taxonomy_records
- 実行条件：selected_branch is taxonomy_path.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-15`

## PREP-16 Create taxonomy-record labels

- 入力：normalized_taxonomy_records; taxonomy_record_ids
- 操作：Call make_labels with genus, species, an empty old-name argument and the extracted identifier.
- 出力：taxonomy_record_labels
- 実行条件：selected_branch is taxonomy_path.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-16`

## PREP-17 Assemble taxonomy reference records

- 入力：taxonomy_record_labels; reference_records
- 操作：Construct labeled records with unchanged sequence/header and declared marker identity, included in the backbone and excluded as a fragment.
- 出力：prepared_reference_records
- 実行条件：selected_branch is taxonomy_path.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-17`

# 出力契約

Return prepared_reference_records. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Sequence acquisition, marker extraction, clustering, phylogenetic inference and expansion of unprovided parser helpers are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
