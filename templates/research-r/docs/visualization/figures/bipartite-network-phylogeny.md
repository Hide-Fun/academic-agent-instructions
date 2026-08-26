# 二者ネットワークと系統樹

この文書は、`ggbipartite`と`ggtree`を組み合わせ、左右のtreeとnetworkを同じy座標へ揃える規則を扱います。
network layerは`bipartite-network.md`、tree labelとsupportは`phylogenetic-tree.md`を優先してください。

## 順序と整合性

tree tip orderをmatrixへ反映し、描画前に集合の一致を検査します。

```r
library(dplyr)
library(ggbipartite)
library(ggplot2)
library(ggtree)
library(patchwork)

figure_text_size_pt <- 8
tree_label_size_pt <- 7
figure_font_family <- "Arial"

host_order <- rev(get_tip_order(host_phylo))
symbiont_order <- rev(get_tip_order(symbiont_phylo))

interaction_matrix <- interaction_matrix_raw[
  host_order, symbiont_order, drop = FALSE
]

stopifnot(setequal(rownames(interaction_matrix), host_phylo$tip.label))
stopifnot(setequal(colnames(interaction_matrix), symbiont_phylo$tip.label))
```

final tree labelには`geom_tipmarquee()`と`geom_nodemarquee()`を使います。
右側のtreeは`scale_x_reverse()`に合わせてtip labelの`hjust`、node labelの`nudge_x`、scale barの位置を反転します。
node labelのnudgeはtreeのx範囲に対する比率で決め、左右で同じ相対量にします。

## Abundance版

box座標を先に作り、treeと接続線をその座標へ合わせます。

```r
gap_abundance <- sum(interaction_matrix) / 12

bn_coords <- construct_bn_coordination(
  .mat = interaction_matrix,
  .row = "host",
  .column = "symbiont",
  .metadata_row = metadata_row,
  .metadata_column = metadata_column,
  .gap = gap_abundance
)

p_network <- p_network +
  theme_void(
    base_size = figure_text_size_pt,
    base_family = figure_font_family
  )

t_host <- adjust_tree(
  .phylo = host_phylo,
  .box = bn_coords$row_box,
  .tree_position = "left"
) +
  geom_tipmarquee(
    aes(label = label),
    hjust = 0,
    family = figure_font_family,
    size = tree_label_size_pt,
    size.unit = "pt"
  )

t_symbiont <- adjust_tree(
  .phylo = symbiont_phylo,
  .box = bn_coords$column_box,
  .tree_position = "right"
) +
  geom_tipmarquee(
    aes(label = label),
    hjust = 1,
    family = figure_font_family,
    size = tree_label_size_pt,
    size.unit = "pt"
  )
```

`figure_font_family`は共通themeと同じ利用可能なフォントへ置き換えます。
左右のtree labelは同じfontとpt値、`size.unit = "pt"`を使い、network panelのtheme文字との大小関係を固定します。

treeとboxの接続線は`ggbipartite::create_link()`で作り、細い補助線として描きます。
network、box、linkには同じ`gap_abundance`を使ってください。

```r
link_host <- create_link(
  box = bn_coords$row_box,
  ggtree = t_host,
  side = "row",
  x = 1,
  xend = 0
)
```

## Binary版

binary版では、各treeのtip y座標をinteractionと両側のnode pointへ直接渡します。

```r
host_tip_positions <- ggtree(host_phylo)$data |>
  filter(.data$isTip) |>
  transmute(label = as.character(label), y = as.numeric(y))

p_binary <- ggplot(binary_df) +
  geom_bipnet_interaction(
    interaction_type = "binary",
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions
  ) +
  geom_bipnet_point(
    type = "row",
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions
  ) +
  geom_bipnet_point(
    type = "column",
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions
  )
```

片方のlayerだけにtip positionを渡すと、線とnodeがずれるため避けてください。

## 共通y軸とレイアウト

全panelのy範囲を`get_yrange()`で集め、同一の`scale_y_continuous()`を追加します。

```r
ylim_all <- range(
  c(
    get_yrange(t_host),
    get_yrange(p_network),
    get_yrange(t_symbiont)
  ),
  na.rm = TRUE
)

scale_y_all <- scale_y_continuous(
  limits = ylim_all,
  expand = expansion(mult = 0)
)
```

tree、link、network、link、treeを`plot_layout()`で横一列に置き、`widths`を明示します。
binary版はtree、network、treeの3panel構成にします。

## Node signal

clade単位の値を重ねる場合は、`node`を持つtableを`%<+%`でtreeへ結合し、`ggtree::geom_nodepoint()`で描きます。
左右のtreeで色scaleとsize scaleを共有し、凡例は片側だけに残してください。
相関などゼロに意味がある量では、ゼロを中心とするdiverging scaleを使います。

## 確認項目

- matrixのrow、columnとtree tipが一致しているか。
- tree tip orderをmatrixとfactor levelsへ反映したか。
- abundance版で`construct_bn_coordination()`、`adjust_tree()`、`create_link()`を使ったか。
- abundance版のnetwork、box、linkが同じ`gap`を使うか。
- binary版の全interactionとnode layerへ同じtip positionを渡したか。
- 右treeの反転、label位置、scale barが対応しているか。
- 左右のtree labelで同じfont、pt値、`size.unit = "pt"`を使うか。
- 全panelへ同じy scaleを追加し、patchworkの幅を明示したか。
- signal overlayのscaleを左右で共有したか。
- PDFとSVGでtip、node、linkの接続、label欠け、凡例、panel幅を確認したか。
