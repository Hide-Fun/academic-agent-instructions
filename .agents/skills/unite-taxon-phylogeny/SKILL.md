---
name: unite-taxon-phylogeny
description: 局所UNITE SHと照合し、菌類ITS queryの候補分類群を参照配列と系統樹で検討するときに使う。BLAST一致を確定同定にしない。
---

# UNITE Taxon Phylogeny

## Operating rules

- Resolve these inputs from the request and project; ask only for missing or ambiguous values before the dependent step:
  - query FASTA path
  - target taxon name
  - `sh_general_release_dynamic*.fasta` path
  - trusted source directory or file paths, including PDFs and supplementary files
- Reuse unchanged input decisions. Continue independent inspection while a downstream input is missing; do not start dependent inference with guessed inputs.
- Treat the BLAST screen as a recall-oriented filter, not as final taxonomic identification.
- Keep query sequences, user-provided references, UNITE SH references, and GenBank references distinguishable in metadata from the start.
- Use exactly 2 named outgroup sequences. Do not use unnamed public records as outgroups.
- If the chosen outgroup pair is not monophyletic after tree inference, stop, revise outgroup choice, and rerun. Do not silently fall back to unnamed outgroups.
- If the user provides literature, extract accession numbers from the main text, figures, and supplementary files and retrieve those accession sequences instead of relying only on SH representatives.
- Prefer fewer high-confidence references over many redundant or weakly annotated records, but do not undersample relevant ErM, EcM, or OrM comparison lineages when they are available and biologically relevant.
- Use species-forward labels for named references and outgroups. For unresolved taxa, use `Genus sp.` rather than pretending to have species-level certainty.
- When `ecology_mode` is defensible, include it directly in `display_label` as a compact suffix such as `[EcM]`, `[ErM]`, `[OrM]`, `[endophyte]`, or `[unknown]`. Do not leave ecology information only in a metadata column.
- Do not accept a plotted result until the exported PDF and SVG, plus PNG when requested, have a visible, non-clipped legend whose entries match the actual `source` categories shown in the tree.
- State clearly when the result is unresolved because support is low, references conflict, or the marker lacks resolution.
- If the current plotting script fails to show the legend correctly or drops required label information, treat that as an unfinished workflow and fix the plotting inputs or script before delivering the result.

## Required tools

- Local executables: `makeblastdb`, `blastn`, `mafft`, `trimAl`, `prank`, `iqtree3`, `Rscript`
- R packages for plotting: `ape`, `ggtree`, `ggplot2`, `treeio`, `readr`, `dplyr`, `tibble`, `svglite`
- Optional but recommended R packages for label styling: `ggbipartite`, `marquee`

## 必要時の実行契約

スクリプト実行時は[実行契約](references/execution.md)の該当工程だけを読む。スクリプトpathはSkillルートから解決し、データと出力は対象プロジェクト内に置く。

## 完了条件

依頼されたscreen・樹・図と根拠が揃い、outgroup・参照・凡例・ラベルを実出力で確認できること。[解釈と限界](references/interpretation.md)を結果の評価時に参照する。保存成功だけで完了にせず、許可済み範囲の不具合を修正する。欠けた参照や不支持を確定同定で埋めない。

## References

- Load `references/source-priority.md` when curating references.
- Load `references/metadata-schema.md` when preparing the metadata TSV for plotting.
- Load `save-publication-figure` when saving and validating the completed full or focused tree.
