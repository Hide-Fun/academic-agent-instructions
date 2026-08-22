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

## PDFとSVG

下流制約がなければ、同じplot objectをPDFとSVGへ保存します。

```r
save_figure <- function(plot, stem, width, height) {
  ggplot2::ggsave(
    filename = paste0(stem, ".pdf"),
    plot = plot,
    width = width,
    height = height,
    units = "in",
    device = grDevices::cairo_pdf
  )
  ggplot2::ggsave(
    filename = paste0(stem, ".svg"),
    plot = plot,
    width = width,
    height = height,
    units = "in",
    device = svglite::svglite
  )
}
```

投稿先が形式、色空間、フォント、線幅、dpiを指定している場合は、その制約を優先します。
固定寸法や特定フォントをテンプレート全体の既定にはしません。

## 出力確認

- 掲載実寸で文字、線幅、点、余白を確認する。
- PDFとSVGの両方でフォント、italic、bold、透明度、凡例、軸、ラベル欠けを確認する。
- 必要なら一時PNGへrenderして視覚確認し、下流用途がなければGitへ追加しない。
- 複数panelでは軸範囲、パネル順、タグ、余白、本文の説明順を揃える。
- captionだけで対象、条件、統計量、不確実性、符号の意味が最低限分かるようにする。

## 表

- 列を比較順に並べ、単位と統計量の定義を示す。
- 丸め方と有効桁数を列ごとに一貫させる。
- 欠測、未測定、非該当、検出限界未満を区別する。
- 画面出力や`summary()`をそのまま出版表にしない。
- XLSXの共有表は `quarto-and-tables.md` を併読する。
