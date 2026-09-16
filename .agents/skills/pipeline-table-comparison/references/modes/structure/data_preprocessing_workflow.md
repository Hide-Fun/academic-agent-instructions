# 対象範囲

Compare the structure and values of two supplied pipeline-stage tables with waldo. Use for direct object comparison after stage comparability is established.

# 入力契約

Supply first_record_table, second_record_table using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Compare supplied table objects

- 入力：first_record_table; second_record_table
- 操作：Call waldo::compare with the first and second objects and no additional arguments. This does not implement key matching, reordering or scientific tolerance checks.
- 出力：structural_differences
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

# 出力契約

Return structural_differences. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Key-based reconciliation, automatic tolerance decisions and pipeline execution are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
