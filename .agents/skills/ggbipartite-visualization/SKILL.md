---
name: ggbipartite-visualization
description: "Create or refine editable bipartite-network figures in R with ggbipartite and optional ggtree panels, including abundance or binary links, node metadata, original branch-length scales, annotations, and publication exports. Use for visualization, not network analysis, tree inference, or statistical testing."
---

# ggbipartite Visualization

Turn an interaction matrix or long table, optional phylogenetic trees, and
optional node metadata into a reproducible figure whose ggplot panels and
layers remain directly editable. Preserve weights, identifiers, branch-length
meaning, and annotations. A request to inspect an existing figure remains
read-only unless a change is also requested.

## Select the coordinate route

Read only the references needed by the task:

- For a network without trees, or for constructing the network panel before a
  tree composition, read
  [manual-network-layers.md](references/manual-network-layers.md). Build every
  `geom_bipnet_*()` layer directly from one `layout_bipartite()` result.
- For one or two adjusted tree panels, connector panels, and an explicitly
  assembled patchwork, also read
  [manual-tree-composition.md](references/manual-tree-composition.md).
- When original branch-length units are required, read
  [original-scale-binary.md](references/original-scale-binary.md). This route
  uses original `ggtree()` coordinates and explicit tip positions. The bundled
  branch-preserving recipe is binary-only; do not silently convert abundance
  data or label adjusted shared-layout coordinates as original units.
- For scientific names, support labels, existing node-level results, or file
  output, read
  [annotation-and-export.md](references/annotation-and-export.md).

The shared-layout guidance is adapted from
*ggbipartiteで始める二部ネットワーク可視化* in `Hide-Fun/viz_cophylo`,
source commit `636f17d47c885b4f1e5f52ad1b85e001a992f751`
(`ggbipartite-visualization-ja.qmd`). The advanced recipes retain validated
parts of the publication-oriented workflow. They target ggbipartite 0.10.0,
ggplot2 4.0.3, and ggtree 4.1.2 as a compatibility baseline, not as an
instruction to install or downgrade packages. Check the current project's
package source, exports, arguments, and layer data before adapting another API.

## Establish the inputs

- Resolve the actual files, row and column entities, weight column, optional
  trees, metadata keys, interaction meaning, and requested outputs. Ask only
  about unresolved choices that change scientific meaning or select among
  ambiguous inputs.
- Explicitly choose abundance versus presence/absence. Missing observations
  are not automatically absence. Do not silently aggregate duplicate cells,
  normalize or transform weights, rename IDs, or prune trees.
- Require finite nonnegative weights, unique nonblank matrix IDs, and a positive
  total. Report zero-total row and column IDs and obtain an explicit filtering
  policy; never invent pseudocounts or virtual interactions.
- For long data, verify the selected columns, reject duplicate row-column pairs
  unless the user has chosen an aggregation rule, and settle whether unlisted
  pairs mean zero or missing before layout construction.
- Check tree-tip and data-ID equality or obtain an explicit drop/prune policy.
  Join metadata by IDs rather than row numbers, verify required coverage, and
  keep display labels separate from identifiers.
- Source [scripts/ggbipartite_helpers.R](scripts/ggbipartite_helpers.R) from the
  resolved skill directory when its deterministic input, tip-position, panel-
  range, or label-width checks apply. The helpers do not import files, alter
  data, or generate a completed figure.

## Preserve editability and visual invariants

- Compute one shared layout and pass the same `layout =` object to every
  shared-layout network layer. Map joined metadata using ordinary prefixed
  columns such as `row_group`; reserve raw metadata keys and `after_stat()` for
  the original-scale raw-layer route.
- Keep network, row tree, row connector, column connector, and column tree as
  separately named ggplot objects until final assembly. Add, remove, and style
  their layers explicitly.
- A common data-space y range is insufficient. Tree compositions also require
  identical y expansion, physical panel height, and top/bottom margins. Do not
  apply a fixed aspect ratio only to the network panel of a multipanel figure.
- Measure labels using the final renderer, font, style, and size. Reserve their
  physical width on the inward tree margin, then configure connector gaps in
  millimetres. Example gap values are starting points, not universal defaults.
- Do not use a final patchwork-wide margin theme that overwrites component
  margins. Use coordinate zooming rather than falsifying scale limits to hide
  unwanted computed geometry.
- Distinguish original branch-length units from equal physical scales across
  panels. Independent tree panels require separate scale bars; equal numeric
  widths do not imply equal on-page lengths without calibration.

## Verify and hand off

Run the smallest meaningful checks, then inspect the rendered figure at its
actual output size. Confirm ID-to-endpoint matching, physical vertical
alignment, readable uncut labels, connector clearance, legends, and scale-bar
units. Inspect a second width when resize stability matters. For original-scale
figures, compare original and final tree x/y data by node ID.

Save the explicitly assembled figure rather than an isolated network panel.
Supply the script or Quarto source with requested outputs, record runtime
versions, and identify stale formats. This skill does not authorize publishing,
pushing, dependency installation, tree inference, network analysis, or
statistical testing.
