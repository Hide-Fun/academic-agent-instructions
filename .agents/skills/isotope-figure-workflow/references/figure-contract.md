# 同位体図の共通契約

この文書は、入力構造が固定された単一project用plot Skillより上流にある判断を扱う。project固有の規則、投稿規程、明示された科学的判断を優先し、reference群、統計量、欠測方針を暗黙に変更しない。

## 量と入力段階を区別する

delta値、epsilonまたはenrichment factor、不確実性を別の列と表示へ分ける。`e13c`と`e15n`はenrichment factorであり、エラーバー列ではない。

入力を次の段階へ分類する。

| 段階 | 必要な処理 |
| --- | --- |
| raw観測 | 列、reference群、計算単位、NA方針を確定してからepsilonを計算する |
| delta・epsilon計算済み観測 | 値を再計算せず、群と不確実性を確定する |
| 要約済みデータ | 使用済み統計量と計算方法を確認し、raw観測用statへ渡さない |
| 完成plot | 科学的処理を再実行せず、panel構成または保存だけを行う |

標準の `project × plot` 入力と既定のreference profileには `$isotope-data-processing` を使う。別のreference規則や列構造では、そのSkillへ合わせるために入力を変形せず、reference、grouping、出力列を明示したproject側の処理を作る。

`ggbothbar::calc_enrichment()`を使う場合は、reference群、NA処理、入力と出力の列名を引数へ残す。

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

delta値とenrichment factorを同じ軸名やキャプション表現で混同しない。

## 軸と表記

軸ラベルには同位体番号、元素、deltaまたはepsilon、単位を含める。`marquee`を採用する図では、`ggbothbar::label_isotope(..., is_markdown = TRUE)`と`element_marquee()`を組み合わせる。

```r
figure_text_size_pt <- 9
direct_label_size_pt <- 8

labs(
  x = ggbothbar::label_isotope(13, "C", "delta", is_markdown = TRUE),
  y = ggbothbar::label_isotope(15, "N", "delta", is_markdown = TRUE)
) +
  ggplot2::theme_classic(base_size = figure_text_size_pt) +
  ggplot2::theme(
    axis.title.x = marquee::element_marquee(size = figure_text_size_pt),
    axis.title.y = marquee::element_marquee(
      size = figure_text_size_pt,
      angle = 90
    )
  )
```

単一panelは、明示的な外部仕様がない限り表示データから軸範囲を決める。専用のdelta・epsilon Skillでは各 `plot-spec.json` の `ggbothbar::fix_limit()` 契約を使う。独自plotでもratioをコードへ残し、固定limitsは利用者または投稿先が指定した場合だけ使う。

```r
p <- ggbothbar::fix_limit(p, .ratio = 0.65, .clip = "off")
```

## 点と不確実性

raw観測を描く場合、明示的な指定がなければ両軸で同じ標準偏差を使う。`ggbothbar::geom_errorbarb()`でraw dataから計算し、`stat_mean_point()`を前面に描く。SD以外や事前計算済み列を使う場合は、統計量、計算方法、要約単位を記録する。

```r
crossbar_width_cm <- 0.18

p <- ggplot2::ggplot(
  plot_data,
  ggplot2::aes(x = d13c, y = d15n, group = label)
) +
  ggbothbar::geom_errorbarb(
    fun.errorbar = "sd",
    errorbar_tip_size = crossbar_width_cm,
    linewidth = 0.6
  ) +
  ggbothbar::stat_mean_point(size = 3.7)
```

`errorbar_tip_size`は両方向のcrossbar幅をcmで指定する。値を作図コード上部へ置き、掲載実寸で確認する。

## Epsilonのreference表示

enrichment factorのreference群は平均点として重ねず、原点を中心とするerror boxで表す。error boxは比較群の点とエラーバーより背面に置き、referenceと比較群には同じ種類の不確実性を使う。色やfillはproject規則または選択した専用plot契約に従う。

```r
reference_data <- dplyr::filter(plot_data, type == "reference")
comparison_data <- dplyr::filter(plot_data, type != "reference")

p_epsilon <- ggplot2::ggplot(
  comparison_data,
  ggplot2::aes(x = e13c, y = e15n, group = label)
) +
  ggbothbar::geom_errorbox(
    data = reference_data,
    mapping = ggplot2::aes(x = e13c, y = e15n),
    inherit.aes = FALSE,
    fun.errorbar = "sd",
    alpha = 0.5,
    linewidth = 0.6
  ) +
  ggbothbar::geom_errorbarb(
    fun.errorbar = "sd",
    errorbar_tip_size = crossbar_width_cm,
    linewidth = 0.6
  ) +
  ggbothbar::stat_mean_point(size = 3.7)
```

epsilon計算後のreference群の平均は原点になる。error boxに加えてreferenceの平均点や両方向エラーバーを重ねない。ゼロ線の有無とlayer順は選択したplot契約へ残す。

## 直接ラベル

ラベル位置は群ごとの代表値から作り、オフセット、水平揃え、除外条件をコードへ残す。対話的な手作業だけで位置を変えない。

```r
label_data <- plot_data |>
  dplyr::summarise(
    d13c = mean(d13c, na.rm = TRUE),
    d15n = mean(d15n, na.rm = TRUE),
    .by = label
  ) |>
  dplyr::mutate(
    label_span = diff(range(d13c)),
    label_hjust = dplyr::if_else(
      label_span == 0,
      0.5,
      (d13c - min(d13c)) / label_span
    ),
    label_x = d13c + 0.5 * (1 - 2 * label_hjust)
  )

p + marquee::geom_marquee(
  data = label_data,
  ggplot2::aes(
    x = label_x,
    y = d15n + 0.5,
    label = label,
    hjust = label_hjust
  ),
  size = direct_label_size_pt,
  size.unit = "pt"
)
```

直接ラベルのsizeはptで指定し、theme文字との大小関係を固定する。学名、同位体表記、上付き、permilが保存形式で正しく描画されるか確認する。

## 複数panel

比較する全panelの表示データから共通のx・y limitsとbreaksを作り、同じアスペクト比を使う。panelごとに `fix_limit()` を独立適用して比較尺度をずらさない。異なる範囲が科学的に必要な場合は、比較不能になる範囲をキャプションへ明示する。

縦配置では上段の重複するx軸を省き、下段へ残す。`patchwork::plot_annotation()`で付けるpanel tagと本文の説明順を一致させ、完成した各panelを組み合わせる。一般的な同位体図を、入力契約の異なる原子的composition Skillへ暗黙に渡さない。

## 保存と確認

完成したggplotまたはpatchwork objectは `$save-publication-figure` へ渡す。対象projectのhelperを優先し、同じ完成objectを同じ物理寸法で必要な形式へ保存する。

- delta、epsilon、不確実性が別の量か。
- reference群、epsilon計算単位、NA方針が明示されているか。
- epsilonのreference表示が原点中心のerror boxになっているか。
- 軸の同位体表記、量、単位が正しいか。
- 単一panelは動的軸、比較panelは共通limits、breaks、アスペクト比か。
- 両方向のエラーバーが同じ不確実性を表すか。
- crossbar幅、ラベル位置、オフセット、除外条件を再生成できるか。
- PDFとSVGなどの必要形式を掲載実寸で開き、点、エラーバー、reference、ラベル、panel tagを確認したか。
