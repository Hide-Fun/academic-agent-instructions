# 同位体図

この文書は、安定同位体比を二軸で示す図に固有の規則を扱います。

## 量の区別

delta値、epsilonまたはenrichment factor、不確実性を別の列と表示へ分けます。
`e13c`と`e15n`はenrichment factorであり、エラーバー列ではありません。

enrichment factorはreference平均を手作業で引かず、`ggbothbar::calc_enrichment()`で計算します。
reference群、NA処理、入力と出力の列名を明示してください。

```r
library(dplyr)
library(ggbothbar)
library(ggplot2)
library(marquee)
library(patchwork)

figure_text_size_pt <- 9
direct_label_size_pt <- 8
crossbar_width_cm <- 0.18

plot_data <- calc_enrichment(
  data = plot_data,
  var = "type",
  delta = c("d13c", "d15n"),
  epsilon = c("e13c", "e15n"),
  reference = "reference",
  na.rm = TRUE
)
```

delta値とenrichment factorを同じ軸名やキャプション表現で混同しないでください。

## 軸と表記

軸ラベルには同位体番号、元素、deltaまたはepsilon、単位を含めます。
`marquee`を使う図では、`ggbothbar::label_isotope(..., is_markdown = TRUE)`を使います。

```r
labs(
  x = label_isotope(13, "C", "delta", is_markdown = TRUE),
  y = label_isotope(15, "N", "delta", is_markdown = TRUE)
) +
  theme_classic(base_size = figure_text_size_pt) +
  theme(
    axis.title.x = element_marquee(size = figure_text_size_pt),
    axis.title.y = element_marquee(
      size = figure_text_size_pt,
      angle = 90
    )
  )
```

軸範囲は、明示的な外部仕様がない限り、表示データから動的に決めます。
単一パネルでは`ggbothbar::fix_limit()`を使い、ratioをコードへ残します。
固定limitsへ切り替えるのは、利用者または投稿先などの外部仕様が明示した場合だけです。

```r
p <- ggbothbar::fix_limit(p, .ratio = 0.65, .clip = "off")
```

比較するパネルでは、全パネルのデータから共通のx軸とy軸のlimitsとbreaksを動的に作り、同じアスペクト比を使います。
異なる範囲が必要な場合は、比較不能になる範囲をキャプションで明示します。

## 点とエラーバー

明示的な指示がなければ、`ggbothbar::geom_errorbarb()`でraw dataから両方向の標準偏差を計算し、`stat_mean_point()`で平均点を描きます。
SD以外を使う場合は、`fun.errorbar`、統計量、計算方法を明示してください。
事前計算済みエラーバー列は、指定された場合だけ使います。

```r
p <- ggplot(
  plot_data,
  aes(x = d13c, y = d15n, group = label)
) +
  geom_errorbarb(
    fun.errorbar = "sd",
    errorbar_tip_size = crossbar_width_cm,
    linewidth = 0.6
  ) +
  stat_mean_point(size = 3.7)
```

`errorbar_tip_size`はx方向とy方向のcrossbar幅をcmで指定します。
掲載実寸で調整できるよう、`crossbar_width_cm`を作図コード上部へ置きます。
x方向とy方向のエラーバーは同じ種類の不確実性とcrossbar幅を使い、点をエラーバーより前面に置きます。

## Enrichment factorの場合

enrichment factorを二軸で示す場合は、reference群を平均点として重ねず、原点を中心とするerror boxで表します。
error boxはreference群の両軸のばらつきを示し、比較群の点とエラーバーより背面に置きます。
referenceと比較群には同じ不確実性を使ってください。

```r
reference_data <- plot_data |>
  filter(type == "reference")

comparison_data <- plot_data |>
  filter(type != "reference")

p_epsilon <- ggplot(
  comparison_data,
  aes(x = e13c, y = e15n, group = label)
) +
  geom_errorbox(
    data = reference_data,
    mapping = aes(x = e13c, y = e15n),
    inherit.aes = FALSE,
    fun.errorbar = "sd",
    fill = "grey90",
    colour = "grey35",
    alpha = 0.5,
    linewidth = 0.6
  ) +
  geom_errorbarb(
    fun.errorbar = "sd",
    errorbar_tip_size = crossbar_width_cm,
    linewidth = 0.6
  ) +
  stat_mean_point(size = 3.7) +
  labs(
    x = label_isotope(13, "C", "epsilon", is_markdown = TRUE),
    y = label_isotope(15, "N", "epsilon", is_markdown = TRUE)
  )
```

`calc_enrichment()`で変換したreference群の平均は原点になります。
error boxはその平均を基準とする両軸のばらつきを示すため、reference群へ別の平均点や両方向エラーバーを重ねません。

## 直接ラベル

ラベル位置は集団ごとの代表値から作り、オフセットをコード上へ残します。
手作業で位置を変えないでください。

```r
label_data <- plot_data |>
  summarise(
    d13c = mean(d13c, na.rm = TRUE),
    d15n = mean(d15n, na.rm = TRUE),
    .by = label
  ) |>
  mutate(
    label_span = diff(range(d13c)),
    label_hjust = if_else(
      label_span == 0,
      0.5,
      (d13c - min(d13c)) / label_span
    ),
    label_x = d13c + 0.5 * (1 - 2 * label_hjust)
  )

p + geom_marquee(
  data = label_data,
  aes(
    x = label_x,
    y = d15n + 0.5,
    label = label,
    hjust = label_hjust
  ),
  size = direct_label_size_pt,
  size.unit = "pt"
)
```

直接ラベルの`size`はptで指定し、themeの文字との大小関係をコード上で固定します。
学名、同位体表記、上付き、permilがPDFとSVGで正しく描画されるか確認します。

## 複数パネル

共通の軸範囲、breaks、アスペクト比を使います。
縦に並べる場合は上段の重複するx軸を省き、下段へ残します。
`plot_annotation()`でパネルタグを付け、本文の説明順と一致させてください。

## 確認項目

- delta、enrichment factor、不確実性が別の量として扱われているか。
- enrichment factorを`calc_enrichment()`で計算し、reference群を明示したか。
- enrichment factor図のreference群を原点中心のerror boxで表し、比較群と同じ不確実性を使ったか。
- 軸の同位体表記、量、単位が正しいか。
- 単一パネルの軸範囲を表示データから決め、固定limitsを使う場合は外部仕様を記録したか。
- 比較パネル間で動的に求めた共通limits、breaks、アスペクト比が揃っているか。
- 両方向のエラーバーが同じ不確実性を表すか。
- `crossbar_width_cm`を明示し、掲載実寸でcrossbar幅を確認したか。
- 直接ラベルをptで指定し、theme文字とのサイズ関係が明示されているか。
- SD以外または事前計算済み列の使用理由と計算方法が明示されているか。
- ラベル位置とオフセットをコードから再生成できるか。
- PDFとSVGで点、エラーバー、ラベル、パネルタグを確認したか。
