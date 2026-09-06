# 対象範囲

Run separate single-predictor Bray PERMANOVA tests under one explicit permutation design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Test the first predictor separately

- 入力：bray_distance and aligned predictor_a
- 操作：Apply vegan::adonis2(bray_distance ~ predictor_a, permutations = 9999) under the supplied exchangeability plan.
- 出力：predictor_a_test
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if independence, permutation restrictions, or predictor identity is unresolved.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Test the second predictor separately

- 入力：bray_distance and aligned predictor_b
- 操作：Apply vegan::adonis2(bray_distance ~ predictor_b, permutations = 9999) as a separate test; do not reinterpret the two tests as adjusted effects in a joint model.
- 出力：predictor_b_test
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the cross-test comparison family is unresolved or predictor metadata are misaligned.
- パラメータ：`parameters_by_step.STAT-02`

# 出力契約

Return predictor_a_test, predictor_b_test. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No Bray calculation, joint model, pairwise comparisons, ordination or inferred unrestricted permutation default.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
