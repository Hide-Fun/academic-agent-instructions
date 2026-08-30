# 対象範囲

Summarize two declared groups and compute a Welch mean-difference audit with confidence interval and test statistics.

# 入力契約

The Welch test consumes analysis_ready_data. Result assembly consumes that test and the PREP summaries/extracted means from the identical ordered sample. Source order is filter/factor, test, group summaries/mean extraction, result assembly; the summaries are logically independent of the test result.

# 番号付きの原子的処理

## STAT-01 Compute the Welch comparison

- 入力：analysis_ready_data
- 操作：Apply stats::t.test(response ~ group) for the declared Welch independent-group mean comparison; confidence level is an unresolved author decision because the source call does not specify it.
- 出力：welch_test_result
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop for unresolved confidence level, inapplicable independence, insufficient data or undefined test variance.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Calculate the ordered mean difference

- 入力：ordered_group_means
- 操作：Calculate mean_a - mean_b from the two extracted observed group means; preserve the direction used by the ordered Welch comparison.
- 出力：ordered_mean_difference
- 実行条件：Both group means and the declared ordering are available.
- 停止条件：Stop if either group mean is absent or the test uses a different group order.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Assemble the Welch audit row

- 入力：welch_test_result, welch_group_summary and ordered_mean_difference
- 操作：Retain comparison identity, response identity, group labels, each n/mean/sd, mean difference, t, degrees of freedom, p-value and confidence interval. Cosmetic formatted p-value text is excluded.
- 出力：welch_audit_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the test interval does not refer to the same ordered difference or the comparison family is unresolved.
- パラメータ：`parameters_by_step.STAT-03`

# 出力契約

Return welch_audit_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Filtering, factor ordering, descriptive aggregation and group-mean extraction belong to PREP. No normality test, repeated-measures inference, model fitting, multiplicity adjustment, EMM or letters. Unresolved upper-longitudinal applicability remains a stop, not evidence against standalone Welch validity.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
