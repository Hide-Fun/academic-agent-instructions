---
name: create-sciname-phylogeny
description: 推定済みNewick・IQ-TREE・apeの樹を、学名ラベルと支持値を保った編集可能な論文図へ描くときに使う。系統推定は含まない。
---

# Create Scientific-Name Phylogeny

Create a readable, editable figure from an inferred Newick, IQ-TREE `.treefile` or `ape::phylo` tree. Scientific names alone cannot establish a phylogeny; resolve missing inference inputs before drawing a tree as evidence.

## Select the rendering route

- For the bundled renderer, read [usage and options](references/renderer-usage.md). Save the exact script in the target project before execution; reuse an identical copy, or use a distinct filename if the existing script differs. Report the script actually run.
- For hand-written plotting code, label parsing, support formatting or reversed cophylogeny panels, read [tree styling](references/ggbipartite-sciname-tree.md).
- For export, use `save-publication-figure` and the target project's output contract. The bundled renderer uses `save_paper_figure()` when available for PDF/SVG; adapt the saved project script for a different helper contract.

## Preserve scientific meaning

- Reroot only with an explicit biological outgroup or node rationale; record the node and position when applicable. Recheck support interpretation after rerooting. Do not alter branch lengths to fix whitespace unless an alternative layout or transformation is explicitly accepted.
- Verify whether a single support value means UFBoot or SH-aLRT before choosing thresholds. Keep display thresholds comparable; the bundled defaults are SH-aLRT 80 and bootstrap 95.
- Keep a raw-to-styled label preview. Normalize case-insensitive ORM tokens surrounded by underscores, including `__OrM__`, to `(ORM)`; remove terminal accession versions only as a display choice.
- Use `style_tree_label()` for mixed labels or `style_sciname()` for pure names including explicit subspecies ranks; do not infer unstated ranks. Render labels with `geom_tipmarquee()` and `geom_nodemarquee()` for final italic rendering. Preserve bold OTU/focal markup and explicit text-size units. Ordinary tip/node-number labels are diagnostic views and must be named separately.
- Keep tip labels unaligned unless alignment and guide lines are requested. The bundled renderer automatically fits label-side expansion to physical text width and places numeric supports away from branches and labels with thin leaders. Keep `.labels.csv` and `.supports.csv` for input-label and node-position correspondence. Increase dimensions when fitting fails, then inspect the actual render. Distinguish plot expansion from genuine branch-length geometry.
- Add a readable lower tree scale bar. The bundled automatic width rounds to about one tenth of the horizontal tree span; tune its position if it overlaps branches, labels or the edge.

## Completion

Deliver the reproducible script and PDF/SVG unless another output is requested. Use the project helper; otherwise make dimensions, completed object, background and device explicit (`cairo_pdf` and `svglite` for the default pair).

Inspect every exported format at its output size. Check labels, italics, support interpretation, root orientation and the scale bar. Repair clipping, excessive expansion, overlap or dominant guide lines, then rerender affected outputs. Finish when those checks pass; a successful save alone is insufficient, and a styled tree is not newly inferred evidence.
