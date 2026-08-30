# 対象範囲

Sum abundance within record-type and feature combinations, then exclude a declared record type. Use when preparing type-stratified amplicon abundance summaries.

# 入力契約

Supply abundance_records using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Sum abundance by type and feature

- 入力：abundance_records
- 操作：Sum abundance within each record_type and feature_id combination. No missing-value argument is explicitly supplied to sum.
- 出力：type_feature_totals_before_exclusion
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Exclude the declared record type

- 入力：type_feature_totals_before_exclusion
- 操作：Retain rows whose record_type differs from the excluded value; apply this filter after aggregation.
- 出力：type_feature_totals
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

# 出力契約

Return type_feature_totals. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
