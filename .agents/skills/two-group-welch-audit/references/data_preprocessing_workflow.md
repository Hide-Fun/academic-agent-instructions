# 対象範囲

Prepare the ordered two-group sample and its descriptive summaries and extracted means.

# 入力契約

The source filters/factors at lines 48-55, tests at 57-60, summarizes/extracts means at 62-75, then assembles results at 77-104. Both descriptive summaries and Welch inference depend on the same prepared sample, not on each other; grouping PREP steps here expresses that partial dependency rather than claiming a different adopted source order.

# 番号付きの原子的処理

## PREP-01 Select the two-group nonmissing test sample

- 入力：observed_response_data
- 操作：Retain rows with nonmissing response and group in the declared ordered pair only.
- 出力：selected_welch_sample
- 実行条件：The ordered group pair is supplied.
- 停止条件：Stop for unresolved pair membership, nonfinite retained values or unauthorized longitudinal pooling.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Order the test-group factor

- 入力：selected_welch_sample
- 操作：Set group factor levels to group_a then group_b, preserving every selected row.
- 出力：analysis_ready_data
- 実行条件：The selected sample contains both declared groups.
- 停止条件：Stop if either required group is absent or ordering is unresolved.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Summarize the two test groups

- 入力：analysis_ready_data
- 操作：Compute row count, mean and sample standard deviation by group; row count does not establish independent replication.
- 出力：welch_group_summary
- 実行条件：The same filtered/factored data used by the Welch test are available.
- 停止条件：Stop if summary rows refer to a different sample or independent units are inferred from row count.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Extract the ordered group means

- 入力：welch_group_summary
- 操作：Select the mean for group_a and the mean for group_b according to the declared pair, retaining each group identity and position without calculating an inferential result.
- 出力：ordered_group_means
- 実行条件：Exactly one summary row exists for each declared group.
- 停止条件：Stop if either mean is missing or duplicated.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Expose analysis_ready_data, welch_group_summary, ordered_group_means with the exact declared roles and keys. No input row is asserted to be an independent replicate.

# 完了条件

Declared data transformations and keys match the source; unresolved data-role decisions prevent execution.

# 対象外

No model fitting, residual simulation, statistical tests, drawing or saving.

# AUTHOR_INPUT_NEEDED

Resolve each listed data selection or validity decision before preprocessing.
