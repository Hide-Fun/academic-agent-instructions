# 対象範囲

Sum binary feature presence by unit and report the minimum and maximum richness. Use for an audit of already binary long community records.

# 入力契約

Supply binary_feature_records using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Sum feature presence by unit

- 入力：binary_feature_records
- 操作：Sum presence within unit_id; no missing-value argument is explicit. The same source aggregate used twice is computed once for both extrema.
- 出力：unit_richness
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Extract minimum richness

- 入力：unit_richness
- 操作：Apply min to the richness vector without an explicit missing-value argument.
- 出力：minimum_richness
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Extract maximum richness

- 入力：unit_richness
- 操作：Apply max to the same richness vector without an explicit missing-value argument.
- 出力：maximum_richness
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

# 出力契約

Return unit_richness, richness_extrema. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
