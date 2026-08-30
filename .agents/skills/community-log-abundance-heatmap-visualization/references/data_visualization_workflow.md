# 対象範囲

Draw a fixed-coordinate tile heatmap of prepared log abundance across feature and stage roles. Use when log values, ordered categories and semantic facet labels are already prepared.

# 入力契約

Supply heatmap_data. The input is already limited to one analysis; mixed project inputs must be separated upstream. log_abundance must already equal the source natural-log abundance role. The source-local host and family label normalization is upstream and is not repeated. Do not calculate logs, abbreviations or category ordering in this module.

# 番号付きの原子的処理

## VIZ-01 Initialize the log-abundance heatmap

- 入力：heatmap_data
- 操作：Map feature_id to x, growth_stage to y and the already calculated log_abundance to fill. Do not transform abundance here.
- 出力：heatmap_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw abundance tiles

- 入力：heatmap_base
- 操作：Add the tile layer with no additional explicit arguments.
- 出力：tiled_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Arrange free-scale facet cells

- 入力：tiled_heatmap
- 操作：Facet by row_facet and column_facet with free space and free scales and switch the row strips to the opposite side.
- 出力：faceted_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Rotate discrete feature-axis labels

- 入力：faceted_heatmap
- 操作：Use a discrete x scale with guide_axis at 90 degrees.
- 出力：heatmap_with_x_guide
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Style heatmap facets and text

- 入力：heatmap_with_x_guide
- 操作：Apply the explicit spacing, major-grid, outer-strip and markdown-strip settings.
- 出力：styled_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Remove axis titles

- 入力：styled_heatmap
- 操作：Set both axis labels to explicit null.
- 出力：untitled_axes_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Set fixed-coordinate geometry

- 入力：untitled_axes_heatmap
- 操作：Add coord_fixed without supplying unobserved default arguments.
- 出力：fixed_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Add the facet-code caption

- 入力：fixed_heatmap
- 操作：Attach the supplied explanation of the prepared facet labels.
- 出力：heatmap_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-08`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
