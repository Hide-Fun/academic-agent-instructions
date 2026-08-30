# 対象範囲

Compute multivariate dispersion from a supplied compatible distance and test it across a declared grouping role.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Compute multivariate group dispersion

- 入力：distance_object and aligned group
- 操作：Apply vegan::betadisper(distance_object, group) without inventing an unobserved centre, bias-adjustment or eigenvalue policy.
- 出力：dispersion_object
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if distance geometry, group alignment or necessary dispersion settings are unresolved.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Test the dispersion object with ANOVA

- 入力：dispersion_object
- 操作：Call anova(dispersion_object); this source performs ANOVA, not a separately configured permutation dispersion test.
- 出力：dispersion_anova
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if ANOVA assumptions are incompatible with the declared independent units; do not switch silently to a permutation test.
- パラメータ：`parameters_by_step.STAT-02`

# 出力契約

Return dispersion_object, dispersion_anova. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No distance computation, PERMANOVA, pairwise contrasts or permutation-test stage.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
