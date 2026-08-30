# 対象範囲

Render delta-carbon and delta-nitrogen seasonal views from declared response, uncertainty, grouping, and order roles. This is a drawing specification for one analysis target, not evidence of a reproduced plot.

# 入力契約

Supply one selected-season delta-carbon x versus delta-nitrogen y observation object and its prepared label object. Seasons are alternative input selections, never independent subplot units here. Fill-group identities, palette, ordering, font and external text elements require author choices. The separate label object must contain the grouping column used by the base mapping. Base group, label group and label_text bindings name the same source-shared column; mismatched bindings are a stop condition, not permission to change layer arguments. Required semantic columns and per-object keys are declared in input_contract and column_roles. Nullable bindings must be supplied before their branch is used. Input safety conditions are contract preconditions, not claims that the source implemented audits. The upstream_rules record already-completed preparation, not instructions to calculate within this module. author_input_ref objects address the named null decision; resolve them before passing their value to a drawing call.

# 番号付きの原子的処理

## VIZ-01 Select one prepared seasonal alternative

- 入力：Prepared seasonal objects and branch decisions
- 操作：Choose exactly one applicable drawing alternative for the supplied selected-season objects; do not select rows or compose seasonal views.
- 出力：Selected seasonal drawing branch
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Initialize seasonal isotope coordinates

- 入力：selected_season_observations
- 操作：Create the plot base with x, y and drawing group roles.
- 出力：Base seasonal isotope plot
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Add grouped uncertainty bars

- 入力：current plot
- 操作：Add one geom_errorbarb layer with its explicit cap and line settings.
- 出力：Plot after add grouped uncertainty bars
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Add fill-group mean markers

- 入力：current plot
- 操作：Add one stat_mean_point layer with semantic fill mapping and the explicit marker geometry.
- 出力：Plot after add fill-group mean markers
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Add prepared formatted labels

- 入力：Current plot and selected_season_labels
- 操作：Add one geom_marquee layer from prepared label coordinates and text; keep the supplied right justification.
- 出力：Plot after add prepared formatted labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Apply the ordered fill alternative

- 入力：current plot
- 操作：Set fill values, limits and breaks to the supplied ordered categories with explicit drop false.
- 出力：Plot after apply the ordered fill alternative
- 実行条件：selected_drawing_variant is ordered_fill; skip for palette_only.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Apply the palette-only alternative

- 入力：current plot
- 操作：Set only the fill palette; do not add ordering or dropping arguments absent from this branch.
- 出力：Plot after apply the palette-only alternative
- 実行条件：selected_drawing_variant is palette_only; skip for ordered_fill.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Set plain isotope axis labels

- 入力：current plot
- 操作：Apply carbon and nitrogen label_isotope calls with explicit non-markdown output.
- 出力：Plot after set plain isotope axis labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-08`

## VIZ-09 Apply the seasonal axis theme

- 入力：current plot
- 操作：Add the explicit margins, supplied title/text elements, and axis-line/tick widths as one theme component.
- 出力：Plot after apply the seasonal axis theme
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-09`

# 出力契約

Return plot_object with only the selected branch's ordered layers and explicit components; retain the prepared input objects unchanged. Both axes are isotope coordinates; season has already been selected upstream. The declared upper-stream label offsets are not recomputed here.

# 完了条件

All branch-relevant author questions, column bindings, and input keys are resolved; coordinates obey the declared missingness policy; layer order matches the selected branch. Check for unexpected omissions, label overlap and clipping when an authorized rendering is available. No new plot was rendered during specification, so those visual checks remain unverified. Do not alter limits, nudges, or label inclusion without approval.

# 対象外

Upstream role assignment, row selection, summaries, uncertainty calculation outside named drawing helpers, label coordinates, inference, file I/O, environment setup and cross-target combination are outside this family. Package helper internals and unspecified defaults are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve the following branch-relevant decisions; a null is an unresolved requirement, not a default.

- `column_roles.selected_season_labels.group`: Bind the group column in the prepared selected_season_labels object.
- `column_roles.selected_season_labels.label_text`: Bind the label_text column in the prepared selected_season_labels object.
- `column_roles.selected_season_labels.label_x`: Bind the label_x column in the prepared selected_season_labels object.
- `column_roles.selected_season_labels.label_y`: Bind the label_y column in the prepared selected_season_labels object.
- `column_roles.selected_season_observations.fill_group`: Bind the fill_group column in the prepared selected_season_observations object.
- `column_roles.selected_season_observations.group`: Bind the group column in the prepared selected_season_observations object.
- `column_roles.selected_season_observations.x`: Bind the x column in the prepared selected_season_observations object.
- `column_roles.selected_season_observations.y`: Bind the y column in the prepared selected_season_observations object.
- `input_contract.roles.selected_season_labels.unique_key`: Declare the traceable row key or explicit non-keyed policy for selected_season_labels; do not remove duplicate observations implicitly.
- `input_contract.roles.selected_season_observations.unique_key`: Declare the traceable row key or explicit non-keyed policy for selected_season_observations; do not remove duplicate observations implicitly.
- `validation_parameters.author_decisions.annotation_or_scale_policy`: Define annotation or scale policy.
- `validation_parameters.author_decisions.axis_text_element`: Supply the external axis-text theme element with explicit supported settings.
- `validation_parameters.author_decisions.axis_title_element`: Supply the external axis-title theme element with explicit supported settings.
- `validation_parameters.author_decisions.display_order_policy`: Define display order policy.
- `validation_parameters.author_decisions.fill_order`: Supply the ordered fill categories for the limits-and-breaks alternative.
- `validation_parameters.author_decisions.fill_palette`: Supply the semantic fill-group to colour mapping.
- `validation_parameters.author_decisions.font_family`: Specify the label font family.
- `validation_parameters.author_decisions.group_order`: group order.
- `validation_parameters.author_decisions.label_positions`: label positions.
- `validation_parameters.author_decisions.mean_point_helper_contract`: Confirm the public stat_mean_point input contract and the intended meaning of its marker.
- `validation_parameters.author_decisions.missing_coordinate_policy`: Declare the prepared-input policy for missing or non-finite coordinates and any permitted omitted rows.
- `validation_parameters.author_decisions.missing_value_policy`: Define missing value policy.
- `validation_parameters.author_decisions.prepared_role_identity`: Confirm each prepared object represents the declared role for one analysis target.
- `validation_parameters.author_decisions.public_text_size`: Choose the public geom_marquee size for the intended label measure without an unconfirmed conversion constant.
- `validation_parameters.author_decisions.selected_drawing_variant`: Select the supported seasonal drawing alternative for the already selected input.
- `validation_parameters.author_decisions.selected_season`: selected season.
- `validation_parameters.author_decisions.uncertainty_helper_contract`: Confirm the public geom_errorbarb input contract and uncertainty semantics.
- `validation_parameters.author_decisions.uncertainty_summary`: uncertainty summary.
