---
name: visualize-cophylo
description: "Create or refine phylogenetic-tree and bipartite-network figures in R with ggbipartite and ggtree, including abundance or binary links, original branch-length scales, tip labels, node annotations, and publication exports. Use for cophylogeny/network visualization, not tree inference or statistical testing."
---

# Visualize Cophylo

Turn an interaction matrix or long table, optional phylogenetic trees, and
optional node metadata into a reproducible, editable figure. Preserve the
meaning of weights, identifiers, branch lengths, and annotations while fixing
the layout. A request to inspect a figure remains read-only unless a change is
also requested.

## Select the coordinate route

Read only the reference for the route needed by the task:

- For abundance or ordinary binary figures, start with one
  `layout_bipartite()` result and editable `plot_bipartite()` components.
  Read [shared-layout.md](references/shared-layout.md).
- When original branch-length units are required, use the original `ggtree()`
  coordinates with raw binary layers and explicit tip positions.
  Read [original-scale-binary.md](references/original-scale-binary.md).
  The shared layout rescales tree x coordinates; adding a scale bar to it does
  not restore the input units. If original units and abundance are both
  required, explain that the bundled branch-preserving recipe covers binary
  only, and agree on a separately validated composition. Do not silently
  convert abundance to binary.
- For scientific names, support labels, existing node-level results, or file
  output, read [annotation-and-export.md](references/annotation-and-export.md).

The references are adapted from *ggbipartiteで作る見た目を整えた系統樹×二者ネットワーク図*
in `Hide-Fun/viz_cophylo`, source commit
`05da6ae45d4c878d450d80148d3553dc8f6189cd`
(`ggbipartite-publishable-ja.qmd`). The recipes were tested with
ggbipartite 0.10.0, ggplot2 4.0.3, and ggtree 4.1.2. They are a compatibility
baseline, not a command to install or downgrade those versions. Check the
installed exports, arguments, and layer data before adapting a different API.
When available, consult the current project's package source and help first.

## Establish the inputs

- Resolve the actual files, row and column entities, weight column, tree side,
  metadata keys, and requested outputs. Ask only about unresolved choices that
  would change the scientific meaning or select among ambiguous inputs.
- Explicitly choose abundance versus presence/absence. Missing data are not
  automatically absence. Do not silently aggregate duplicate cells, normalize
  counts, log-transform weights, rename taxa, or prune trees.
- Require finite nonnegative weights, unique nonblank IDs, and a positive total.
  Report zero-total row/column IDs and stop before plotting them: v0.10.0's
  shared API rejects zero-total nodes. They are only virtual placeholders in
  this workflow, not observed interactions. Do not invent small positive
  weights; obtain an explicit filtering policy before removing them.
- Check tree/data ID equality or obtain an explicit drop/prune policy. Use IDs
  rather than row numbers when joining metadata and verify required coverage.
  Keep display labels separate from identifiers.
- For a matrix and optional trees, reuse `validate_cophylo_matrix()` in
  [scripts/cophylo_helpers.R](scripts/cophylo_helpers.R). It rejects zero totals
  and validates IDs without changing data. It is intentionally not a general
  importer. For long data, check duplicate row/column pairs and the absent-cell
  policy before using the package's documented long-input API.

## Preserve visual invariants

- In the shared route, use `layout =` consistently and map metadata to ordinary
  prefixed columns such as `row_group`. In the raw route, use the raw metadata
  keys and `after_stat()`. Never combine `layout =` with `tip_positions_*`.
- A shared y range alone is insufficient: panels also need the same y
  expansion, physical drawing height, and top/bottom margins. Do not reintroduce
  `coord_fixed()` into just the network panel of a tree composition.
- Measure text using the same renderer, font, and size as the final labels.
  Reuse `measure_cophylo_labels_mm()` from the helper script. Reserve that width
  on the tree's inward margin and configure the remaining gap in millimetres.
  Three millimetres is a starting value from the document, not a universal rule.
- Do not use a final `& theme(plot.margin = ...)` that overwrites the individual
  panels' margins. Do not shrink a plot's scale limits to remove unwanted stat
  geometry; inspect the layers and use a coordinate zoom when appropriate.
- Keep original units distinct from equal physical scales across two panels.
  Independent tree panels need separate scale bars; comparing the same on-page
  length between trees requires additional calibration.

## Verify and hand off

Run the smallest meaningful check for the requested change, then inspect the
rendered figure at the actual output size. For layout changes, check at a
second width if resizing is part of the task. Confirm ID-to-endpoint matching,
physical vertical alignment, readable uncut labels, non-overlapping connectors,
and scale-bar units. For branch-preserving figures, compare original and final
tree x/y data by node ID. Do not call a result verified after syntax checks only.

Save the composed figure, not only the network panel. Supply the script or
Quarto source alongside requested outputs, record runtime versions, and report
any stale output formats. Follow project Git rules; this skill does not grant
permission to publish, push, install dependencies, or rerun statistical tests.
