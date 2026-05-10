# 二者ネットワーク

この文書は、`ggbipartite` を使った二者ネットワーク図の作成ルールです。abundance 版、binary 版、box、interaction、node point、metadata mapping、凡例、保存時の確認を扱います。

`ggbipartite` の publishable figure 例は、<https://hide-fun.github.io/viz_cophylo/ggbipartite-publishable-ja.html> を基本形として参照します。系統樹を併用する構成は `docs/visualization/bipartite-network-phylogeny.md` も確認してください。

## 基本構成

二者ネットワーク図では、interaction matrix、表示順、long table、metadata、gap、aesthetic mapping を分けて扱います。

- interaction matrix は row と column の名前を持つ matrix として保持する
- row / column の表示順は factor levels または tree tip order で明示する
- long table は `ggbipartite::to_longer()` で作る
- abundance 版は `ggbipartite::geom_bipnet_box()` と `ggbipartite::geom_bipnet_interaction()` を組み合わせる
- binary 版は `interaction_type = "binary"` と `ggbipartite::geom_bipnet_point()` を組み合わせる
- row / column の属性は `metadata_row` / `metadata_column` と `after_stat()` で参照する
- `gap` は layer 間で同じ値を使う

`gap` を layer ごとに暗黙指定すると、box、interaction、point の位置関係がずれます。`gap_network <- ...` のように 1 回だけ定義し、同じ値を全 layer へ渡してください。

## Data Preparation

matrix の row / column 名と metadata の key は一致させます。順序は matrix の rownames / colnames と factor levels の両方で明示します。

```r
interaction_matrix <- interaction_matrix_raw[
  row_order,
  column_order,
  drop = FALSE
]

metadata_row <- tibble::tibble(
  host = rownames(interaction_matrix),
  host_lineage = host_lineage
)

metadata_column <- tibble::tibble(
  symbiont = colnames(interaction_matrix),
  guild = guild
)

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

binary 版は、元の abundance matrix から明示的に作ります。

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
```

## Abundance Network

abundance 版では、row / column box を先に描き、interaction polygon をその上に重ねます。metadata を使う色分けは、`after_stat()` で stat 後の列を参照します。

```r
gap_network <- sum(interaction_matrix) / 12

p_abundance <- ggplot2::ggplot(
  interaction_df,
  ggplot2::aes(row = row, column = column, count = count)
) +
  ggbipartite::geom_bipnet_box(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    type = "row",
    row_nm = "host",
    metadata_row = metadata_row,
    gap = gap_network,
    linewidth = 0.25,
    colour = "grey20"
  ) +
  ggbipartite::geom_bipnet_box(
    type = "column",
    gap = gap_network,
    fill = "#223A5E",
    linewidth = 0.25,
    colour = "grey20"
  ) +
  ggbipartite::geom_bipnet_interaction(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    row_nm = "host",
    metadata_row = metadata_row,
    gap = gap_network,
    alpha = 0.45,
    linewidth = 0.1,
    colour = "grey35",
    show.legend = FALSE
  ) +
  ggplot2::scale_fill_manual(
    name = "Host lineage",
    values = c(Lineage_A = "#4E79A7", Lineage_B = "#F28E2B")
  ) +
  ggplot2::theme_void(base_family = "Arial")
```

interaction polygon は、主な比較を妨げないように `alpha` と `linewidth` を抑えます。box の輪郭は細く残し、row / column block の範囲が読めるようにします。

## Binary Network

binary 版では、二値 interaction を線で描き、row / column ノードを point で描きます。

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
    linewidth = 0.5,
    alpha = 0.8,
    show.legend = FALSE
  ) +
  ggbipartite::geom_bipnet_point(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    type = "row",
    row_nm = "host",
    metadata_row = metadata_row,
    colour = "white",
    stroke = 0.2,
    size = 2.8
  ) +
  ggbipartite::geom_bipnet_point(
    type = "column",
    fill = "#59A14F",
    colour = "white",
    stroke = 0.2,
    size = 2.8
  ) +
  ggplot2::scale_colour_manual(
    values = c(Lineage_A = "#4E79A7", Lineage_B = "#F28E2B"),
    guide = "none"
  ) +
  ggplot2::scale_fill_manual(
    values = c(Lineage_A = "#4E79A7", Lineage_B = "#F28E2B"),
    name = "Host lineage"
  ) +
  ggplot2::theme_void(base_family = "Arial") +
  ggplot2::theme(
    plot.margin = ggplot2::margin(5.5, 15, 5.5, 15),
    legend.position = "bottom"
  )
```

colour と fill に同じ分類を割り当てる場合は、凡例を片方だけ残します。binary interaction の線と node point は同じ意味体系で読めるように、色対応を共有してください。

## Legend And Theme

凡例は、network panel から取り出して patchwork や cowplot で配置する場合があります。panel 内に入れる場合も、凡例が interaction の線や box を隠さない位置に固定します。

```r
legend <- cowplot::get_legend(p_abundance)

p_abundance <- p_abundance +
  ggplot2::theme(legend.position = "none")
```

`theme_void(base_family = ...)` を基本にし、軸や grid を追加しません。ネットワークの読解に必要な情報は、node label、凡例、caption、または周辺 panel で示します。

## 保存

PDF と SVG を保存し、確認用 PNG にレンダリングして線幅、透明度、凡例、ラベル欠けを確認します。

```r
ggplot2::ggsave(
  filename = "plots/bipartite_network.pdf",
  plot = p_abundance,
  device = grDevices::cairo_pdf,
  width = 9.6,
  height = 7.2,
  units = "in",
  limitsize = FALSE,
  bg = "transparent"
)

ggplot2::ggsave(
  filename = "plots/bipartite_network.svg",
  plot = p_abundance,
  device = svglite::svglite,
  width = 9.6,
  height = 7.2,
  units = "in",
  limitsize = FALSE,
  bg = "transparent"
)
```

## チェックリスト

- interaction matrix の rownames / colnames と metadata の key が一致しているか。
- row / column の表示順を factor levels または tree tip order で明示しているか。
- long table は `ggbipartite::to_longer()` で作っているか。
- abundance 版では `geom_bipnet_box()` と `geom_bipnet_interaction()` に同じ `gap` を渡しているか。
- binary 版では `interaction_type = "binary"` と `geom_bipnet_point()` を使っているか。
- metadata mapping は `metadata_row` / `metadata_column` と `after_stat()` で管理しているか。
- fill と colour の凡例が重複していないか。
- `theme_void(base_family = ...)` を使い、不要な軸や grid を出していないか。
- PDF/SVG と確認用 PNG で、interaction の重なり、線幅、透明度、凡例、ラベル欠けを確認したか。
