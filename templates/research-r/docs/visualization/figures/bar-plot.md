# 棒グラフ

この文書は、棒、積み上げ棒、100%積み上げ棒に固有の規則を扱います。
平均値だけの棒を選ぶ前に、分布や個別点を示す図が問いに適するか確認してください。

## 構成比

100%積み上げ棒では、分母、除外カテゴリ、低頻度カテゴリの集約、絶対量またはサンプルサイズの表示位置を明示します。
各棒の合計が1になることを検査し、割合軸は0–100%に固定してください。
割合軸の切り詰めと軸破断は使いません。

```r
proportion_data |>
  dplyr::summarise(total = sum(proportion), .by = bar_id) |>
  dplyr::mutate(ok = dplyr::near(total, 1))
```

長いカテゴリ名では横棒を検討し、割合軸の目盛りを0%、25%、50%、75%、100%などへ固定します。

## 並び順

棒は時間、処置、分類などの意味ある順に並べ、対照群の位置を固定します。
積み上げカテゴリは全体合計、基準群、または主張に関わる群で順位を一度決め、すべての棒で共有してください。
棒ごとに積み上げ順を変えると同じカテゴリを追跡できません。

横向き積み上げ棒では、棒内部の順序と凡例順が逆転していないか書き出し結果で確認します。
必要に応じて因子水準、`scale_fill_manual(breaks = ...)`、`guide_legend(reverse = TRUE)`で揃えます。

## 階層的なカテゴリ

「上位群とサンプル」「分類群とOTU」のような階層は、長い文字列ではなく`legendry`のガイドで示します。

- カテゴリ軸：`guide_axis_nested()`を使い、横棒では通常y軸へ指定する。
- 凡例：`guide_legend_group()`を使い、上位カテゴリを見出しにする。
- 区切り文字を`key`へ使う場合は、実データのラベルに現れない文字を選ぶ。
- 学名や強調markupには`marquee::element_marquee()`を併用する。

```r
p +
  ggplot2::guides(
    y = legendry::guide_axis_nested(key = "_"),
    fill = legendry::guide_legend_group(
      key = legendry::key_group_split(sep = "_"),
      ncol = 2
    )
  )
```

表示ラベルと階層を分離する場合は`legendry::key_group_lut()`を使います。
`guide_legend_group()`では、因子水準、`breaks`、`key_group_split(reverse = TRUE)`のいずれかで積み上げ順と凡例順を明示してください。

## 色、凡例、ラベル

同じカテゴリは関連図で同じ色にします。
カテゴリが多い場合は、上位カテゴリを色相、下位カテゴリを明度または彩度で区別し、階層的凡例を併用します。
`Other`、`Rare taxa`、`Unknown`へまとめる場合は、閾値と集約方法をキャプションまたは解析メモに残してください。

凡例タイトルは列名ではなく変数の意味を示し、凡例順を積み上げ順へ対応させます。
正確な割合は図へ詰め込まず、必要なら補足表を併用します。

棒の外枠と境界線は細くし、小さいセグメントより目立たせません。
軸タイトルには量、単位、または構成比の分母を含めます。
直接ラベルは比較に必要で、十分な面積があるセグメントだけに置きます。

## 最小実装

```r
p <- ggplot2::ggplot(
  plot_data,
  ggplot2::aes(x = value, y = bar_label, fill = fill_label)
) +
  ggplot2::geom_col(
    position = "fill",
    width = 0.82,
    colour = "black",
    linewidth = 0.2
  ) +
  ggplot2::scale_x_continuous(
    labels = scales::percent_format(accuracy = 1),
    breaks = seq(0, 1, by = 0.25),
    limits = c(0, 1)
  ) +
  ggplot2::scale_fill_manual(
    values = fill_colors,
    breaks = fill_order,
    drop = FALSE
  )
```

`position = "fill"`を使う場合も、元の分母と除外条件をコードから追跡できるようにします。

## 確認項目

- 100%積み上げの分母、除外、集約方法が明示されているか。
- 各棒の合計が1で、割合軸が0–100%か。
- 棒と積み上げカテゴリの順序が全体で固定されているか。
- 棒内部と凡例の順序が対応しているか。
- 階層的な軸と凡例を`legendry`で表現しているか。
- 色、表示名、集約カテゴリが関連図と一致しているか。
- サンプルサイズまたは絶対量を別途確認できるか。
