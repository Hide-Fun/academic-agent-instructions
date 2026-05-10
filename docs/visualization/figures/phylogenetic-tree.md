# 系統樹

この文書は、`ggtree` と `ggbipartite` を使った系統樹図の作成ルールです。tip label、node label、support value、tree scale、reroot、PDF/SVG 出力を扱います。

`ggbipartite` の学名付き系統樹ラベル例は、<https://hide-fun.github.io/viz_cophylo/ggbipartite-sciname-tree-ja.html> を基本形として参照します。

## 基本構成

系統樹図では、tree object、tip label、node label、support value、scale bar をコード上で分けて扱います。

- tree object は `treeio::read.iqtree()`、`ape::read.tree()` などで読み込む
- tip label は表示用 label へ整形してから `ape::as.phylo()` へ戻す
- 学名 label は `ggbipartite::style_tree_label()` または `ggbipartite::style_sciname()` で整形する
- node support は `ggbipartite::format_node_support()` で threshold と欠損記号を固定する
- final output の tip label は `ggbipartite::geom_tipmarquee()` で描く
- final output の node label は `ggbipartite::geom_nodemarquee()` で描く
- tree scale は `ggtree::geom_treescale()` で明示する

`ggtree::geom_tiplab()` と `ggtree::geom_nodelab()` は、node 番号や配置を確認するための診断表示に限ります。最終図では `geom_tipmarquee()` と `geom_nodemarquee()` を使い、学名 italic、強調、support label を marquee markup として管理してください。

## Tip Label

tip label は、元の FASTA label や accession label をそのまま出さず、表示用 label に変換します。

推奨:

- 学名は `ggbipartite::style_tree_label()` または `ggbipartite::style_sciname()` で marquee markdown に変換する
- `mycobiont_of_...` 形式や、hyphen / underscore を含む tree label は `style_tree_label()` を使う
- 単純な学名文字列は `style_sciname()` を使う
- focal OTU や focal isolate は、helper 適用後に `**...**` で強調する
- OTU を含む reference label は、OTU token を `**OTU...**`、学名部分を `***Genus species***` のように bold italic にする
- accession は必要に応じて学名またはサンプル名の後ろに残す
- 表示 label の変換規則は `case_when()` や named replacement としてコードに残す

系統推定時に `(ORM)` のような括弧付き表記が `_ORM_` に置換される場合は、`style_tree_label()` の前に戻します。末尾の `.1` などの accession version を表示しない図では、削除処理をコードに明示します。

```r
format_otu_tree_label <- function(x, last_taxon_rank = "genus") {
  label <- ggbipartite::style_tree_label(
    x,
    last_taxon_rank = last_taxon_rank
  )
  label <- gsub("[*]([^*]+)[*]", "***\\\\1***", label)
  gsub("([Oo][Tt][Uu][[:alnum:]_-]*)", "**\\\\1**", label, perl = TRUE)
}

tree_for_plot <- tree |>
  tibble::as_tibble() |>
  dplyr::mutate(
    label = stringr::str_replace_all(.data$label, "_ORM_", "_(ORM)_"),
    label = stringr::str_remove(.data$label, "\\.1$"),
    label = dplyr::case_when(
      stringr::str_detect(
        .data$label,
        "^\\d+(?:\\.\\d+)?/\\d+(?:\\.\\d+)?$"
      ) ~ .data$label,
      stringr::str_detect(.data$label, "OTU|otu") ~
        format_otu_tree_label(.data$label),
      stringr::str_detect(.data$label, "mycobiont") ~
        ggbipartite::style_tree_label(
          .data$label,
          last_taxon_rank = "genus"
        ),
      .default = ggbipartite::style_sciname(.data$label)
    )
  ) |>
  ape::as.phylo()
```

`style_tree_label()` は数値系 label を未変換で返すため、support value と tip label が混在する tree object でも処理を分岐しやすくなります。`style_sciname()` は `cf.`、`aff.`、`nr.`、`subsp.`、`var.`、`f.`、交雑表記などを含む学名の italic 化に使います。

## Rooting

reroot する場合は、node number と root position をコード上で明示します。

```r
tree_rooted <- phytools::reroot(
  ape::as.phylo(tree_for_plot),
  node.number = root_node,
  position = root_position
)
```

root node を決める前に、診断図で node number を表示します。この診断図は最終図と区別し、保存する場合はファイル名に `diagnostic` や `node_check` を含めます。

```r
ggtree::ggtree(tree_for_plot) +
  ggtree::geom_nodelab(ggplot2::aes(label = node)) +
  ggtree::geom_tiplab()
```

## Node Support

node support は、tree file の node label を `ggbipartite::format_node_support()` で表示用 label に変換します。

IQ-TREE の `SH-aLRT/UFBoot` のような 2 値形式では、`sh_alrt_cutoff` と `boot_cutoff` を明示します。1 値形式を扱う場合は、`single_value = "ufboot"` または `single_value = "sh_alrt"` を明示します。

```r
tree_for_plot$node.label <- ggbipartite::format_node_support(
  x = tree_for_plot$node.label,
  sh_alrt_cutoff = 80,
  boot_cutoff = 95,
  missing_mark = "-",
  single_value = "ufboot",
  keep_na = TRUE,
  sig_digits = 3
)
```

`format_node_support()` は、threshold 未満の値を `missing_mark` へ置換し、両方が threshold 未満なら空文字 `""` にします。`""` にした node は、低支持値を隠したのか、値が欠測なのかをコード上で区別してください。

`ggtree()` の data を別途加工する場合も、表示用 label は `format_node_support()` で作ります。

```r
base_tree <- ggtree::ggtree(tree_rooted)

node_data <- base_tree$data |>
  dplyr::filter(!.data$isTip, .data$label != "Root") |>
  dplyr::mutate(
    support_label = ggbipartite::format_node_support(
      .data$label,
      sh_alrt_cutoff = 80,
      boot_cutoff = 95,
      missing_mark = "-"
    )
  )
```

threshold を使う場合は、図中またはキャプションで support label の意味を説明できるようにします。

## Marquee Labels

final output では、tip label と node label を marquee 系 geom で描きます。

```r
label_style <- marquee::classic_style(
  body_font = "Arial",
  header_font = "Arial"
)

ggplot2::set_theme(
  ggplot2::theme_classic(
    base_family = "Arial",
    paper = "white",
    ink = "black"
  )
)

p <- ggtree::ggtree(tree_rooted) +
  ggbipartite::geom_tipmarquee(
    mapping = ggplot2::aes(label = label),
    hjust = 0,
    align = FALSE,
    offset = 0.002,
    family = "Arial",
    size = 3,
    size.unit = "mm",
    style = label_style
  ) +
  ggbipartite::geom_nodemarquee(
    data = node_data,
    mapping = ggplot2::aes(label = support_label),
    nudge_x = -0.035,
    nudge_y = 0.5,
    hjust = 1,
    family = "Arial",
    size = 2.5,
    size.unit = "mm",
    style = label_style
  )
```

`geom_tipmarquee(align = FALSE)` は、tip ごとに枝先へ label を寄せる配置です。`geom_tipmarquee(align = TRUE, linetype = "dotted", linesize = ...)` は、tip labels を端に揃え、枝先から label まで補助線を引く配置です。

補助線を使う場合は、線が主情報より目立たないように `linetype` と `linesize` を明示します。ラベルが tree panel の外へ出る場合は、`ggplot2::coord_cartesian(clip = "off")` を追加します。

```r
p_aligned <- ggtree::ggtree(tree_rooted) +
  ggbipartite::geom_tipmarquee(
    align = TRUE,
    hjust = 0,
    linetype = "dotted",
    linesize = 0.35,
    family = "Arial",
    size = 3.2
  ) +
  ggbipartite::geom_nodemarquee(
    mapping = ggplot2::aes(label = label),
    hjust = 1,
    vjust = -0.4,
    size = 2.6
  ) +
  ggplot2::coord_cartesian(clip = "off") +
  ggplot2::scale_x_continuous(
    expand = ggplot2::expansion(mult = c(0.02, 0.75))
  )
```

## Scale And Limits

tree scale は final output に必ず入れます。

```r
p +
  ggtree::geom_treescale(
    x = 0.45,
    y = 2,
    width = 0.1,
    family = "Arial",
    fontsize = 3
  ) +
  ggplot2::scale_x_continuous(
    expand = ggplot2::expansion(mult = c(0.02, 0.55))
  )
```

tip label の見切れ対策は、`scale_x_continuous()` や `scale_x_reverse()` の `expand = expansion(mult = c(..., ...))` を先に調整します。`plot.margin` だけに依存しない設定にすると、図幅を変えたときにも再利用しやすくなります。

`scale_x_reverse()` で左右反転する場合は、tip label が出る側の余白を大きくし、`hjust` も反転後の向きに合わせます。

```r
p_reversed <- ggtree::ggtree(tree_rooted) +
  ggbipartite::geom_tipmarquee(
    align = TRUE,
    hjust = 1,
    linetype = "dotted",
    linesize = 0.35,
    family = "Arial",
    size = 3.2
  ) +
  ggbipartite::geom_nodemarquee(
    mapping = ggplot2::aes(label = label),
    hjust = 0,
    vjust = -0.4,
    size = 2.6
  ) +
  ggplot2::coord_cartesian(clip = "off") +
  ggplot2::scale_x_reverse(
    expand = ggplot2::expansion(mult = c(0.70, 0.02))
  )
```

scale bar の `width` は branch length の単位と対応させ、図ごとに暗黙に変えないでください。`xlim()` で範囲を固定する場合も、tip label、node support、tree scale が切れない範囲で設定します。

## R 実装例

添付スクリプトの構造を `ggbipartite` helper と `geom_tipmarquee()` / `geom_nodemarquee()` 前提に抽象化した例:

```r
library(dplyr)
library(ggplot2)
library(ggtree)
library(treeio)
library(marquee)
library(ggbipartite)

tree <- treeio::read.iqtree("phylo/treefile.treefile")

format_otu_tree_label <- function(x, last_taxon_rank = "genus") {
  label <- ggbipartite::style_tree_label(
    x,
    last_taxon_rank = last_taxon_rank
  )
  label <- gsub("[*]([^*]+)[*]", "***\\\\1***", label)
  gsub("([Oo][Tt][Uu][[:alnum:]_-]*)", "**\\\\1**", label, perl = TRUE)
}

tree_for_plot <- tree |>
  tibble::as_tibble() |>
  dplyr::mutate(
    label = stringr::str_replace_all(.data$label, "_ORM_", "_(ORM)_"),
    label = stringr::str_remove(.data$label, "\\.1$"),
    label = dplyr::case_when(
      stringr::str_detect(
        .data$label,
        "^\\d+(?:\\.\\d+)?/\\d+(?:\\.\\d+)?$"
      ) ~ .data$label,
      stringr::str_detect(.data$label, "OTU|otu") ~
        format_otu_tree_label(.data$label),
      stringr::str_detect(.data$label, "mycobiont") ~
        ggbipartite::style_tree_label(
          .data$label,
          last_taxon_rank = "genus"
        ),
      .default = ggbipartite::style_sciname(.data$label)
    )
  ) |>
  ape::as.phylo()

tree_for_plot$node.label <- ggbipartite::format_node_support(
  x = tree_for_plot$node.label,
  sh_alrt_cutoff = 80,
  boot_cutoff = 95,
  missing_mark = "-"
)

tree_rooted <- phytools::reroot(
  ape::as.phylo(tree_for_plot),
  node.number = root_node,
  position = root_position
)

base_tree <- ggtree::ggtree(tree_rooted)

node_data <- base_tree$data |>
  dplyr::filter(!.data$isTip, .data$label != "Root")

label_style <- marquee::classic_style(
  body_font = "Arial",
  header_font = "Arial"
)

ggplot2::set_theme(
  ggplot2::theme_classic(
    base_family = "Arial",
    paper = "white",
    ink = "black"
  )
)

tree_plot <- ggtree::ggtree(tree_rooted) +
  ggbipartite::geom_tipmarquee(
    mapping = ggplot2::aes(label = label),
    align = FALSE,
    offset = 0.002,
    hjust = 0,
    family = "Arial",
    size = 3,
    size.unit = "mm",
    style = label_style
  ) +
  ggbipartite::geom_nodemarquee(
    data = node_data,
    mapping = ggplot2::aes(label = label),
    nudge_x = -0.035,
    nudge_y = 0.5,
    hjust = 1,
    family = "Arial",
    size = 2.5,
    size.unit = "mm",
    style = label_style
  ) +
  ggtree::geom_treescale(
    x = 0.45,
    y = 2,
    width = 0.1,
    family = "Arial",
    fontsize = 3
  ) +
  ggplot2::coord_cartesian(clip = "off") +
  ggplot2::scale_x_continuous(
    expand = ggplot2::expansion(mult = c(0.02, 0.55))
  )
```

## 出力確認

確認時は、学名 italic、bold 強調、node support、tree scale、tip label の右端、枝と label の重なりを見ます。PDF や SVG を最終成果物にする場合でも、PNG レンダリングでフォントと marquee markup の反映を確認してください。

## チェックリスト

- final output の tip label は `ggbipartite::geom_tipmarquee()` で描いているか。
- final output の node label は `ggbipartite::geom_nodemarquee()` で描いているか。
- `ggtree::geom_tiplab()` / `ggtree::geom_nodelab()` が診断用途に限定されているか。
- 学名 label は `ggbipartite::style_tree_label()` または `ggbipartite::style_sciname()` で整形しているか。
- node support は `ggbipartite::format_node_support()` で threshold、欠損記号、1 値形式の解釈を明示しているか。
- `_ORM_` など、系統推定時に変換された表記を label 整形前に正規化しているか。
- OTU token の bold、OTU を含む reference label の bold italic、accession の表記が marquee markup で再現されているか。
- root node と root position がコード上で明示されているか。
- tree scale の位置、幅、フォントサイズが明示されているか。
- `scale_x_continuous()` または `scale_x_reverse()` の `expand` により、tip label、node support、tree scale が切れていないか。
- 反転図では `scale_x_reverse()` と tip label の `hjust` をセットで調整しているか。
- PDF/SVG と確認用 PNG で、label の重なり、欠け、italic/bold の反映を確認したか。
