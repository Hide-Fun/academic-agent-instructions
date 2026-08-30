# 対象範囲

Fit, diagnose, and contrast a Poisson mixed count model under an explicit experimental design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Fit the declared model

- 入力：analysis_ready_data
- 操作：Fit count ~ group + (1 | cluster) with glmmTMB and Poisson family only after the author supplies the link. The source calls poisson() without a link argument; do not promote its default-related comment to an explicit setting.
- 出力：fitted_model
- 実行条件：The experimental-unit, replication, block and comparison decisions are resolved; response and predictor roles satisfy the formula.
- 停止条件：Stop for unresolved design, invalid response support, missing role mapping, or a failed fit; do not switch model branches in response to significance or convergence.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Summarize the fitted model

- 入力：fitted_model
- 操作：Call summary on the fitted model and retain the returned model summary without manufacturing unrequested inference columns.
- 出力：model_summary
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if no valid fitted model exists; warnings require interpretation, not automatic branch selection.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Simulate model residuals

- 入力：fitted_model
- 操作：Simulate residuals with DHARMa::simulateResiduals using the author-supplied simulation configuration; retain the residual object without drawing a plot.
- 出力：simulated_residuals
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if seed, simulation count or fitted-model provenance is unresolved; plot rendering is outside this statistics contract.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Check model overdispersion

- 入力：fitted_model
- 操作：Apply performance::check_overdispersion to the supplied fitted model; retain the diagnostic object.
- 出力：overdispersion_diagnostic
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the fitted model is unsupported; a diagnostic p-value never chooses the design or replacement model.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Construct all-pairs group contrasts

- 入力：fitted_model
- 操作：Construct multcomp::glht contrasts with multcomp::mcp(group = "Tukey") for the declared group comparison family; Tukey specifies the contrast matrix, not an assumed summary adjustment.
- 出力：contrast_object
- 実行条件：A compatible fitted model and an explicitly declared all-pairs group family are available.
- 停止条件：Stop for unresolved comparison family, non-estimable contrasts, or a requested conditional/interaction contrast not represented by this group-only model.
- パラメータ：`parameters_by_step.STAT-05`

## STAT-06 Summarize the group contrasts

- 入力：contrast_object
- 操作：Summarize the glht object using the author-confirmed adjustment; preserve the summary object without labelling absent intervals or raw p-values as source-retained.
- 出力：contrast_summary_object
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if adjustment or required extraction policy is unresolved, or contrasts are not estimable.
- パラメータ：`parameters_by_step.STAT-06`

## STAT-07 Extract the contrast summary table

- 入力：contrast_summary_object
- 操作：Use broom::tidy to extract the source contrast summary; apply the declared extraction policy for required intervals, unadjusted p-values and comparison metadata that the source does not explicitly request.
- 出力：contrast_summary
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if requested inference fields are absent or contrast identities are ambiguous; never manufacture unreported values.
- パラメータ：`parameters_by_step.STAT-07`

# 出力契約

Return fitted_model, model_summary, simulated_residuals, overdispersion_diagnostic, contrast_summary. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No offset is present in the source formula. No alternative count family, letter display, EMM stage or diagnostic plots.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
