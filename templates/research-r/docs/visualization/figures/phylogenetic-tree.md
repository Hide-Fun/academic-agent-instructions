# 系統樹

この文書は、`ggtree`と`ggbipartite`による系統樹図に固有の規則を扱います。
学名ラベルの基本例は<https://hide-fun.github.io/viz_cophylo/ggbipartite-sciname-tree-ja.html>を参照してください。

## 構成

tree object、表示用tip label、node support、root、scale barを別々に処理します。

- treeは`treeio::read.iqtree()`または`ape::read.tree()`で読む。
- 学名は`style_tree_label()`または`style_sciname()`でmarkupへ変換する。
- node supportは`format_node_support()`で閾値と欠測表示を固定する。
- 最終図のtipとnodeは`geom_tipmarquee()`と`geom_nodemarquee()`で描く。
- branch lengthを持つ最終図には`geom_treescale()`を入れる。

`geom_tiplab()`と`geom_nodelab()`は、node番号や配置を確認する診断図に限定します。

## Tip label

FASTA labelやaccessionをそのまま表示せず、変換規則を`case_when()`またはnamed replacementへ残します。

- underscore、hyphen、`mycobiont_of_...`を含むlabelは`style_tree_label()`で整形する。
- 単純な学名文字列は`style_sciname()`で整形する。
- `cf.`、`aff.`、`nr.`、`subsp.`、`var.`、交雑表記を含む学名もitalic化する。
- focal OTUを`**OTU...**`、対応する学名を`***Genus species***`で表す。
- `_ORM_`など系統推定時に変換された表記は、label helperの前で正規化する。
- accession versionを除く場合は、削除をコードへ明示する。

```r
library(ape)
library(dplyr)
library(ggbipartite)
library(ggplot2)
library(ggtree)
library(phytools)
library(stringr)
library(tibble)

figure_text_size_pt <- 9
tip_label_size_pt <- 8
node_label_size_pt <- 7
scale_label_size_pt <- 7
pt_per_mm <- 72.27 / 25.4

format_otu_tree_label <- function(x, last_taxon_rank = "genus") {
  label <- style_tree_label(
    x,
    last_taxon_rank = last_taxon_rank
  )
  label <- gsub("[*]([^*]+)[*]", "***\\\\1***", label)
  gsub("([Oo][Tt][Uu][[:alnum:]_-]*)", "**\\\\1**", label, perl = TRUE)
}

tree_for_plot <- tree |>
  as_tibble() |>
  mutate(
    label = str_replace_all(label, "_ORM_", "_(ORM)_"),
    label = case_when(
      str_detect(label, "OTU|otu") ~
        format_otu_tree_label(label),
      str_detect(label, "mycobiont") ~
        style_tree_label(label, last_taxon_rank = "genus"),
      .default = style_sciname(label)
    )
  ) |>
  as.phylo()
```

数値だけのnode labelを学名helperへ渡さないよう、tip labelとsupport valueを分岐します。

## Root

rerootではnode numberとroot positionをコードへ残します。
nodeを選ぶ前に診断図で番号を確認し、保存する場合は`diagnostic`または`node_check`をファイル名へ含めます。

```r
tree_rooted <- reroot(
  as.phylo(tree_for_plot),
  node.number = root_node,
  position = root_position
)
```

## Node support

IQ-TREEの`SH-aLRT/UFBoot`では両方のcutoffを、単一値では`single_value = "ufboot"`または`"sh_alrt"`を明示します。

```r
tree_for_plot$node.label <- format_node_support(
  tree_for_plot$node.label,
  sh_alrt_cutoff = 80,
  boot_cutoff = 95,
  missing_mark = "-",
  single_value = "ufboot",
  keep_na = TRUE,
  sig_digits = 3
)
```

閾値未満を空文字へ変換する場合は、低支持値と欠測をコード上で区別します。
cutoffと表示記号の意味を図中またはキャプションで説明してください。

## Marquee labelと余白

```r
p <- ggtree(tree_rooted) +
  geom_tipmarquee(
    aes(label = label),
    align = TRUE,
    hjust = 0,
    linetype = "dotted",
    linesize = 0.35,
    size = tip_label_size_pt,
    size.unit = "pt"
  ) +
  geom_nodemarquee(
    aes(label = label),
    node = "internal",
    hjust = 1,
    size = node_label_size_pt,
    size.unit = "pt"
  ) +
  geom_treescale(
    width = 0.1,
    fontsize = scale_label_size_pt / pt_per_mm
  ) +
  coord_cartesian(clip = "off") +
  scale_x_continuous(
    expand = expansion(mult = c(0.02, 0.90))
  )
```

tip、node、scale barの文字サイズはptで定義します。
`geom_treescale()`の`fontsize`はmmなので、ptから明示的に変換します。
`align = TRUE`では補助線のlinetypeとlinesizeを指定し、枝より目立たせません。
`align = FALSE`では各labelを枝先へ置きます。
labelの見切れは、`plot.margin`だけでなく`scale_x_continuous()`の`expand`で調整します。

左右反転するtreeでは、`scale_x_reverse()`、tip labelの`hjust`、node labelのnudge、余白を同時に反転してください。

```r
p_reversed <- p +
  scale_x_reverse(
    expand = expansion(mult = c(0.70, 0.02))
  )
```

scale barの位置とwidthはbranch lengthに対応させ、図ごとに暗黙に変えません。

## 確認項目

- 最終図のtipとnodeをmarquee系geomで描いたか。
- 学名、OTU、accessionの変換をコードから追跡できるか。
- supportの形式、cutoff、欠測記号を明示したか。
- root nodeとpositionを明示し、診断図と最終図を分けたか。
- scale barの位置とwidthがbranch lengthに対応するか。
- tip、node、scale barの文字サイズをpt基準で追跡できるか。
- 反転図でscale、label位置、余白が対応しているか。
- PDFとSVGでitalic、bold、support、scale bar、label欠けを確認したか。
