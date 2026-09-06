---
name: isotope-plot-epsilon
description: Draw single-project epsilon isotope figures from prepared inputs using either the bundled named-list R function or a declared dynamic-limit role specification. Select by input contract; preserve reference, singleton and label-layer differences without implicit preprocessing.
---

# isotope_plot_epsilon

Render the ε variant without changing the scientific preprocessing.

## Select the input contract

- **Named-list implementation:** If prepared inputs satisfy [input-contract.md](references/input-contract.md), follow the workflow below and use the existing R function unchanged.
- **Dynamic role specification:** For explicitly supplied observation roles, singleton flag, labels and external plot components, read [dynamic workflow](references/modes/dynamic-spec/data_visualization_workflow.md) with [parameters](references/modes/dynamic-spec/data_visualization_params.json), then implement that selected grammar in project code. Resolve the applicable bindings and author decisions before drawing. This is the absorbed dynamic-limit skill's contract, not an adapter to the named-list function.

Choose by declared roles and requested grammar, not by the presence of dynamic axes: both modes use data-derived limits. If the mode is ambiguous, inspect the input roles and resolve only that uncertainty. Never silently coerce roles, filter rows, calculate isotope values or replace an external plot component to make the named-list implementation accept a different contract.

In dynamic mode, preserve the supplied singleton branch, reference and label policy, exact layer order and public helper arguments. Do not import the named-list mode's label exclusions, theme or reference colours into it. Delta and epsilon retain different singleton-layer order. Preserve the inherited group/label binding for delta. Inspect the rendered result and hand a finished plot to `$save-publication-figure` only when export is requested. Static contract validation does not establish rendered equivalence.

The mode directory also retains the original provenance and out-of-scope module records for maintenance. The following workflow and checks apply to the named-list implementation only.

## Workflow

1. Confirm that R has `ggplot2` and `ggbothbar` available.
2. Read [references/input-contract.md](references/input-contract.md) when mapping user data into the required roles or diagnosing validation failures.
3. Keep all isotope calculations, group construction, and aggregation outside this Skill. Ask for prepared inputs if any required role is missing. If the isotope quantity, reference rule, uncertainty, or panel comparison is not yet fixed, use `$isotope-figure-workflow` first instead of coercing the input into this Skill's list contract.
4. Copy `scripts/isotope_plot_epsilon.R` into the target project's reproducible analysis scripts before using it for a deliverable. Do not overwrite a differing existing file; choose a new descriptive filename instead.
5. Source the copied script and call `isotope_plot_epsilon(data)`, where `data` contains one project's named data frames as defined by the input contract.
6. Hand the returned ggplot object to `$save-publication-figure`, using the target project's explicit format and dimensions. Do not invent output dimensions when the user or project does not specify them.
7. Inspect the rendered figure and verify the checklist below.

```r
source("scripts/isotope_plot_epsilon.R")
epsilon_plot <- isotope_plot_epsilon(epsilon_data)
```

Saving is deliberately separate from this function and follows the selected export Skill and project contract.

## Required checks

- The output is one untagged panel for one project. Reject inputs containing more than one project identifier.
- Direct labels exclude exactly `Autotrophic plants`.
- Green reference boxes are present and the horizontal and vertical zero lines are the last data layers.
- Data-derived axis limits, aspect ratio, theme, point sizes, error bars, and label nudges match [references/plot-spec.json](references/plot-spec.json). Use fixed limits only when the user or an external figure specification explicitly requires them.
- Labels are not clipped or unreadably overlapped.
- Report any missing package, invalid input, omitted save setting, or unresolved visual overlap instead of silently changing the specification.
