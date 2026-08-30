# 対象範囲

Draw supplied PC1 and PC2 scores with semantic colour and shape roles. Use after PCA computation and explained-variance axis labels have been prepared.

# 入力契約

Supply pca_scores. The input is already limited to one analysis; mixed project inputs must be separated upstream. Axis labels must be supplied from the source upstream rule: PC axis name followed by the corresponding variance proportion multiplied by 100, rounded with signif(..., 3), and percent notation. This describes input provenance, not a VIZ transformation.

# 番号付きの原子的処理

## VIZ-01 Initialize PCA score mapping

- 入力：pca_scores
- 操作：Map supplied PC1 and PC2 scores to x and y, with colour_group and shape_group as aesthetic roles.
- 出力：pca_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw PCA score points

- 入力：pca_base
- 操作：Add score points of size 2.8.
- 出力：pca_points
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Attach prepared variance-explained labels

- 入力：pca_points
- 操作：Use the supplied x and y labels, already containing the explained variance percentages. Do not compute variance or format labels here.
- 出力：labeled_pca_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Apply the black-and-white theme

- 入力：labeled_pca_plot
- 操作：Apply theme_bw with no additional explicit arguments.
- 出力：pca_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
