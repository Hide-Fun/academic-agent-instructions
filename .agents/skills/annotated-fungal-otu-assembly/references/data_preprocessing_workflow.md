# 対象範囲

Aggregate feature counts by biological unit and attach sequence, taxonomy, guild and unit metadata. Use when assembling a long annotated community table from supplied count and annotation tables.

# 入力契約

Supply sample_metadata, wide_counts, sequences, identifications, guild_annotations, unit_metadata using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Join counts to sample metadata

- 入力：sample_metadata; wide_counts
- 操作：Left-join the wide count table onto sample metadata. The source infers common-column keys; resolve the intended keys before use.
- 出力：sample_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Aggregate numeric fields by unit

- 入力：sample_counts
- 操作：Group by unit_id and sum every numeric column, including any numeric metadata, exactly as the source numeric-column selection specifies.
- 出力：unit_numeric_totals
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Pivot feature totals to long form

- 入力：unit_numeric_totals
- 操作：Pivot only declared feature columns into feature_id and abundance; retain other columns.
- 出力：unit_feature_totals
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Remove zero-abundance rows

- 入力：unit_feature_totals
- 操作：Retain rows satisfying abundance != 0.
- 出力：nonzero_unit_features
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Attach sequences

- 入力：nonzero_unit_features; sequences
- 操作：Left-join sequences using the supplied shared-field keys.
- 出力：counts_with_sequences
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Attach taxonomic identifications

- 入力：counts_with_sequences; identifications
- 操作：Left-join identifications without silently filling unmatched taxonomy.
- 出力：counts_with_taxonomy
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Attach guild annotations

- 入力：counts_with_taxonomy; guild_annotations
- 操作：Left-join guild records using supplied keys.
- 出力：counts_with_guild
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Attach unit metadata

- 入力：counts_with_guild; unit_metadata
- 操作：Left-join unit metadata by unit_id.
- 出力：complete_annotated_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Normalize unit identifiers

- 入力：complete_annotated_counts
- 操作：Apply the supplied replacement mapping to all matches in unit_id.
- 出力：annotated_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

# 出力契約

Return annotated_counts. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
