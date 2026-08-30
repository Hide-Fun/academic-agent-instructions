# 対象範囲

Draw prepared focal-category probabilities across ordered scenarios with supplied estimability labels. Use for sensitivity displays after probabilities, ordering and tile labels are already prepared.

# 入力契約

Supply scenario_probabilities. The input is already limited to one analysis; mixed project inputs must be separated upstream. Factors are already ordered, with scenario order reversed upstream. tile_label is already formatted by the source rule: two decimal places for estimable probability and NE otherwise. No factor construction, reversal, numeric formatting, probability calculation or estimability decision occurs here.

# 番号付きの原子的処理

## VIZ-01 Initialize scenario probability mapping

- 入力：scenario_probabilities
- 操作：Map prepared focal_category, scenario and probability to x, y and fill.
- 出力：scenario_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw bordered probability tiles

- 入力：scenario_base
- 操作：Draw tiles with white borders of linewidth 0.3.
- 出力：probability_tiles
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Draw prepared estimability labels

- 入力：probability_tiles
- 操作：Draw supplied tile_label values with size 3.2 and explicit na.rm TRUE.
- 出力：labeled_probability_tiles
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Configure the probability fill scale

- 入力：labeled_probability_tiles
- 操作：Use the source zero-to-one gradient with the explicit missing-value colour and supplied probability legend meaning.
- 出力：scaled_probability_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Attach scenario interpretation labels

- 入力：scaled_probability_plot
- 操作：Use supplied axis labels, title and justified subtitle. Do not assert scientific comparability from a source-local subtitle.
- 出力：labeled_scenario_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Apply the minimal probability theme

- 入力：labeled_scenario_plot
- 操作：Apply theme_minimal with base size ten.
- 出力：minimal_scenario_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Style scenario axes and title position

- 入力：minimal_scenario_plot
- 操作：Remove the grid, rotate x labels by 30 degrees with right justification and position the title relative to the complete plot.
- 出力：scenario_heatmap
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-07`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
