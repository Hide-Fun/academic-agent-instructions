# 対象範囲

Draw grouped rate observations with quasirandom points and the source mean/SD stat_summary layers. Use for descriptive rate displays, without replacing named summary helpers or conducting inference.

# 入力契約

Supply rate_observations. The input is already limited to one analysis; mixed project inputs must be separated upstream. The rate values and categorical groups are prepared upstream. Axis semantics must be resolved through the supplied role names because the source has no explicit axis-label call. Named stat_summary internals are not expanded or replaced with fabricated prepared errorbars.

# 番号付きの原子的処理

## VIZ-01 Initialize grouped rate mapping

- 入力：rate_observations
- 操作：Map the prepared categorical group to x and rate to y.
- 出力：rate_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw quasirandom observations

- 入力：rate_base
- 操作：Add the quasirandom point layer with horizontal spread 0.1 and alpha 0.2.
- 出力：rate_observations_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Draw source mean-SD errorbars

- 入力：rate_observations_plot
- 操作：Call stat_summary with mean_sdl and mult one, drawing errorbars; retain the helper call rather than expanding its calculations.
- 出力：rate_errorbar_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Draw source mean points

- 入力：rate_errorbar_plot
- 操作：Call stat_summary with mean, using the explicit point geometry and appearance.
- 出力：rate_mean_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Identify the descriptive interval

- 入力：rate_mean_plot
- 操作：Set the caption to mean plus or minus SD; do not describe it as a confidence interval.
- 出力：rate_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
