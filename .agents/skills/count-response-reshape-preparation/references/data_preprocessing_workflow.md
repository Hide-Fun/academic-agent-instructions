# 対象範囲

Promote the first data row to column names, reshape declared count fields and parse integer responses. Use for imported count tables with an embedded header row.

# 入力契約

Supply embedded_header_table using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Promote the embedded header

- 入力：embedded_header_table
- 操作：Use janitor::row_to_names with row number one; retain only explicitly supplied arguments.
- 出力：named_wide_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Reshape count response fields

- 入力：named_wide_counts
- 操作：Pivot the declared count fields into group and count_text.
- 出力：long_count_text
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Parse integer counts

- 入力：long_count_text
- 操作：Apply parse_integer to count_text without adding coercion, clipping or validation absent from the source.
- 出力：integer_count_responses
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Encode the response group

- 入力：integer_count_responses
- 操作：Convert group to a factor without supplying unobserved level defaults.
- 出力：long_count_responses
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Return long_count_responses. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
