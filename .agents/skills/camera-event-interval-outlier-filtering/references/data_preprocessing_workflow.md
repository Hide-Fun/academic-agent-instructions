# 対象範囲

Select the last event within each nested interval except the terminal interval of each series, then remove those candidates. Use when interval grouping and within-interval event order have already been established.

# 入力契約

Supply nested_intervals using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Select interval-tail records

- 入力：nested_intervals
- 操作：Within each nested event_data table select its final row, preserving the pre-established row order.
- 出力：nested_tail_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Exclude terminal interval groups

- 入力：nested_tail_candidates
- 操作：Within series_id retain interval_group values less than the maximum interval_group, removing missing values only for the maximum calculation.
- 出力：nonterminal_nested_tails
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Expand candidate event records

- 入力：nonterminal_nested_tails
- 操作：Unnest the selected event_data tables after removing grouping.
- 出力：expanded_tail_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Remove nonidentity technical fields

- 入力：expanded_tail_candidates
- 操作：Drop the two technical metadata fields excluded from source candidate matching.
- 出力：interval_tail_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Expand original event records

- 入力：nested_intervals
- 操作：Unnest the original event_data without selecting tails.
- 出力：all_events
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Remove matching candidate records

- 入力：all_events; interval_tail_candidates
- 操作：Anti-join original events against candidate events; source inference of all shared fields must be replaced by an explicit approved identity contract.
- 出力：cleaned_events
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return interval_tail_candidates, cleaned_events. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
