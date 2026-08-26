# 二者ネットワーク

この文書は、`ggbipartite`によるabundance版とbinary版に固有の規則を扱います。
系統樹を併置する場合は`bipartite-network-phylogeny.md`も読みます。
基本例は<https://hide-fun.github.io/viz_cophylo/ggbipartite-publishable-ja.html>を参照してください。

## 入力と順序

interaction matrixは名前付きmatrixとして保持し、rownames、colnames、metadataのkeyを一致させます。
表示順はmatrixとfactor levelsの両方へ固定してください。
long tableは`ggbipartite::to_longer()`で作ります。

```r
interaction_matrix <- interaction_matrix_raw[row_order, column_order, drop = FALSE]

interaction_df <- ggbipartite::to_longer(
  interaction_matrix,
  .rowname = "row"
) |>
  dplyr::rename(count = interaction) |>
  dplyr::mutate(
    row = factor(row, levels = rownames(interaction_matrix)),
    column = factor(column, levels = colnames(interaction_matrix))
  )
```

metadataは`metadata_row`または`metadata_column`へ渡し、stat後の属性を`after_stat()`で参照します。

## Abundance版

rowとcolumnのboxを描き、その上へinteraction polygonを重ねます。
`gap`は一度だけ定義し、すべてのboxとinteraction layerへ同じ値を渡してください。
異なる`gap`はboxとinteractionの座標をずらします。

```r
gap_network <- sum(interaction_matrix) / 12

p_abundance <- ggplot2::ggplot(
  interaction_df,
  ggplot2::aes(row = row, column = column, count = count)
) +
  ggbipartite::geom_bipnet_box(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    type = "row", row_nm = "host", metadata_row = metadata_row,
    gap = gap_network
  ) +
  ggbipartite::geom_bipnet_box(type = "column", gap = gap_network) +
  ggbipartite::geom_bipnet_interaction(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    row_nm = "host", metadata_row = metadata_row,
    gap = gap_network, alpha = 0.45, show.legend = FALSE
  )
```

polygonの透明度と境界線を抑え、boxの範囲と主要な接続を読めるようにします。

## Binary版

binary matrixはabundance matrixから明示的に作ります。
interactionには`interaction_type = "binary"`、nodeには`geom_bipnet_point()`を使います。

```r
binary_matrix <- (interaction_matrix > 0) * 1L

p_binary <- ggplot2::ggplot(
  binary_df,
  ggplot2::aes(row = row, column = column, count = count)
) +
  ggbipartite::geom_bipnet_interaction(
    ggplot2::aes(colour = ggplot2::after_stat(host_lineage)),
    interaction_type = "binary",
    row_nm = "host", metadata_row = metadata_row,
    show.legend = FALSE
  ) +
  ggbipartite::geom_bipnet_point(
    ggplot2::aes(fill = ggplot2::after_stat(host_lineage)),
    type = "row", row_nm = "host", metadata_row = metadata_row
  ) +
  ggbipartite::geom_bipnet_point(type = "column")
```

線とnodeが同じ分類を表す場合は色対応を共有し、colourとfillの凡例を重複させません。

## 表示と確認

`theme_void()`を基本にし、不要な軸とgridを追加しません。
node label、凡例、キャプションのいずれでrowとcolumnの意味を読めるようにします。

- matrixの名前とmetadata keyが一致しているか。
- rowとcolumnの順序が固定されているか。
- abundance版の全layerが同じ`gap`を使うか。
- binary版でinteractionとpointを同じ座標体系に置いたか。
- metadata mappingと色対応を追跡できるか。
- PDFとSVGで重なり、線幅、透明度、凡例、ラベル欠けを確認したか。
