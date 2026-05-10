# 同位体図

この文書は、安定同位体比を 2 軸で示す図の作成ルールです。主に `delta13C` と `delta15N` のような delta 値、epsilon / enrichment factor、点推定、両方向のエラーバー、直接ラベル、複数パネルを扱います。

## データ列

同位体図では、delta 値、epsilon / enrichment factor、エラーバー統計量を明確に分けます。

- x 軸の delta 値: 例 `d13c`
- y 軸の delta 値: 例 `d15n`
- 点や集団の表示ラベル: 例 `label`
- パネル分けに使う変数: 例 `panel`
- epsilon / enrichment factor を扱う場合の列: 例 `e13c`、`e15n`
- 明示的に指示された場合だけ、エラーバー用の事前計算済み列を使う

エラーバーは、明示的な指示がない限り、描画関数側で raw data から計算します。`ggbothbar::geom_errorbarb()` の既定は `fun.errorbar = "sd"` なので、標準偏差を示す場合は自前で SD 列を計算しません。標準誤差や信頼区間、測定誤差など SD 以外を使う場合だけ、その統計量と計算方法をコード上で明示してください。

## Epsilon / Enrichment Factor

`e13c` や `e15n` は epsilon / enrichment factor を表す列です。エラーバーや測定不確実性の列ではありません。

`e13c` や `e15n` のような epsilon / enrichment factor 列を計算する場合は、手作業で reference 平均を引かず、`ggbothbar::calc_enrichment()` を使用します。

```r
plot_data <- ggbothbar::calc_enrichment(
  data = plot_data,
  var = "type",
  delta = c("d13c", "d15n"),
  epsilon = c("e13c", "e15n"),
  reference = "reference",
  na.rm = TRUE
)
```

`var`、`reference`、`delta`、`epsilon` はデータ列名に合わせて明示します。reference 群の定義、NA の扱い、出力列名を暗黙にしないでください。

epsilon / enrichment factor を軸に使う場合は、delta 値とは別の量であることが分かる軸ラベルにします。delta 値と epsilon / enrichment factor を同じ軸ラベルや同じキャプション表現で混ぜないでください。

## 軸ラベルと単位

軸ラベルには isotope、元素記号、単位を含めます。

- x 軸: `delta13C (permil)`
- y 軸: `delta15N (permil)`

図中では、`delta`、同位体番号の上付き、元素記号、`permil` が正しく読める表記を使います。文字描画は marquee を基本とするため、`ggbothbar::label_isotope()` は `is_markdown = TRUE` を指定して使います。`is_markdown = FALSE` の expression 出力は、marquee を使わない明確な理由がある場合だけ使います。

```r
ggplot2::labs(
  x = ggbothbar::label_isotope(13, "C", "delta", is_markdown = TRUE),
  y = ggbothbar::label_isotope(15, "N", "delta", is_markdown = TRUE)
)
```

軸目盛りは、複数パネル間で比較しやすい間隔に固定します。添付コードのように、全パネルの最小値と最大値から共通の `xlim` と `ylim` を作り、各パネルへ同じ範囲を渡します。

```r
x_limits <- range(
  floor(min(plot_data$d13c, na.rm = TRUE)),
  ceiling(max(plot_data$d13c, na.rm = TRUE))
)

y_limits <- range(
  floor(min(plot_data$d15n, na.rm = TRUE)),
  ceiling(max(plot_data$d15n, na.rm = TRUE))
)
```

## 点とエラーバー

同位体図では、点の位置と両方向のエラーバー統計量を同じデータ単位で示します。

- `ggbothbar::geom_errorbarb()` で raw data から両方向の標準偏差を描く
- `label` などの集団単位は `group` aesthetic で明示する
- エラーバー用の事前計算済み列は、指示がある場合だけ使う
- 点はエラーバーより前面に置く
- エラーバーの線幅、端の長さ、点サイズはパネル間で固定する

`ggbothbar::geom_errorbarb()` と `ggbothbar::stat_mean_point()` を使う場合は、両方向エラーバーと平均点を同じコードパターンで描画します。SD 以外を示す場合は、`fun.errorbar = "se"` などを明示します。別の geom を使う場合も、x 方向と y 方向のエラーバーが同じ意味の不確実性になるようにします。

## 直接ラベル

直接ラベルを入れる場合は、添付コードのように、ラベル位置を集団ごとの平均値から作り、点やエラーバーと重ならないように x/y 方向のオフセットをコード上で明示します。

```r
label_data <- plot_data |>
  dplyr::summarise(
    d13c = mean(d13c, na.rm = TRUE),
    d15n = mean(d15n, na.rm = TRUE),
    .by = label
  )

p +
  marquee::geom_marquee(
    data = label_data,
    mapping = ggplot2::aes(
      x = d13c + 0.5,
      y = d15n + 0.5,
      label = label
    ),
    size = 18 / ggplot2:::.pt
  )
```

ラベルのオフセット値は、図ごとに暗黙の手作業で調整せず、コード上の数値として残してください。学名や isotope notation を含むラベルでは、`marquee` の markup が書き出し結果に反映されているかを確認します。

## 複数パネル

複数パネルの同位体図では、同じ x/y 軸範囲、同じ目盛り間隔、同じアスペクト比を使います。上段パネルと下段パネルを縦に並べる場合は、上段の x 軸タイトルと x 軸目盛りを消し、下段の x 軸だけに表示します。

`patchwork` で結合する場合は、パネルタグをコード上で付けます。

```r
delta_top <- delta_top +
  ggplot2::theme(
    axis.title.x = ggplot2::element_blank(),
    axis.text.x = ggplot2::element_blank()
  )

combined_plot <- delta_top / delta_bottom +
  patchwork::plot_annotation(
    tag_levels = "A",
    tag_prefix = " (",
    tag_suffix = ")"
  ) &
  ggplot2::theme(
    plot.tag.location = "panel",
    legend.position = "none"
  )
```

`coord_fixed()` または同等の helper を使い、パネル間で x/y の見え方を揃えます。アスペクト比を調整する場合は、ratio をコード上の引数として残します。

## R 実装例

添付スクリプトの構造を抽象化した例:

```r
library(ggplot2)
library(dplyr)
library(patchwork)
library(marquee)
library(ggbothbar)

theme_set(
  ggbothbar::theme_isotope(
    base_size = 20,
    base_family = "Arial",
    base_face = "bold",
    text_color = "black"
  )
)

label_data <- plot_data |>
  dplyr::summarise(
    d13c = mean(d13c, na.rm = TRUE),
    d15n = mean(d15n, na.rm = TRUE),
    .by = c(panel, label)
  )

x_limits <- c(
  floor(min(plot_data$d13c, na.rm = TRUE)),
  ceiling(max(plot_data$d13c, na.rm = TRUE))
)

y_limits <- c(
  floor(min(plot_data$d15n, na.rm = TRUE)),
  ceiling(max(plot_data$d15n, na.rm = TRUE))
)

make_delta_panel <- function(data, labels, x_limits, y_limits) {
  ggplot2::ggplot(
    data,
    ggplot2::aes(x = d13c, y = d15n, group = label)
  ) +
    ggbothbar::geom_errorbarb(
      errorbar_tip_size = 2,
      linewidth = 0.6
    ) +
    ggbothbar::stat_mean_point(size = 3.7) +
    marquee::geom_marquee(
      data = labels,
      mapping = ggplot2::aes(
        x = d13c + 0.5,
        y = d15n + 0.5,
        label = label
      ),
      size = 18 / ggplot2:::.pt
    ) +
    ggplot2::scale_x_continuous(
      limits = x_limits,
      breaks = seq(x_limits[[1]], x_limits[[2]], by = 2),
      expand = ggplot2::expansion(mult = c(0, 0.03))
    ) +
    ggplot2::scale_y_continuous(
      limits = y_limits,
      breaks = seq(y_limits[[1]], y_limits[[2]], by = 2),
      expand = c(0, 0)
    ) +
    marquee::marquefy_theme(ggplot2::get_theme()) +
    ggplot2::labs(
      x = ggbothbar::label_isotope(13, "C", "delta", is_markdown = TRUE),
      y = ggbothbar::label_isotope(15, "N", "delta", is_markdown = TRUE)
    )
}

delta_top <- make_delta_panel(
  data = dplyr::filter(plot_data, panel == "panel_a"),
  labels = dplyr::filter(label_data, panel == "panel_a"),
  x_limits = x_limits,
  y_limits = y_limits
) +
  ggplot2::theme(
    axis.title.x = ggplot2::element_blank(),
    axis.text.x = ggplot2::element_blank()
  )

delta_bottom <- make_delta_panel(
  data = dplyr::filter(plot_data, panel == "panel_b"),
  labels = dplyr::filter(label_data, panel == "panel_b"),
  x_limits = x_limits,
  y_limits = y_limits
)

combined_plot <- delta_top / delta_bottom +
  patchwork::plot_annotation(
    tag_levels = "A",
    tag_prefix = " (",
    tag_suffix = ")"
  ) &
  ggplot2::theme(
    plot.tag = ggplot2::element_text(size = 17, face = "bold"),
    plot.tag.location = "panel",
    legend.position = "none"
  )
```

## 保存

同位体図は、軸ラベル、上付き、`permil`、直接ラベル、エラーバー端が崩れていないかを確認できる形式で保存します。

```r
ggplot2::ggsave(
  "plot/delta.pdf",
  plot = combined_plot,
  device = grDevices::cairo_pdf,
  width = 8.5,
  height = 13,
  units = "in",
  scale = 1
)

ggplot2::ggsave(
  "plot/delta.svg",
  plot = combined_plot,
  device = svglite::svglite,
  width = 8.5,
  height = 13,
  units = "in",
  scale = 1
)
```

PDF や SVG を最終出力にする場合でも、確認用に PNG 化し、axis label、直接ラベル、パネルタグ、エラーバーが重なっていないかを目視確認してください。

## チェックリスト

- delta 値、epsilon / enrichment factor、エラーバー統計量が混同されていないか。
- `e13c` や `e15n` を使う場合、それらが epsilon / enrichment factor であり、不確実性列ではないことが明確か。
- epsilon / enrichment factor 列を使う場合、`ggbothbar::calc_enrichment()` で計算し、reference 群と出力列名が明示されているか。
- x 軸と y 軸の isotope notation が正しく表示されているか。
- 複数パネルで x/y 軸範囲、目盛り、アスペクト比が揃っているか。
- x 方向と y 方向のエラーバーが同じ意味の不確実性を表しているか。
- SD 以外のエラーバーまたはエラーバー用の事前計算済み列を使う場合、その理由と計算方法が明示されているか。
- 点がエラーバーより前面に表示されているか。
- 直接ラベルのオフセットがコード上で明示され、点やエラーバーと重なっていないか。
- パネルタグ、軸タイトル、軸目盛りの表示位置が一貫しているか。
- PDF/SVG と確認用 PNG で、上付き、`permil`、marquee markup が反映されているか。
