---
name: isotope-plot-epsilon
description: Draw single-project epsilon isotope figures from prepared named-list or dynamic-role inputs. Excludes isotope calculation and inference.
---

# isotope_plot_epsilon

Render the ε variant without changing the scientific preprocessing.

## Select the input contract

- **Named-list implementation:** If prepared inputs satisfy [input-contract.md](references/input-contract.md), read [named-list rendering](references/named-list-rendering.md) and use the existing R function unchanged.
- **Dynamic role specification:** For explicitly supplied observation roles, singleton flag, labels and external plot components, read [dynamic workflow](references/modes/dynamic-spec/data_visualization_workflow.md) with [parameters](references/modes/dynamic-spec/data_visualization_params.json), then implement that selected grammar in project code. Resolve the applicable bindings and author decisions before drawing. This is the absorbed dynamic-limit skill's contract, not an adapter to the named-list function.

Choose by declared roles and requested grammar, not by the presence of dynamic axes: both modes use data-derived limits. If the mode is ambiguous, inspect the input roles and resolve only that uncertainty. Never silently coerce roles, filter rows, calculate isotope values or replace an external plot component to make the named-list implementation accept a different contract.

In dynamic mode, preserve the supplied singleton branch, reference and label policy, exact layer order and public helper arguments. Do not import the named-list mode's label exclusions, theme or reference colours into it. Delta and epsilon retain different singleton-layer order. Preserve the inherited group/label binding for delta. Inspect the rendered result and hand a finished plot to `$save-publication-figure` only when export is requested. Static contract validation does not establish rendered equivalence.

The mode directory retains provenance and out-of-scope module records for maintenance. Its unverified-render statements describe the inherited specification, not a waiver of the current task's visual check. Read the named-list rendering reference only for named-list work.

## Execute and finish

For the named-list implementation, read [rendering and checks](references/named-list-rendering.md) before calling the function. For dynamic roles, use the selected dynamic workflow and parameters above without importing named-list rules.

Complete the requested figure and inspect its render. Preserve the selected mode's labels, references, singleton behavior and layer order. Repair visual defects within that contract; report missing inputs, packages or save settings instead of silently substituting a different specification. Export follows the target project's format and dimension contract.
