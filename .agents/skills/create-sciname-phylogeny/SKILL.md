---
name: create-sciname-phylogeny
description: 推定済みNewick・IQ-TREE・apeの樹を、学名ラベルと支持値を保った編集可能な論文図へ描くときに使う。系統推定は含まない。
---

# Create Scientific-Name Phylogeny

## Overview

Use this skill to turn an already inferred phylogeny into a readable figure. Do not infer evolutionary relationships from scientific names alone; ask for sequence/alignment/model context or use a separate phylogeny-inference workflow if the user has not provided a tree.

## Quick Start

For a standard Newick or IQ-TREE `.treefile`, first save the exact script used for rendering into the project, then run that project-local script and visually inspect the rendered output:

```bash
mkdir -p scripts
skill_script=/path/to/create-sciname-phylogeny/scripts/render_sciname_phylogeny.R
project_script=scripts/render_sciname_phylogeny.R
if [ ! -e "$project_script" ] || cmp -s "$skill_script" "$project_script"; then
  cp "$skill_script" "$project_script"
  run_script="$project_script"
else
  run_script="scripts/render_sciname_phylogeny.codex-$(date +%Y%m%d-%H%M%S).R"
  cp "$skill_script" "$run_script"
fi
Rscript "$run_script" \
  --tree path/to/tree.treefile \
  --out path/to/tree \
  --sh-cutoff 80 \
  --boot-cutoff 95
```

By default the script writes both `path/to/tree.pdf` and `path/to/tree.svg`. Add `--align TRUE` only when aligned tip labels and guide lines are specifically requested. Add `--outgroup "Tip_label"` only when the outgroup is biologically justified. Add `--reverse TRUE` for a right-side cophylogeny panel whose labels extend to the left.

## Workflow

1. Confirm the input represents a real inferred tree: Newick, `.treefile`, or an in-memory `ape::phylo`. If only taxon names are provided, state that this is not enough for a defensible phylogeny.
2. Save the rendering script used for the run into the project before execution. Resolve the bundled script as `scripts/render_sciname_phylogeny.R` relative to this skill directory, create project `scripts/` if needed, and save an exact copy there. If `scripts/render_sciname_phylogeny.R` already exists and is identical, reuse it. If it exists and differs, do not overwrite it silently; save the bundled script under a distinct timestamped project-local name such as `scripts/render_sciname_phylogeny.codex-YYYYMMDD-HHMMSS.R` and run that exact saved copy. Report which project-local script was used.
3. Check rooting assumptions before changing the tree. Treat rerooting and outgroup choice as biological/model assumptions, not cosmetic layout choices.
4. Normalize tip labels before plotting: treat case-insensitive ORM tokens surrounded by one or more underscores (including `__OrM__`) as `(ORM)`. Preserve the exact input in the automatically saved `.labels.csv`; terminal accession version removal remains controlled by the existing option.
5. Use `ggbipartite::style_sciname()` for ordinary scientific names, including explicit subspecies ranks. Use `style_tree_label()` only for mixed mycobiont labels; `--last-taxon-rank` applies to that branch, not ordinary binomials. Do not infer an unstated rank.
6. Format node support with fixed thresholds, usually `format_node_support(sh_alrt_cutoff = 80, boot_cutoff = 95)`, so figures remain comparable.
7. Draw tips with `geom_tipmarquee()` for Markdown italics. The bundled renderer places numeric supports in free rectangles avoiding branches, tips and previously placed supports, with thin grey leaders to their original nodes. The `.supports.csv` records node identity and both positions. Tip alignment remains opt-in.
8. Leave the label-side expansion unspecified for automatic physical-width fitting. The renderer measures text for the selected font, size and figure width; it does not rescale individual branches. Explicit expansion is checked against this estimate. Very wide labels or unplaceable supports stop with a request to increase dimensions, instead of reporting a successful clipped export. Font metrics are an estimate: visual verification of both formats remains required.
9. Add a lower scale bar with `ggtree::geom_treescale()`. Set its width to a rounded value close to one tenth of the tree body's horizontal branch-length span; the script's `--treescale-width auto` does this with one significant digit.
10. Load `save-publication-figure` before export and follow the target project's output contract. Open every rendered format and visually inspect it; do not treat a successful `Rscript` or save call as sufficient validation.
11. If any tip label is clipped or too close to the edge, increase figure width or explicitly increase the label-side expansion (`--right-expand` normally, `--left-expand` when reversed), then inspect both formats again. Prefer the automatic fit over a broad fixed safety margin.
12. Check the lower scale bar position against the tree body. If it overlaps branches, labels, or the plot edge, adjust `--treescale-y`, `--treescale-x`, output height, or label expansion, then rerender and inspect again.
13. Verify the final image: all tip labels are fully visible, the scale bar is readable and unobtrusive, node supports are interpretable, italics rendered, optional alignment lines are not visually dominant, and root orientation is documented.

## Script

Use the project-local saved script for repeatable rendering. The bundled script lives at `scripts/render_sciname_phylogeny.R` inside this skill directory, but each run must save the exact script used into the current project before execution. The script reads a tree file, optionally roots it by outgroup, styles tip and node labels, and writes PDF plus SVG by default. Use `--formats` to request other formats.

When the current project has `scripts/figure-output.R` with `save_paper_figure()`, the bundled script automatically uses it for a requested PDF/SVG pair and converts the existing inch-based `--width` and `--height` values to millimetres without changing physical size. Additional requested formats use an explicit fallback device. When no project helper is present, PDF uses `grDevices::cairo_pdf` and SVG uses `svglite::svglite`; dimensions, background, completed plot object, and device remain explicit. If a project helper has another contract, adapt the project-local script rather than bypassing it.

Common options:

- `--tree`: input Newick or `.treefile`.
- `--out`: output stem or path; the extension is replaced by `--formats`.
- `--formats pdf,svg`: comma-separated output formats. Default is `pdf,svg`.
- `--outgroup`: optional exact tip label to use with `ape::root()`.
- `--reverse TRUE`: reverse the x axis for a right-side panel.
- `--align TRUE`: opt in to aligned tip labels with dotted guide lines. Default is `FALSE`.
- `--last-taxon-rank genus`: help parse labels such as `mycobiont_of_..._Psathyrella`.
- `--sh-cutoff 80 --boot-cutoff 95`: support display thresholds.
- `--missing-mark -`: replacement mark when one support component fails its threshold.
- `--drop-accession-version TRUE`: remove terminal accession version suffixes such as `.1`.
- `--right-expand NUMBER`: override automatic label-side fitting for normal trees; too-small values fail before figure export.
- `--left-expand NUMBER`: equivalent label-side override for reversed trees. The root-side default remains 0.15.
- `--label-preview PATH`: override the default `output_stem.labels.csv`. Numeric support placement is also saved as `output_stem.supports.csv`.
- `--treescale TRUE`: add a lower `geom_treescale()` bar.
- `--treescale-width auto`: use a rounded value close to one tenth of the tree horizontal span.
- `--treescale-y 0`: move the scale bar vertically when it overlaps the tree body or plot edge.

## Reference

Read `references/ggbipartite-sciname-tree.md` when adapting code by hand, debugging label parsing, tuning support thresholds, preventing label clipping, or building reversed cophylogeny panels.

## Critical Checks

- Do not present a label-styled tree as newly inferred phylogenetic evidence; this workflow is visualization and annotation.
- Save the exact rendering script used for the run inside the project before running it, and report the project-local path in the final answer.
- Always perform a visual check of the exported figure before reporting completion; tip-label clipping is a common failure mode.
- Do not leave x-axis whitespace simply as a safety buffer. Distinguish true plot expansion from branch-length geometry: expansion should be just enough to show labels, while long branches should only be altered when the user explicitly accepts a non-branch-length layout or another biologically justified transformation.
- Always inspect the lower `geom_treescale()` bar; its default position may need adjustment after label expansion, reversing, or changes in figure height.
- Use ordinary `geom_tiplab()` and node-number labels only for diagnostic views. Name saved diagnostics explicitly, and keep the final marquee-rendered figure separate.
- Record a node and position when rooting by node. Preserve bold OTU and focal-label markup, and define text-size units explicitly when adapting the script by hand; the reference contains the retained patterns from the former research-r tree guide.
- Do not reroot without an explicit outgroup or node rationale.
- Be cautious with support labels after rerooting because node order and interpretation can change.
- Verify whether one-value support labels should be interpreted as UFBoot or SH-aLRT before applying thresholds.
- Keep raw labels available in a preview table or sidecar file so styling errors remain auditable.
- Export PDF and SVG unless the user requests otherwise. Use the project helper when available; otherwise use `cairo_pdf` for PDF and `svglite` for SVG, not an implicit device guess.
