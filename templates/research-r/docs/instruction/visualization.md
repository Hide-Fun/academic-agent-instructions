# Rによる科学可視化

この文書は、`ggplot2`を中心とする論文図表の共通規則を扱います。
図種固有の規則は `docs/visualization/README.md` から該当する文書を一つ選びます。

## 図の選択

- 図が支える問いと主張を先に定める。
- 分布や個体差が重要な場合、平均値だけの棒グラフで隠さない。
- 効果量、方向、不確実性をp値の記号より優先する。
- 比較対象、サンプル数、欠測、除外、単位、変換を読めるようにする。
- 図か表か、本文か補足かを情報の役割に合わせて選ぶ。

## ggplot2の実装

- 既存の作図基盤と競合しなければ`ggplot2`を既定候補とする。
- 実際に使うパッケージはスクリプト冒頭で`library()`により読み込み、読み込み済みのパッケージへ`pkg::fun()`を繰り返さない。
- 表示順、scale、limits、breaks、labels、`na.value`をコードで明示する。
- jitterを使う場合はseedと移動方向を固定する。
- 同じカテゴリの色、形、順序、表示名を図間で揃える。
- 色や表示名を繰り返し使う場合はnamed vectorまたは設定表で管理する。
- `marquee`、`legendry`、`ggtree`などは、必要な表現と既存依存がある場合だけ使う。
- 手作業によるIllustrator、PowerPoint、Wordの修正を再現可能な処理の代用にしない。

## 色とアクセシビリティ

- 名義、順序、連続、発散、周期のデータ型に合うpaletteを選ぶ。
- 連続量へ`rainbow()`やjet系を使わない。
- 赤と緑だけで主要な対比を表さない。
- 色だけに依存せず、形、線種、直接ラベル、facetを併用する。
- グレースケールと色覚多様性の条件で主要な結論が残るか確認する。
- 背景情報は低彩度またはグレーにし、主結果との視覚階層を作る。

## パネル結合

複数の`ggplot`は原則として`patchwork`で結合し、完成した構成を名前付きオブジェクトへ保存します。
`plot_layout()`で幅、高さ、凡例集約を、`plot_annotation()`でパネルタグを明示してください。
全パネルへ共通テーマを適用する場合は、patchworkの`&`演算子を使います。

```r
library(ggplot2)
library(patchwork)

combined_plot <- (
  (p_left | p_right) +
    plot_layout(widths = c(1.2, 1), guides = "collect") +
    plot_annotation(tag_levels = "A")
) &
  theme(legend.position = "bottom")
```

`guides = "collect"`はscaleと凡例の意味が一致する場合だけ使い、集約後の重複、欠落、順序を確認します。

## PDFとSVG

完成図を保存するときは`$save-publication-figure` Skillを使い、このproject-local helper契約を適用します。
Skillを利用できない環境でも、以下のhelper呼出しを実行正本とします。
下流制約がなければ、同じ完成plot objectを同じ全体寸法のPDFとSVGへ保存します。
保存処理は`scripts/figure-output.R`へ集約し、論文図の寸法は`mm`を既定とします。
`save_paper_figure()`はPDFを`cairo_pdf`、SVGを`svglite`で出力し、plot、背景色、寸法、単位を固定します。

```r
source(file.path("scripts", "figure-output.R"))

save_paper_figure(
  plot = combined_plot,
  stem = file.path("results", "figures", "figure_1"),
  width_mm = 170,
  height_mm = 110
)
```

通常の作図コードから`ggsave()`やgraphic deviceを直接呼び出さず、必要な出力仕様はhelper側で管理してください。
投稿先が形式、色空間、フォント、線幅、dpiを指定している場合は、その制約を優先し、helperを明示的に拡張します。
固定寸法や特定フォントをテンプレート全体の既定にはしません。

直接呼び出しの検査は次のコマンドで実行します。

```sh
Rscript scripts/check-figure-output.R --all
```

この検査は既知の関数呼び出しを構文上検出します。
動的に組み立てた呼び出しや出力内容の妥当性までは検証しません。

## 出力確認

- 掲載実寸で文字、線幅、点、余白を確認する。
- PDFとSVGの両方でフォント、italic、bold、透明度、凡例、軸、ラベル欠けを確認する。
- 必要なら一時PNGへrenderして視覚確認し、下流用途がなければGitへ追加しない。
- 複数panelでは軸範囲、パネル順、タグ、余白、本文の説明順を揃える。
- 結合図では、構成全体の寸法、凡例位置、パネル比がPDFとSVGで一致するか確認する。
- captionだけで対象、条件、統計量、不確実性、符号の意味が最低限分かるようにする。

## 表

- 列を比較順に並べ、単位と統計量の定義を示す。
- 丸め方と有効桁数を列ごとに一貫させる。
- 欠測、未測定、非該当、検出限界未満を区別する。
- 画面出力や`summary()`をそのまま出版表にしない。
- XLSXの共有表は `quarto-and-tables.md` を併読する。
