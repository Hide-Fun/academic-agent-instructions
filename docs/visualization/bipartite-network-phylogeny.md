# 二者ネットワーク＋系統樹

この文書は、`ggbipartite` と `ggtree` を組み合わせた二者ネットワーク＋系統樹図の作成ルールです。左右の tree panel、network panel、link panel、y 軸範囲の統一、node support、phylosignal overlay、保存時の確認を扱います。

`ggbipartite` の publishable figure 例は、<https://hide-fun.github.io/viz_cophylo/ggbipartite-publishable-ja.html> を基本形として参照します。network 単体の作成ルールは `docs/visualization/bipartite-network.md`、系統樹 label の詳細は `docs/visualization/phylogenetic-tree.md` を確認してください。

## 基本構成

二者ネットワーク＋系統樹では、network の row / column と tree の tip を同じ y 座標体系に揃えます。

- tree tip order は `ggbipartite::get_tip_order()` で取り出す
- interaction matrix は tree tip order に合わせて並べ替える
- abundance 版では `ggbipartite::construct_bn_coordination()` で box 座標を作る
- tree panel は `ggbipartite::adjust_tree()` で box へ揃える
- tree と network の接続線は `ggbipartite::create_link()` で作る
- binary 版では `tip_positions_row` / `tip_positions_column` へ `ggtree()` 由来の tip y 座標を渡す
- 全 panel の y 軸は `ggbipartite::get_yrange()` で範囲を集め、同じ `scale_y_continuous()` を追加する
- final tree label は `ggbipartite::geom_tipmarquee()` / `ggbipartite::geom_nodemarquee()` で描く

right tree は `scale_x_reverse()` を使うため、tip label の `hjust`、node label の `nudge_x`、scale bar の `x` を反転後の向きに合わせます。

## Order And Matrix

tree と matrix の並び順は最初に固定します。

```r
host_order <- ggbipartite::get_tip_order(host_phylo) |>
  rev()

symbiont_order <- ggbipartite::get_tip_order(symbiont_phylo) |>
  rev()

interaction_matrix <- interaction_matrix_raw[
  host_order,
  symbiont_order,
  drop = FALSE
]

interaction_df <- ggbipartite::to_longer(
  interaction_matrix,
  .rowname = "row"
) |>
  dplyr::rename(count = interaction) |>
  dplyr::mutate(
    row = factor(.data$row, levels = rownames(interaction_matrix)),
    column = factor(.data$column, levels = colnames(interaction_matrix))
  )
```

matrix に含まれる row / column が tree tip と一致していることを、描画前に確認します。

```r
stopifnot(setequal(rownames(interaction_matrix), host_phylo$tip.label))
stopifnot(setequal(colnames(interaction_matrix), symbiont_phylo$tip.label))
```

## Abundance With Trees

abundance 版では、network の box 座標を先に作り、左右の tree をその box に合わせます。

```r
gap_abundance <- sum(interaction_matrix) / 12

bn_coords <- ggbipartite::construct_bn_coordination(
  .mat = interaction_matrix,
  .row = "host",
  .column = "symbiont",
  .metadata_row = metadata_row,
  .metadata_column = metadata_column,
  .gap = gap_abundance
)

t_host_base <- ggbipartite::adjust_tree(
  .phylo = host_phylo,
  .box = bn_coords$row_box,
  .adjust = 1,
  .tree_position = "left"
)

t_symbiont_base <- ggbipartite::adjust_tree(
  .phylo = symbiont_phylo,
  .box = bn_coords$column_box,
  .adjust = 1,
  .tree_position = "right"
)
```

tree label は marquee 系 geom で描きます。node label の `nudge_x` は tree の x 範囲に対する比率で指定します。

```r
label_family <- "Arial"
tip_text_size <- 3.5
node_text_size <- 3

x_span_host <- diff(range(t_host_base$data$x, na.rm = TRUE))
x_span_symbiont <- diff(range(t_symbiont_base$data$x, na.rm = TRUE))

t_host <- t_host_base +
  ggbipartite::geom_tipmarquee(
    align = TRUE,
    hjust = 0,
    linetype = "dotted",
    linesize = 0.35,
    family = label_family,
    size = tip_text_size
  ) +
  ggbipartite::geom_nodemarquee(
    ggplot2::aes(label = label),
    node = "internal",
    nudge_x = x_span_host * 0.05,
    hjust = 0.5,
    family = label_family,
    size = node_text_size
  ) +
  ggplot2::coord_cartesian(clip = "off")

t_symbiont <- t_symbiont_base +
  ggbipartite::geom_tipmarquee(
    align = TRUE,
    hjust = 1,
    linetype = "dotted",
    linesize = 0.35,
    family = label_family,
    size = tip_text_size
  ) +
  ggbipartite::geom_nodemarquee(
    ggplot2::aes(label = label),
    node = "internal",
    nudge_x = -x_span_symbiont * 0.05,
    hjust = 0.5,
    family = label_family,
    size = node_text_size,
    colour = "grey20"
  ) +
  ggplot2::coord_cartesian(clip = "off")
```

link panel は `create_link()` の出力を `geom_segment()` で描きます。link は補助情報なので、dotted line と細い linewidth にします。

```r
link_host <- ggbipartite::create_link(
  box = bn_coords$row_box,
  ggtree = t_host,
  side = "row",
  x = 1,
  xend = 0
)

link_symbiont <- ggbipartite::create_link(
  box = bn_coords$column_box,
  ggtree = t_symbiont,
  side = "column",
  x = 0,
  xend = 1
)

p_link_host <- ggplot2::ggplot(link_host) +
  ggplot2::geom_segment(
    ggplot2::aes(x = x, y = y1, xend = xend, yend = y2, group = row),
    linetype = "dotted",
    linewidth = 0.35,
    colour = "grey45"
  ) +
  ggplot2::geom_point(ggplot2::aes(x = x, y = y1), size = 0.7, colour = "grey30") +
  ggplot2::geom_point(ggplot2::aes(x = xend, y = y2), size = 0.7, colour = "grey30") +
  ggplot2::theme_void()
```

network panel は `docs/visualization/bipartite-network.md` の abundance 版と同じ構成にし、`gap_abundance` を共有します。

## Binary With Trees

binary 版では、tree の tip y 座標を network layer に直接渡し、系統的な spacing を保ちます。

```r
binary_matrix <- (interaction_matrix > 0) * 1L

binary_df <- ggbipartite::to_longer(
  binary_matrix,
  .rowname = "row"
) |>
  dplyr::rename(count = interaction) |>
  dplyr::mutate(
    row = factor(.data$row, levels = rownames(binary_matrix)),
    column = factor(.data$column, levels = colnames(binary_matrix))
  )

host_tip_positions <- ggtree::ggtree(host_phylo)$data |>
  dplyr::filter(!is.na(.data$isTip) & .data$isTip) |>
  dplyr::transmute(
    label = as.character(.data$label),
    y = as.numeric(.data$y)
  ) |>
  dplyr::group_by(.data$label) |>
  dplyr::summarise(y = mean(.data$y), .groups = "drop")

symbiont_tip_positions <- ggtree::ggtree(symbiont_phylo)$data |>
  dplyr::filter(!is.na(.data$isTip) & .data$isTip) |>
  dplyr::transmute(
    label = as.character(.data$label),
    y = as.numeric(.data$y)
  ) |>
  dplyr::group_by(.data$label) |>
  dplyr::summarise(y = mean(.data$y), .groups = "drop")
```

binary network では、interaction と node point の両方へ同じ tip position を渡します。

```r
p_binary <- ggplot2::ggplot(
  binary_df,
  ggplot2::aes(row = row, column = column, count = count)
) +
  ggbipartite::geom_bipnet_interaction(
    ggplot2::aes(colour = ggplot2::after_stat(host_lineage)),
    interaction_type = "binary",
    row_nm = "host",
    metadata_row = metadata_row,
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions,
    linewidth = 0.5,
    alpha = 0.8,
    show.legend = FALSE
  ) +
  ggbipartite::geom_bipnet_point(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    type = "row",
    row_nm = "host",
    metadata_row = metadata_row,
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions,
    colour = "white",
    stroke = 0.2,
    size = 2.8
  ) +
  ggbipartite::geom_bipnet_point(
    type = "column",
    tip_positions_row = host_tip_positions,
    tip_positions_column = symbiont_tip_positions,
    fill = "#59A14F",
    colour = "white",
    stroke = 0.2,
    size = 2.8
  ) +
  ggplot2::theme_void(base_family = label_family)
```

right tree は反転し、tip label は左側へ出るようにします。

```r
t_symbiont_binary_base <- ggtree::ggtree(symbiont_phylo)

x_span_symbiont_binary <- diff(
  range(t_symbiont_binary_base$data$x, na.rm = TRUE)
)

t_symbiont_binary <- t_symbiont_binary_base +
  ggbipartite::geom_tipmarquee(
    align = TRUE,
    hjust = 1,
    linetype = "dotted",
    linesize = 0.35,
    family = label_family,
    size = tip_text_size
  ) +
  ggbipartite::geom_nodemarquee(
    ggplot2::aes(label = label),
    node = "internal",
    nudge_x = -x_span_symbiont_binary * 0.05,
    hjust = 0.5,
    family = label_family,
    size = node_text_size,
    colour = "grey20"
  ) +
  ggtree::geom_treescale(
    x = -0.4,
    y = 0.1,
    width = 0.2,
    fontsize = tip_text_size,
    family = label_family
  ) +
  ggplot2::coord_cartesian(clip = "off") +
  ggplot2::scale_x_reverse()
```

## Shared Y Scale And Layout

全 panel に同じ y scale を追加します。`expand = expansion(mult = 0)` を使い、network と tree の上下端を揃えます。

```r
ylim_all <- range(
  c(
    ggbipartite::get_yrange(t_host),
    ggbipartite::get_yrange(t_symbiont),
    ggbipartite::get_yrange(p_network)
  ),
  na.rm = TRUE
)

scale_y_all <- ggplot2::scale_y_continuous(
  limits = ylim_all,
  expand = ggplot2::expansion(mult = 0)
)

t_host <- t_host + scale_y_all
t_symbiont <- t_symbiont + scale_y_all
p_network <- p_network + scale_y_all
```

panel は `patchwork::plot_layout()` で横一列に配置します。link panel を入れる abundance 版では、tree、link、network、link、tree、legend の幅を明示します。

```r
t_host +
  p_link_host +
  p_network +
  p_link_symbiont +
  t_symbiont +
  legend +
  patchwork::plot_layout(
    nrow = 1,
    widths = c(1, 0.28, 1.15, 0.28, 1, 0.2)
  )
```

binary 版では、tree、network、tree の 3 panel 構成にします。

```r
t_host_binary +
  p_binary +
  t_symbiont_binary +
  patchwork::plot_layout(nrow = 1, widths = c(1, 1.2, 1))
```

## Node Signal Overlay

clade 単位の検定結果を tree に重ねる場合は、検定結果 table に `node` と描画する値を持たせ、`%<+%` で tree へ結合してから `ggtree::geom_nodepoint()` を使います。

```r
cor_limits <- range(
  c(host_signal$mantel_cor, symbiont_signal$mantel_cor),
  na.rm = TRUE
)

if (diff(cor_limits) == 0) {
  cor_limits <- cor_limits + c(-1e-6, 1e-6)
}

common_signal_scale <- list(
  ggplot2::scale_color_gradient2(
    name = NULL,
    low = "#0568b3",
    mid = "#F7F7F7",
    high = "#d60205",
    midpoint = 0,
    limits = c(-1, 1),
    breaks = c(-1, -0.5, 0, 0.5, 1)
  ),
  ggplot2::scale_size(
    name = "Pearson's correlation",
    range = c(1, 5),
    limits = cor_limits
  )
)

t_host_signal <- t_host_binary %<+%
  host_signal +
  ggtree::geom_nodepoint(
    ggplot2::aes(size = mantel_cor, colour = mantel_cor)
  ) +
  common_signal_scale +
  ggplot2::theme(
    legend.position = "bottom",
    legend.title.position = "top"
  )
```

signal overlay では、host tree と symbiont tree で色 scale と size scale を共有します。片方の tree だけに凡例を残し、もう片方は `theme(legend.position = "none")` にします。

## 保存

合成後の plot object を保存します。PDF と SVG を保存し、PNG レンダリングで panel alignment と label の見切れを確認します。

```r
ggplot2::ggsave(
  filename = "plots/bipartite_network_phylogeny.pdf",
  plot = combined_plot,
  device = grDevices::cairo_pdf,
  width = 12,
  height = 7.2,
  units = "in",
  limitsize = FALSE,
  bg = "transparent"
)

ggplot2::ggsave(
  filename = "plots/bipartite_network_phylogeny.svg",
  plot = combined_plot,
  device = svglite::svglite,
  width = 12,
  height = 7.2,
  units = "in",
  limitsize = FALSE,
  bg = "transparent"
)
```

## チェックリスト

- matrix の row / column と tree tip label が一致しているか。
- `get_tip_order()` で tree tip order を取り出し、matrix の表示順へ反映しているか。
- abundance 版では `construct_bn_coordination()`、`adjust_tree()`、`create_link()` を使って tree、box、link を揃えているか。
- abundance 版では network、box、link に同じ `gap` を使っているか。
- binary 版では `tip_positions_row` / `tip_positions_column` を interaction と node point の両方へ渡しているか。
- final tree label は `geom_tipmarquee()` / `geom_nodemarquee()` で描いているか。
- right tree の `scale_x_reverse()`、tip label の `hjust`、node label の `nudge_x` が反転後の向きに合っているか。
- tree scale の位置、幅、フォントサイズが左右 tree で明示されているか。
- `get_yrange()` で全 panel の y 範囲を集め、同じ `scale_y_continuous()` を追加しているか。
- patchwork の `widths` を明示しているか。
- signal overlay では `ggtree::geom_nodepoint()` を使い、host / symbiont で色 scale と size scale を共有しているか。
- PDF/SVG と確認用 PNG で、tree tip と network node の y 位置、link の接続、label の見切れ、凡例、panel 幅を確認したか。
