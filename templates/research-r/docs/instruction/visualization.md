# Rによる科学可視化

この文書は、論文図表の共通規則と参照先を示す入口です。
一般的な`ggplot2`のAPIは[公式reference](https://ggplot2.tidyverse.org/reference/)を正本とし、ここでは研究上の判断とproject-local契約だけを定めます。

## ローカルで保持する条件

- 図が支える問いと主張を先に定め、効果量、方向、不確実性をp値の記号より優先する。
- 比較対象、サンプル数、欠測、除外、単位、変換を追跡可能にする。
- 分布や個体差が重要な場合、平均値だけの棒グラフで隠さない。
- 表示順、scale、limits、breaks、labels、`na.value`をコードで明示する。
- 同じカテゴリの色、形、順序、表示名を図間で揃える。
- 色だけに依存せず、形、線種、直接ラベル、facetを併用する。
- 投稿規程、既存theme、依存package、対象projectのREADMEをテンプレートの例より優先する。
- Illustrator、PowerPoint、Wordによる手修正を、再現可能な作図処理の代用にしない。

## ggplot2の文字

- 軸、凡例、タイトル、キャプション、タグ、ファセットなど、表示するテーマの文字要素は `marquee::element_marquee(family = "Arial")` で設定する。テーマ変更後も各要素で設定が有効か確認する。
- データラベルと注記には `marquee::geom_marquee(family = "Arial")` を使う。ggtreeのtipラベルとnodeラベル（支持値を含む）には、利用可能ならそれぞれ `ggbipartite::geom_tipmarquee(family = "Arial")` と `ggbipartite::geom_nodemarquee(family = "Arial")` を使う。専用レイヤーが使えない場合は、樹の描画座標に `marquee::geom_marquee(family = "Arial")` で配置する。
- 描画環境でArialが使えることを確認し、フォントや必要なパッケージが不足する場合は報告する。実寸の出力で斜体・太字、文字の欠け、ラベル位置を確認する。

## パネルと保存

複数の`ggplot`は、既存の作図基盤と競合しなければ`patchwork`で結合します（APIは[patchwork公式ガイド](https://patchwork.data-imaginist.com/articles/guides/layout.html)を参照）。パネル順、軸、scale、カテゴリ順、全体寸法、凡例の意味を揃え、完成した構成を名前付きobjectへ保存します。

完成図の保存は `scripts/figure-output.R` の `save_paper_figure()` を実行正本とし、plot、背景色、全体寸法、単位、出力先を明示します。下流制約がなければ同じ完成objectからPDFとSVGを作り、通常の作図コードから `ggsave()` やgraphic deviceを直接呼びません。

直接保存の構文検査は次を使います。

```sh
Rscript scripts/check-figure-output.R --all
```

この検査は既知の関数呼出しを検出しますが、動的な呼出しや出力内容の妥当性までは保証しません。

## 出力確認

- 掲載実寸で文字、線幅、点、余白、パネル比を確認する。
- PDFとSVGでフォント、italic、bold、透明度、凡例、軸、ラベル欠けを確認する。
- 色覚多様性とグレースケールでも主要な比較が残るか確認する。
- captionだけで対象、条件、統計量、不確実性、符号の意味が最低限分かるようにする。
- 必要なら一時PNGへrenderし、下流用途がなければGitへ追加しない。

表の設計とXLSX共有は `quarto-and-tables.md` を参照します。
