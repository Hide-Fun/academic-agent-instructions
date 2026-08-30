# 対象範囲

Derive observed success rates, zero/nonzero classes and descriptive grouped row counts.

# 入力契約

Use the observed count rows associated with the supplied fitted model. The source performs this branch after the DHARMa calls, but neither branch consumes the other’s result. analysis_ready_data is the actual rate/class intermediate, not an invented passthrough transformation.

# 番号付きの原子的処理

## PREP-01 Calculate observed success rates

- 入力：observed_count_data
- 操作：Calculate success / (success + failure) without fitting or simulating any model.
- 出力：observed_rate_data
- 実行条件：Count roles and denominator policy are resolved.
- 停止条件：Stop for invalid counts or unresolved zero-denominator handling; do not drop observations silently.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Classify zero success rates

- 入力：observed_rate_data
- 操作：Classify rate == 0 as zero and each other valid rate as nonzero, retaining the original observation and grouping columns.
- 出力：analysis_ready_data
- 実行条件：The observed rate column is valid.
- 停止条件：Stop when missing/nonfinite rate handling is unresolved.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Count observed zero-rate classes

- 入力：analysis_ready_data
- 操作：Count rows by group, block, cluster and zero-rate class; the count is descriptive, not an independent-replicate count.
- 出力：zero_rate_counts
- 実行条件：Grouping roles are resolved.
- 停止条件：Stop if grouping metadata are absent or ambiguous.
- パラメータ：`parameters_by_step.PREP-03`

# 出力契約

Expose analysis_ready_data, zero_rate_counts with the exact declared roles and keys. No input row is asserted to be an independent replicate.

# 完了条件

Declared data transformations and keys match the source; unresolved data-role decisions prevent execution.

# 対象外

No model fitting, residual simulation, statistical tests, drawing or saving.

# AUTHOR_INPUT_NEEDED

Resolve each listed data selection or validity decision before preprocessing.
