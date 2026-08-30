# 対象範囲

Normalize supplied embedding identifiers and left-join metadata. Use after an embedding already exists, without recomputing or drawing it.

# 入力契約

Supply embedding_matrix, metadata using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Expose embedding row identifiers

- 入力：embedding_matrix
- 操作：Call micutilis::matrix_to_tibble with the row-name role record_id.
- 出力：embedding_table
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Remove the terminal identifier suffix

- 入力：embedding_table
- 操作：Derive normalized_id by removing the terminal suffix matched by the declared pattern.
- 出力：suffix_normalized_embedding
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Replace the identifier numeric-suffix separator

- 入力：suffix_normalized_embedding
- 操作：Replace the first occurrence of _1 with .1 in normalized_id.
- 出力：suffix_separator_normalized_embedding
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Uppercase normalized identifiers

- 入力：suffix_separator_normalized_embedding
- 操作：Convert normalized_id to uppercase.
- 出力：case_normalized_embedding
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Join embedding metadata

- 入力：case_normalized_embedding; metadata
- 操作：Left-join metadata; the source infers common columns, so require an explicit join key and relationship before use.
- 出力：annotated_embedding
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

# 出力契約

Return annotated_embedding. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
