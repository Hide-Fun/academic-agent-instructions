# 棒グラフ

この文書は、棒グラフ、積み上げ棒グラフ、100% 積み上げ棒グラフを作るときの図種別ルールです。

## 100% 積み上げ棒グラフ

100% 積み上げ棒グラフでは、次を必ず明示してください。

- 分母が何か: sequences、reads、samples、abundance など
- 除外したカテゴリや低頻度カテゴリの扱い
- 各棒の合計が 100% になること
- 絶対量やサンプルサイズを表示する場合の位置

横棒で作る場合は、y 軸側に棒カテゴリ、x 軸側に割合を置きます。長いラベルを扱う場合は、y 軸ラベルの折り返し、入れ子軸、左余白をコード上で調整します。

割合軸は原則として 0% から 100% まで固定します。目盛りは 0%、25%、50%、75%、100% など、読者が構成比を概算しやすい間隔にします。割合軸の切り詰めや軸破断は使わないでください。

## 並び順

棒の並び順は分析上の意味に合わせて固定します。

- 発生段階、時間、処置順などに自然な順序がある場合は、その順に並べる
- 主要な比較がある場合は、対照群や基準群の位置を固定する
- アルファベット順は、明確な理由がない限り使わない

積み上げ部分の表示順は、原則として数値の大きい順にします。複数の棒を比較する場合は、棒ごとに局所的な順序を変えるのではなく、全体合計、基準群、または主張に関わる群の値を使ってカテゴリ順を定義し、コード上で固定してください。棒ごとにカテゴリ順を変えると、同じカテゴリを横方向に追えなくなるため避けてください。

構成比図では、次のいずれかの順序方針をコード上で明示します。

- 全体の多いカテゴリから順に並べる
- 系統、機能群、分類階級など、ドメイン上の階層順に並べる
- 主要カテゴリを先頭に置き、低頻度カテゴリを後ろにまとめる

x 軸を数値にする横向き積み上げ棒グラフでは、ggplot2 の既定の凡例順が、棒内部の左から右への表示順と逆に見える場合があります。書き出し結果で棒内部の順序と凡例順を必ず確認し、必要に応じて `guides(fill = guide_legend(reverse = TRUE))`、`scale_fill_manual(breaks = ...)`、または因子水準の調整で対応してください。

## 階層的カテゴリ軸

添付例のように、棒のカテゴリに「種名 > サンプル ID」「上位群 > 処置群」「分類群 > OTU」のような階層性がある場合は、`legendry::guide_axis_nested()` を使用してください。長いラベルへ階層情報を詰め込むより、軸ガイドとして階層を明示する方が、読者が比較単位を誤読しにくくなります。

横向き棒グラフでは、カテゴリ軸は通常 y 軸なので、`guides(y = "axis_nested")` または `guides(y = legendry::guide_axis_nested(...))` を使います。添付スクリプトのように区切り文字から階層を推定させる場合は、軸ラベルを安定した separator で作り、`key` に同じ separator を指定します。

```r
axis_text_style <- marquee::classic_style(
  body_font = "Arial",
  header_font = "Arial"
)

plot_data <- plot_data |>
  dplyr::arrange(
    factor(higher_group, higher_group_order),
    sample_id
  ) |>
  dplyr::mutate(
    bar_label = glue::glue("{sample_id}_*{higher_group}*"),
    bar_label = factor(bar_label, unique(bar_label)) |>
      forcats::fct_rev()
  )

p <- ggplot2::ggplot(
  plot_data,
  ggplot2::aes(x = value, y = bar_label, fill = fill_label)
) +
  ggplot2::geom_col() +
  ggplot2::guides(
    y = legendry::guide_axis_nested(
      key = "_",
      levels_text = list(
        marquee::element_marquee(
          style = axis_text_style,
          family = "Arial"
        ),
        marquee::element_marquee(
          style = axis_text_style,
          family = "Arial",
          angle = 90
        )
      )
    )
  )
```

## 階層的凡例

添付例のように、凡例側にも「上位カテゴリ > 項目」「機能群 > OTU」「分類群 > 種」のような階層性がある場合は、`legendry::guide_legend_group()` を使用してください。凡例を単なる長いカテゴリ一覧にすると、読者は色を機能群や分類群レベルでまとめて読みにくくなります。

添付スクリプトのように、実装用の fill ラベルへ上位カテゴリを separator 付きで接頭辞として付け、`legendry::key_group_split()` で凡例見出しと項目ラベルへ分割できます。この場合、separator は表示ラベル内で偶然使われにくい文字に固定します。

```r
plot_data <- plot_data |>
  dplyr::arrange(
    factor(category_group, category_group_order),
    category_rank
  ) |>
  dplyr::mutate(
    fill_label = stringr::str_c(category_group, category_label, sep = "_"),
    fill_label = factor(fill_label, unique(fill_label)) |>
      forcats::fct_rev()
  )

fill_levels <- levels(plot_data$fill_label)

legend_text_style <- marquee::classic_style(
  body_font = "Arial",
  header_font = "Arial"
)

p +
  ggplot2::scale_fill_manual(
    name = NULL,
    values = fill_colors[fill_levels],
    breaks = levels(forcats::fct_rev(plot_data$fill_label)),
    drop = FALSE
  ) +
  ggplot2::guides(
    fill = legendry::guide_legend_group(
      key = legendry::key_group_split(sep = "_"),
      ncol = 2
    )
  ) +
  ggplot2::theme(
    legend.text = marquee::element_marquee(
      style = legend_text_style,
      family = "Arial"
    )
  )
```

表示ラベルとグループ定義を完全に分けたい場合は、`legendry::key_group_lut()` を使います。ラベルに separator を埋める方法は簡潔ですが、カテゴリ名そのものに同じ separator が入らないことを確認してください。

凡例ラベルに学名や強調の markdown を含める場合は、`legendry::guide_legend_group()` だけでなく、`marquee::element_marquee()` またはプロジェクトの `marquee_legend_theme()` を併用して凡例文字を描画してください。`guide_legend_group()` は凡例の階層を作るための指定であり、markdown の描画までは保証しません。

横向き積み上げ棒で x 軸を数値にする場合は、通常の凡例と同様に、グループ化した凡例でも棒内部の表示順と凡例順が逆転していないか確認してください。`guide_legend_group()` には通常の `guide_legend(reverse = TRUE)` と同じ調整がそのまま使えないため、必要に応じて `scale_fill_manual(breaks = ...)`、因子水準、または `key_group_split(reverse = TRUE)` を使って順序を明示します。

## 色とカテゴリ数

棒グラフの色は、カテゴリ識別のための符号として使います。装飾的な色分けは避けてください。

添付例のように多数の OTU や分類群を積み上げる場合は、上位カテゴリごとに色相を分け、同じ上位カテゴリ内では明度や彩度の変化で区別します。

確認事項:

- 同じカテゴリは他の図でも同じ色に固定しているか
- 凡例なしでも大まかな上位カテゴリが読めるか
- 低頻度カテゴリをまとめた場合、`Other`、`Rare taxa`、`Unknown` などのラベルと閾値が明示されているか
- グレースケールや色覚多様性の条件で主要な結論が読めるか

低頻度カテゴリをまとめる場合は、閾値と集約方法をキャプションまたは解析メモに残してください。

## 凡例

凡例は、読者が棒の色を逆引きするための主要な情報源です。多数カテゴリの棒グラフでは、凡例設計が図の可読性を大きく左右します。

推奨:

- 凡例タイトルは列名ではなく、変数の意味を表す
- 凡例順は積み上げ順と対応させる
- 上位カテゴリがある場合は、機能群、分類群、由来区分などの見出しで分ける
- 凡例に階層性がある場合は、`legendry::guide_legend_group()` でグループ見出しを表示する
- 学名や属名を含む場合は、可能な範囲で学名部分をイタリック体にする

凡例だけで正確な値を読ませようとしないでください。正確な割合が重要な場合は、補足表やラベル付き表を併用します。

## 線、余白、ラベル

棒の外枠や積み上げ境界線は、隣接カテゴリを分けるために有効ですが、線が太すぎると小さいカテゴリを過大に見せます。細い境界線を使い、極小セグメントでは線がデータより目立たないようにしてください。

ラベルは次を守ります。

- 軸タイトルに変数名と単位または分母を含める
- 100% 積み上げでは `Proportion of sequences` のように比率の対象を明示する
- 群名が長い場合は横棒にするか、折り返しを使う
- タイトル、軸、凡例、キャプションで同じカテゴリ名を使う

図中に割合ラベルを詰め込むのは避けます。セグメントが十分に大きく、比較に必要な値だけを直接ラベルしてください。

## R 実装例

階層的な y 軸と凡例を持つ 100% 積み上げ横棒グラフの基本形:

```r
axis_text_style <- marquee::classic_style(
  body_font = "Arial",
  header_font = "Arial"
)

group_order <- c("Higher group 1", "Higher group 2")
category_group_order <- c("Group A", "Group B", "Group C", "Unknown")

plot_data <- raw_counts |>
  dplyr::filter(value > 0) |>
  dplyr::mutate(
    bar_label = glue::glue("{sample_id}_*{higher_group}*"),
    category_display = dplyr::case_when(
      !is.na(genus) ~ glue::glue("*{genus}* {category_id}"),
      !is.na(family) ~ glue::glue("{family} {category_id}"),
      TRUE ~ category_label
    ),
    fill_label = stringr::str_c(category_group, category_display, sep = "_")
  ) |>
  dplyr::arrange(
    factor(higher_group, group_order),
    sample_id
  ) |>
  dplyr::mutate(
    bar_label = factor(bar_label, unique(bar_label)) |>
      forcats::fct_rev()
  ) |>
  dplyr::arrange(
    factor(category_group, category_group_order),
    category_rank
  ) |>
  dplyr::mutate(
    fill_label = factor(fill_label, unique(fill_label)) |>
      forcats::fct_rev()
  )

fill_levels <- levels(plot_data$fill_label)

p <- ggplot2::ggplot(
  plot_data,
  ggplot2::aes(x = value, y = bar_label, fill = fill_label)
) +
  ggplot2::geom_col(
    position = "fill",
    width = 0.82,
    color = "black",
    linewidth = 0.2
  ) +
  ggplot2::scale_x_continuous(
    labels = scales::percent_format(accuracy = 1),
    breaks = seq(0, 1, by = 0.25),
    expand = ggplot2::expansion(add = c(0, 0.01))
  ) +
  ggplot2::scale_fill_manual(
    name = NULL,
    values = fill_colors[fill_levels],
    breaks = levels(forcats::fct_rev(plot_data$fill_label)),
    drop = FALSE
  ) +
  ggplot2::guides(
    fill = legendry::guide_legend_group(
      key = legendry::key_group_split(sep = "_"),
      ncol = 2
    ),
    y = legendry::guide_axis_nested(
      key = "_",
      levels_text = list(
        marquee::element_marquee(
          style = axis_text_style,
          family = "Arial"
        ),
        marquee::element_marquee(
          style = axis_text_style,
          family = "Arial",
          angle = 90
        )
      )
    )
  ) +
  ggplot2::labs(
    x = "Proportion of sequences",
    y = NULL
  ) +
  ggplot2::theme(
    legend.text = marquee::element_marquee(
      style = axis_text_style,
      family = "Arial"
    )
  )
```

この例では、添付スクリプトと同様に、`bar_label` は y 軸の入れ子構造、`fill_label` は凡例のグループ構造を表す実装用ラベルです。どちらも separator を `legendry` に渡して表示上の階層へ変換します。`category_rank` は、全体合計、基準群、または主張に関わる群で定義したカテゴリ内順位です。

`position = "fill"` を使う場合でも、分母と除外条件をコード上で明確にしてください。集計済み割合を使う場合は、各棒の合計が 1 になることを検査します。

```r
proportion_data |>
  dplyr::group_by(bar_label) |>
  dplyr::summarise(total = sum(proportion), .groups = "drop") |>
  dplyr::mutate(ok = dplyr::near(total, 1))
```

## チェックリスト

- 100% 積み上げの場合、分母、除外条件、低頻度カテゴリの扱いが明示されているか。
- 割合軸が 0-100% に固定され、切り詰めや軸破断がないか。
- 棒と積み上げカテゴリの順序が分析上の意味に沿って固定されているか。
- 積み上げ部分の表示順が、数値の大きい順または明示した基準順になっているか。
- x 軸を数値にする横向き積み上げ棒で、凡例順が棒内部の表示順と逆になっていないか。
- カテゴリ軸に階層性がある場合、`legendry::guide_axis_nested()` で入れ子構造を示しているか。
- 凡例に階層性がある場合、`legendry::guide_legend_group()` でグループ見出しを示しているか。
- 色対応が他の図と一貫しており、凡例順と積み上げ順が対応しているか。
- 集約カテゴリがある場合、ラベル、閾値、集約方法が明示されているか。
- サンプルサイズや絶対量を表示する場合、図中、キャプション、または補足表で位置が揃っているか。
