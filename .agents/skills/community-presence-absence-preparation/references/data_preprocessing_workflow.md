# 対象範囲

Reshape feature count columns and encode positive counts as presence. Use for binary community preparation when sampling units and handling of invalid counts are established.

# 入力契約

Supply wide_community_counts using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Pivot community features to long form

- 入力：wide_community_counts
- 操作：Pivot declared feature columns into feature_id and count, preserving identifier columns.
- 出力：long_feature_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Encode positive counts

- 入力：long_feature_counts
- 操作：Set presence to one when count > 0 and zero otherwise, using if_else with no explicit missing-value alternative.
- 出力：long_presence
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

# 出力契約

Return long_presence. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
