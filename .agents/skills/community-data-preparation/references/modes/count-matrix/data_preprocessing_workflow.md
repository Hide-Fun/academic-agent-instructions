# 対象範囲

Pivot long community counts into an ordered sample-by-feature table, split metadata, and remove zero-total features. Use before community analyses requiring synchronized count and metadata rows.

# 入力契約

Supply long_counts using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Pivot features into count columns

- 入力：long_counts
- 操作：Pivot feature_id into columns containing count, using zero for absent combinations; duplicate pivot cells require an input decision because no aggregation function is supplied.
- 出力：wide_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Order sample rows

- 入力：wide_counts
- 操作：Sort rows by group, block and period in that sequence.
- 出力：ordered_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Extract aligned metadata

- 入力：ordered_counts
- 操作：Select sample_id, group, block and period without changing row order.
- 出力：community_metadata
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Extract feature counts

- 入力：ordered_counts
- 操作：Exclude the four metadata columns and represent the remaining feature columns as a data frame.
- 出力：feature_counts_before_pruning
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Remove zero-total features

- 入力：feature_counts_before_pruning
- 操作：Retain columns whose colSums value is greater than zero; no missing-value argument is specified. Preserve a two-dimensional result.
- 出力：pruned_feature_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Assign sample row identifiers

- 入力：pruned_feature_counts; community_metadata
- 操作：Set count row names from the sample_id vector in the unchanged metadata row order.
- 出力：community_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return community_counts, community_metadata. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
