# 対象範囲

Select categories with declared inclusion and exclusion patterns, then collapse one category class into a comparison group. Use before a direct category comparison requiring ordered classification rules.

# 入力契約

Supply category_observations using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Apply category inclusion and exclusion

- 入力：category_observations
- 操作：Retain rows matching either inclusion pattern and not matching the exclusion pattern, using string detection in that order of logical conjunction.
- 出力：eligible_categories
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Collapse categories by ordered rules

- 入力：eligible_categories
- 操作：First preserve a category matching the preserve pattern; otherwise map a category matching the collapse pattern to one declared label.
- 出力：collapsed_categories
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Encode comparison-group factors

- 入力：collapsed_categories
- 操作：Convert the comparison-group result to a factor.
- 出力：direct_comparison_data
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

# 出力契約

Return direct_comparison_data. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
