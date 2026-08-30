# 対象範囲

Run SIMPER on a validated composition and declared grouping under an explicit permutation design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Run SIMPER decomposition

- 入力：analysis_ready_data composition matrix with aligned group
- 操作：Run vegan::simper(composition, group, permutations = 999) after setting seed 123; preserve the supplied composition without zero replacement or geometry changes.
- 出力：simper_result
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop for unresolved composition geometry, zero handling, comparison family or permutation exchangeability.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Summarize SIMPER contributions

- 入力：simper_result
- 操作：Call summary(simper_result) and retain its returned group-pair/feature contributions without claiming a source-specified tabular extraction policy.
- 出力：simper_summary
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the SIMPER result is unavailable or requested inferential columns are not returned.
- パラメータ：`parameters_by_step.STAT-02`

# 出力契約

Return simper_result, simper_summary. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Zero replacement, composition transformation, distance generation, PERMANOVA and plotting are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
