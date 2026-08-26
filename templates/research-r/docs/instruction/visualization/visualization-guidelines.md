# 可視化実装ガイドライン

この文書は、`ggplot2`を中心とする最終図の実装規則を扱います。
図の選択と共通原則は `docs/instruction/visualization.md`、論文内での役割は `scientific-paper-figure-table-design.md`、配色判断は `color-selection-guidelines.md` を優先してください。

## パネル図の合成

直接比較する図とパネルでは、軸範囲と変換、因子順、カテゴリラベル、色、凡例、facet、注釈を揃えます。
異なるスケールや順序が必要な場合は、違いと理由をコード上で確認できるようにしてください。

似た単独図を複数残すより、比較を支えるパネル図を優先します。
複数の`ggplot`を結合するときは原則として`patchwork`を使います。

- 合成式を名前付きオブジェクトへ代入し、そのオブジェクトを保存する。
- 複雑な`|`と`/`の合成は括弧でグループ化する。
- 列数、相対幅、相対高さ、guide集約を`plot_layout()`で明示する。
- パネルタグは`plot_annotation()`で付け、本文の説明順と一致させる。
- 全パネルへ同じthemeを適用する場合は、`+ theme()`ではなくpatchworkの`&`を使う。
- `guides = "collect"`はscaleと凡例の意味が一致する場合だけ使う。
- guide集約後に凡例の重複、欠落、順序、位置を確認する。

実装例は`docs/instruction/visualization.md`の「パネル結合」を使います。

画像編集ソフトによる結合は、コードで再現できない出版上の制約がある場合に限ります。

## テーマと文字

既存の`scripts/theme.R`があれば共通テーマから始め、プロット固有の上書きを描画コードの近くへ限定します。
各スクリプトで主テーマ、色、ラベル書式を再定義しないでください。

対応するgeomとtheme要素がある場合、文字は`marquee`で描画します。
プロジェクトに`marquee_axis_theme()`、`marquee_legend_theme()`、`element_marquee()`、`geom_tipmarquee()`、`geom_nodemarquee()`があれば、それらを優先します。
軸、凡例、facet、注釈、系統樹ラベルで、学名のitalicと強調markupが書き出し結果へ反映されるか確認してください。
OTUを含む参照ラベルでは、OTU tokenを`**OTU...**`、学名を`***Genus species***`で表します。

`element_text()`は、対象要素が`marquee`に対応しない場合に限ります。
その場合もフォント、サイズ、face、色を共通テーマと揃えます。

`theme()`の`base_size`と`element_text()`、`element_marquee()`の`size`はptです。
一方、`geom_text()`、`geom_marquee()`、`geom_tipmarquee()`、`geom_nodemarquee()`の`size`は、`size.unit`を省略するとmmです。
同じ数値を渡しても同じ実寸にならないため、図中の文字サイズはptを基準とし、文字geomでは`size.unit = "pt"`を必ず明示します。

```r
library(ggplot2)
library(marquee)

figure_text_size_pt <- 9
direct_label_size_pt <- 8

p <- ggplot(plot_data, aes(x = x, y = y)) +
  geom_marquee(
    aes(label = label),
    size = direct_label_size_pt,
    size.unit = "pt"
  ) +
  theme_classic(base_size = figure_text_size_pt) +
  theme(
    axis.title = element_marquee(size = figure_text_size_pt)
  )
```

文字geomのサイズをthemeより小さくする場合も、役割ごとのpt値を名前付き変数へ置き、比率をコードから追跡できるようにします。
`size.unit`を指定できない関数では、その関数が要求する単位を確認し、ptから明示的に変換します。
既定値がthemeへ追従すると仮定しないでください。

## 色、順序、表示名

複数図で使う色、表示名、因子順は、設定表またはnamed vectorで一元管理します。

```r
library(dplyr)
library(ggplot2)
library(here)
library(legendry)
library(marquee)
library(readr)
library(tibble)

category_colors <- read_csv(
  here("config", "category_colors.csv")
) |>
  select(category, hex) |>
  deframe()
```

分析上の順序があるカテゴリをアルファベット順へ任せないでください。
技術的IDと読者向け表示名を分け、本文と関連図で同じ名称を使います。
配色の選択と検証は`color-selection-guidelines.md`に従います。

## 階層的な軸と凡例

上位群と下位群が入れ子になったカテゴリ軸には`legendry::guide_axis_nested()`を使います。
区切り文字から階層を推定させる場合は、表示名に現れない安定した`key`を指定します。
階層ごとの文字は`levels_text`へ`marquee::element_marquee()`を渡して制御します。

```r
guides(
  y = guide_axis_nested(
    key = "_",
    levels_text = list(
      element_marquee(size = 9),
      element_marquee(size = 8, angle = 90)
    )
  )
)
```

階層的な凡例には`legendry::guide_legend_group()`を使います。
表示ラベルと上位群の対応はlookup tableで管理し、色、順序、学名表記を独立して検査できるようにします。
`guide_legend_group()`自体はMarkdown描画を保証しないため、必要なら`marquee::element_marquee()`を併用します。

## スケールと注釈

- 変換、limits、breaks、labels、`na.value`をコード上で明示する。
- 比較を歪める軸切り詰めや変換を黙って使わない。
- 注釈は主要比較、閾値、参照線、解釈上重要な例外に限定する。
- 凡例、注釈、キャプションの役割を重複させない。
- ラベルや矢印がデータを隠す場合は、直接ラベル、facet、表への移動を検討する。

## 探索図と最終図

探索図ではスタイルを簡略化できますが、入力、変換、出力は再現可能にします。
探索図と最終図は出力名またはディレクトリで区別し、下流用途のない診断図を最終成果物へ混ぜないでください。

## 保存と出力確認

幅、高さ、単位、deviceは`scripts/figure-output.R`のhelperで明示します。
最終図は投稿規定の掲載実寸で保存し、下流制約がなければ同じ完成plot objectから同名のPDFとSVGを作ります。
安定した説明的なファイル名と予測可能な出力先を使い、下流用途のない類似版を増やしません。
`save_paper_figure()`の`plot =`へ単独図または完成patchworkを必ず渡し、`ggsave()`の既定のlast plotへ依存しません。
結合図の幅と高さは各panelではなく構成全体の寸法として指定し、PDFとSVGで同じ値を使います。
PDFとSVGの保存には`save_paper_figure()`を使います。
通常の作図コードから`ggsave()`やgraphic deviceを直接呼び出しません。

投稿先が未定の場合の幅の目安は、1カラム80–90 mm、1.5カラム120–140 mm、2カラム160–180 mmです。

PDFとSVGを開き、フォント、italic、bold、透過、凡例、軸、ラベル欠け、パネル間隔、線幅を確認します。
完成patchworkでは、全体寸法、相対幅、相対高さ、パネルタグ、集約凡例も確認します。
必要ならSVGを一時PNGへレンダリングし、確認用PNGは下流用途がない限りGitへ追加しません。
Word、Illustrator、PowerPointでの事後修正を前提にしないでください。

## 図種別ガイド

該当する図種だけを`docs/visualization/README.md`から一つ選んで追加で読みます。
図種別ガイドは、この文書と重複する保存、配色、一般的な可読性規則を繰り返しません。

## 確認項目

- 図が答える問いと比較対象が明確か。
- 軸、順序、色、表示名が関連図で一致しているか。
- パネル構成と凡例集約がコードに残っているか。
- 図種別ガイドの固有条件を満たしているか。
- theme文字をpt、文字geomを`size.unit = "pt"`で指定し、サイズ階層を追跡できるか。
- 掲載実寸のPDFとSVGで文字、線、markup、余白を確認したか。
- 手作業の修正なしで同じ出力を再生成できるか。
