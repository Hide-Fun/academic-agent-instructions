# 対象範囲

Render epsilon-carbon versus epsilon-nitrogen values with dynamic limits and declared reference, grouping, and annotation roles. This is a drawing specification for one analysis target, not evidence of a reproduced plot.

# 入力契約

Supply epsilon-carbon x and epsilon-nitrogen y, prepared reference and target objects, all singleton groups, prepared labels_to_show, and the upstream has_singletons flag. With singletons, reference and target objects must already exclude those groups; the singleton object is not limited to targets. Required semantic columns and per-object keys are declared in input_contract and column_roles. Nullable bindings must be supplied before their branch is used. Input safety conditions are contract preconditions, not claims that the source implemented audits. The upstream_rules record already-completed preparation, not instructions to calculate within this module. author_input_ref objects address the named null decision; resolve them before passing their value to a drawing call.

# 番号付きの原子的処理

## VIZ-01 Select the supplied singleton branch

- 入力：has_singletons and prepared role identities
- 操作：Choose the matching prepared-input drawing branch; do not count groups or select rows here.
- 出力：Selected drawing branch
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：The supplied flag or subset consistency is unresolved, or the author has not confirmed use of the dynamic-limit grammar.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Initialize an empty epsilon plot

- 入力：Selected drawing branch
- 操作：Create an empty ggplot base; each following layer supplies its own prepared role and mapping.
- 出力：Empty epsilon plot
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Add the reference uncertainty box

- 入力：Current plot and reference_observations
- 操作：Add the supplied reference object through geom_errorbox with a transparent fill.
- 出力：Plot after add the reference uncertainty box
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Add target uncertainty bars

- 入力：Current plot and target_observations
- 操作：Add target groups through geom_errorbarb with the explicit cap and line settings.
- 出力：Plot after add target uncertainty bars
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Add target mean markers

- 入力：Current plot and target_observations
- 操作：Add stat_mean_point for target groups with white fill and the explicit stroke.
- 出力：Plot after add target mean markers
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Add prepared isotope labels

- 入力：Current plot and labels_to_show
- 操作：Add the supplied text and coordinates with the explicit nudge; do not derive label positions.
- 出力：Plot after add prepared isotope labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Add singleton observations after labels

- 入力：Current plot and singleton_observations
- 操作：Add all supplied singleton observations as points after the label layer.
- 出力：Plot after add singleton observations after labels
- 実行条件：has_singletons is true; otherwise skip this layer.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Apply the supplied plot component

- 入力：Current plot and plot_metadata_component
- 操作：Add the provided plot_metadata_component without assuming or reconstructing its internal contents.
- 出力：Plot after apply the supplied plot component
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-08`

## VIZ-09 Set isotope axis labels

- 入力：current plot
- 操作：Apply carbon and nitrogen axis labels through the named isotope-label helper.
- 出力：Plot after set isotope axis labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-09`

## VIZ-10 Apply the dynamic-limit helper

- 入力：current plot
- 操作：Pass the plot through fix_limit with the explicit ratio; do not invent its limit calculation or inherit fixed-axis settings.
- 出力：Plot after apply the dynamic-limit helper
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：The public limit-helper contract or data-derived limit policy is unresolved, or the author selected a fixed-axis intent.
- パラメータ：`parameters_by_step.VIZ-10`

# 出力契約

Return plot_object with only the selected branch's ordered layers and explicit components; retain the prepared input objects unchanged. The limit helper's internal axis rule and rendered appearance remain unverified; delta and epsilon singleton layers have different source-confirmed order.

# 完了条件

All branch-relevant author questions, column bindings, and input keys are resolved; coordinates obey the declared missingness policy; layer order matches the selected branch. Check for unexpected omissions, label overlap and clipping when an authorized rendering is available. No new plot was rendered during specification, so those visual checks remain unverified. Do not alter limits, nudges, or label inclusion without approval.

# 対象外

Upstream role assignment, row selection, summaries, uncertainty calculation outside named drawing helpers, label coordinates, inference, file I/O, environment setup and cross-target combination are outside this family. Package helper internals and unspecified defaults are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve the following branch-relevant decisions; a null is an unresolved requirement, not a default.

- `column_roles.labels_to_show.label_text`: Bind the label_text column in the prepared labels_to_show object.
- `column_roles.labels_to_show.label_x`: Bind the label_x column in the prepared labels_to_show object.
- `column_roles.labels_to_show.label_y`: Bind the label_y column in the prepared labels_to_show object.
- `column_roles.reference_observations.x`: Bind the x column in the prepared reference_observations object.
- `column_roles.reference_observations.y`: Bind the y column in the prepared reference_observations object.
- `column_roles.singleton_observations.x`: Bind the x column in the prepared singleton_observations object.
- `column_roles.singleton_observations.y`: Bind the y column in the prepared singleton_observations object.
- `column_roles.target_observations.group`: Bind the group column in the prepared target_observations object.
- `column_roles.target_observations.x`: Bind the x column in the prepared target_observations object.
- `column_roles.target_observations.y`: Bind the y column in the prepared target_observations object.
- `input_contract.roles.labels_to_show.unique_key`: Declare the traceable row key or explicit non-keyed policy for labels_to_show; do not remove duplicate observations implicitly.
- `input_contract.roles.plot_metadata_component.content`: Supply and confirm the external plot_metadata_component; its contents are not known to be theme-only.
- `input_contract.roles.reference_observations.unique_key`: Declare the traceable row key or explicit non-keyed policy for reference_observations; do not remove duplicate observations implicitly.
- `input_contract.roles.singleton_observations.unique_key`: Declare the traceable row key or explicit non-keyed policy for singleton_observations; do not remove duplicate observations implicitly.
- `input_contract.roles.target_observations.unique_key`: Declare the traceable row key or explicit non-keyed policy for target_observations; do not remove duplicate observations implicitly.
- `validation_parameters.author_decisions.annotation_overlap_policy`: Define annotation overlap policy.
- `validation_parameters.author_decisions.data_derived_limit_rule`: Define data derived limit rule.
- `validation_parameters.author_decisions.epsilon_axis_roles`: Define epsilon axis roles.
- `validation_parameters.author_decisions.fixed_vs_dynamic_branch`: Define fixed vs dynamic branch.
- `validation_parameters.author_decisions.label_position_contract`: Define label position contract.
- `validation_parameters.author_decisions.mean_point_helper_contract`: Confirm the public stat_mean_point contract and required prepared columns without expanding its internals.
- `validation_parameters.author_decisions.missing_coordinate_policy`: Declare the prepared-input policy for missing or non-finite coordinates and any permitted omitted rows.
- `validation_parameters.author_decisions.prepared_role_identity`: Confirm each prepared object represents the declared role for one analysis target.
- `validation_parameters.author_decisions.public_text_size`: Choose the public geom_text size for the intended label measure; the source conversion cannot be ported as an unconfirmed constant.
- `validation_parameters.author_decisions.reference_outline_colour`: Specify the semantic reference outline colour for this input.
- `validation_parameters.author_decisions.show_label_policy`: Confirm the upstream exclusion policy used to create labels_to_show.
- `validation_parameters.author_decisions.singleton_branch_contract`: Confirm that has_singletons and all prepared subsets are consistent, including reference-group singletons where applicable.
- `validation_parameters.author_decisions.target_and_reference_roles`: Define target and reference roles.
- `validation_parameters.author_decisions.uncertainty_helper_contract`: Define uncertainty helper contract.
