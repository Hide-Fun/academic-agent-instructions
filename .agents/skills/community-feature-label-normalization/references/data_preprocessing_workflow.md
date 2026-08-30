# 対象範囲

Construct an identifier-to-label replacement map and apply it to community feature columns. Use when an annotation table supplies the intended labels and collision handling has been confirmed.

# 入力契約

Supply identification_labels, community_table using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Normalize query separators

- 入力：identification_labels
- 操作：Replace the first hyphen in each query_id with an underscore.
- 出力：normalized_query_ids
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Extract feature identifiers

- 入力：normalized_query_ids
- 操作：Extract the feature identifier using the declared regular expression.
- 出力：extracted_feature_ids
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Construct the label replacement map

- 入力：extracted_feature_ids; identification_labels
- 操作：Name the label vector with extracted feature identifiers. No uniqueness or collision validation occurs in the source.
- 出力：feature_label_map
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Apply feature label replacements

- 入力：community_table; feature_label_map
- 操作：Apply all replacements to names of the declared feature columns, leaving other names unchanged.
- 出力：labeled_community_table
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Return labeled_community_table. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
