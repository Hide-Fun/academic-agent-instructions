# Bundled tree renderer

Read when invoking or adapting `scripts/render_sciname_phylogeny.R`; paths are relative to the skill directory unless marked as project paths.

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
- `--right-expand NUMBER`: override automatic physical-width fitting for normal trees; values smaller than the estimated requirement fail before export.
- `--left-expand NUMBER`: equivalent label-side override for reversed panels. The root-side default is 0.15.
- `--label-preview PATH`: override the default `output_stem.labels.csv`; numeric support placement is saved as `output_stem.supports.csv`.
- `--treescale TRUE`: add a lower `geom_treescale()` bar.
- `--treescale-width auto`: use a rounded value close to one tenth of the tree horizontal span.
- `--treescale-y 0`: move the scale bar vertically when it overlaps the tree body or plot edge.

The renderer measures labels for the selected font, size and figure width without rescaling branches. Numeric supports occupy free rectangles with leaders to their nodes. Very wide labels or unplaceable supports require larger dimensions. Font metrics are estimates; visually verify both formats after rendering.
