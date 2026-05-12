# QMD ベース HTML レポートガイドライン

この文書は、Quarto の `.qmd` を一次ソースとして保守し、HTML を読者が読む、比較する、操作するための最終成果物として最適化するための詳細ガイドです。

レポート全体の問い、構成、図表選択は `docs/instruction/reporting/reporting-guidelines.md` を優先してください。文や段落レベルでの主張の強さ、因果表現、不確実性の書き方は `docs/instruction/reporting/scientific-writing.md` を優先してください。

## 基本方針

`.qmd` は編集、レビュー、再生成のためのソースです。

```text
report.qmd -> report.html / report.pdf
```

HTML は読者向けの生成物です。原則として HTML を直接編集せず、`.qmd`、データ、画像、補助スクリプトを修正して再レンダリングしてください。

HTML/PDF は情報密度、視覚的明瞭性、共有性、双方向的操作、複数データソースの統合に強い一方、差分がノイズになりやすくレビューしにくい形式です。このリポジトリでは、QMD レポートは `.qmd` だけを Git 管理対象とし、QMD から生成される HTML/PDF は `.gitignore` で除外します。

## HTML/PDF 公開前チェック

HTML/PDF を共有、公開、納品、アーカイブする前に、次を確認してください。

- 表示コードに認証情報、ローカル絶対パス、未公開データの断片が含まれていないか。
- `embed-resources: true` により、非公開画像、PDF 由来素材、巨大データ、著作権上扱いに注意が必要な素材を埋め込んでいないか。
- `code-tools` や `echo` により、読者に見せる必要のない処理、パス、コメントが露出していないか。
- `.qmd`、入力データ、補助スクリプトから再生成できる状態を保っているか。
- 共有・公開する生成物は Git 管理ではなく、納品先、公開先、またはアーカイブ先で管理する必要があるか。

## 冒頭の設計

HTML レポートは情報量が多くなりやすいため、冒頭で読者が何を判断すべきかを明示してください。

推奨構成:

```markdown
# Title

## Executive Summary

## What to look at first

## Key findings

## Recommendations

## Details
```

研究・技術レポートの冒頭には、少なくとも次を置いてください。

- 結論
- 根拠
- 限界または不確実性

読者が長い本文、図表、ウィジェットを探索してから主張を復元しなければならない構成は避けてください。

## 見出しとナビゲーション

HTML レポートの見出しは、単なる内容名ではなく、読者の問いとして機能するように書いてください。

避ける例:

```markdown
## HTML
## Markdown
## Token
```

望ましい例:

```markdown
## HTML はどの場面で Markdown を上回るか
## Markdown を残すべき場面はどこか
## トークン増加は実務上どの程度問題になるか
```

HTML は探索的に読まれるため、見出しは目次、検索、再読のためのナビゲーションです。

## 情報の分割

長い文章を 1 つの節へ詰め込まず、読者がスキャンできる単位に分けてください。

短い要点には Quarto の callout を使えます。

```markdown
::: {.callout-note}
## Key point
ここに要点を書く。
:::
```

複数の視点や詳細レベルを切り替える場合は、`panel-tabset`、`layout`、折りたたみ、または比較表を検討してください。ただし、隠した情報が結論の根拠になる場合は、隠しすぎないでください。

## 比較の表現

複数の対象、手法、仕様、データセットを比較する場合は、原則として散文だけでなく表を使ってください。

```markdown
| 観点 | Method A | Method B | コメント |
|---|---|---|---|
| 速度 | 高い | 中程度 | A は軽量 |
| 精度 | 中程度 | 高い | B は安定 |
| 再現性 | 低い | 中程度 | A は乱数依存が強い |
```

研究・分析レポートでは、単なる比較表ではなく、主張、根拠、限界を隣接させる形式を標準候補にしてください。

```markdown
| 主張 | 根拠 | 限界・反例 |
|---|---|---|
| HTML は高密度表現に向く | 表、CSS、SVG、JS を統合できる | 機械処理には JSON/YAML の方が適する場合がある |
| Markdown は軽量で保守しやすい | 差分が読みやすい | 複雑な可視化には弱い |
```

表が大きい場合は、HTML 出力の用途に応じて `gt`、`DT`、`reactable`、`kableExtra`、`flextable`、`htmltools` などを使ってください。

## Callout の使い分け

重要度と意味を視覚的に区別するため、callout の役割を一貫させてください。

| 表現 | 用途 |
|---|---|
| `note` | 補足、背景、読み方 |
| `tip` | 推奨、実務上の助言 |
| `warning` | 注意点、制約、一般化の限界 |
| `important` | 結論に影響する重要事項 |
| `caution` | 誤用、危険な解釈、未検証事項 |

例:

```markdown
::: {.callout-tip}
## Recommendation
最終的に推奨する方針を書く。
:::

::: {.callout-warning}
## Limitation
前提条件や注意点を書く。
:::

::: {.callout-important}
## Critical issue
見落とすと結論が変わる問題を書く。
:::
```

見た目の強さで根拠の弱さを覆い隠してはいけません。強い callout は、結論や判断に実質的に影響する場合に限ってください。

## 図解とフロー

次の情報は、文章だけで説明しないでください。

- データフロー
- 分析パイプライン
- エージェントの作業フロー
- モデル比較
- 依存関係
- 意思決定プロセス
- 実験条件の分岐

保守性を優先する場合は、まず Mermaid を検討してください。

````markdown
```{mermaid}
flowchart LR
  A[QMD source] --> B[Render]
  B --> C[HTML report]
  C --> D[Reader review]
```
````

より細かい図が必要な場合だけ、SVG や専用の図生成コードを使ってください。

図の直後には、原則として読み方を添えます。

```markdown
**読み方**: 左から右へ処理が進む。赤いノードは失敗時の分岐を示す。
```

図は説得力を過大に見せることがあるため、図の読み方、前提、限界を本文から切り離さないでください。

## インタラクティブ要素

JavaScript ウィジェットやインタラクティブ表は、操作が判断に影響する場合に使ってください。

使うべき場面:

- フィルタが必要な大きな表
- 複数条件で結果を比較する
- パラメータ変更で出力が変わる
- 読者が項目を並べ替える
- 詳細を折りたたむ必要がある
- ダッシュボード的な探索が必要である

避けるべき場面:

- 結論が固定されている
- 印刷や PDF 化が主用途である
- 読者が静的に確認するだけで足りる
- 再現性が重要だが、UI 操作が記録されない

インタラクティブ要素の前後には、必ず静的な要約を添えてください。

```markdown
この表では、手法 B が平均精度では最も高い。ただし、データセット 3 では手法 C が上回る。
```

結論をウィジェット内だけに埋め込むと、検索、引用、再読、レビューが難しくなります。

## コード表示

HTML レポートでは、コード全文を貼るより、読者が確認すべき部分を示してください。

````
```{r}
#| echo: true
#| eval: false
fit <- lm(y ~ x + z, data = df)
```
````

このコードで重要なのは、`z` を共変量として入れている点である、というように、コードの読みどころを本文で明示してください。

実行用コードと説明用コードは分けます。裏方の読み込み、整形、描画準備は原則として隠し、読者に検証してほしいコードだけ `echo: true` にしてください。

````
```{r}
#| label: load-data
#| message: false
#| warning: false
#| echo: false
```
````

重要な分析上の前提を隠しチャンクの中だけに置いてはいけません。前提、除外条件、モデル仕様、感度分析の有無は本文または表から追跡できる必要があります。

## 批判的表現

主要結果には、限界または代替説明を隣接させてください。

対象になる留保:

- サンプルサイズの限界
- 測定バイアス
- 交絡要因
- 外的妥当性の制約
- 再現性リスク
- 代替説明
- 感度分析の不足

```markdown
::: {.callout-warning}
## Interpretation caveat
この結果は、サンプルが特定条件に偏っている可能性があるため、一般化には注意が必要である。
:::
```

確実なことと推測は、視覚的にも文章上も区別してください。

| 種別 | 推奨表現 |
|---|---|
| 観察事実 | 通常本文、表、図キャプション |
| 推論 | `note` または明示的な解釈段落 |
| 仮説 | `warning` または別セクション |
| 推奨 | `tip` |
| 未検証事項 | `caution` または Open questions |

## AGENTS.md と説明資料の分離

`AGENTS.md` は、エージェントが守る最小限の命令文書として短く保ってください。HTML 化の主対象ではありません。

推奨構成:

```text
AGENTS.md                  # 短く明確な命令
docs/agent-guide.qmd       # 詳細説明のソース
docs/agent-guide.html      # 人間向け HTML
```

`AGENTS.md` には命令だけを書きます。

```markdown
- MUST run `<project-test-command>` before finalizing backend changes.
```

QMD/HTML の説明資料には、そのルールが必要な理由、失敗例、例外条件、代替案を書いてください。

| 文書 | 役割 |
|---|---|
| `AGENTS.md` | エージェントが守る最小ルール |
| QMD/HTML guide | 人間が理解し、改善するための詳細資料 |

## 推奨テンプレート

HTML を主出力にする `.qmd` は、次を出発点にしてください。実際の `title`、テーマ、出力形式、埋め込み設定は、提出先や共有方法に合わせて調整します。

````markdown
---
title: "HTML Report Title"
format:
  html:
    toc: true
    toc-depth: 3
    number-sections: true
    code-fold: true
    code-tools: true
    theme: cosmo
execute:
  echo: false
  warning: false
  message: false
embed-resources: true
---

# Executive Summary

::: {.callout-tip}
## Main conclusion
ここに最重要結論を書く。
:::

## Key findings

| Finding | Evidence | Caveat |
|---|---|---|
|  |  |  |

## What this report is for

このレポートが支援する判断を書く。

## Background

必要最小限の背景を書く。

## Analysis

### Question 1

分析結果を書く。

::: {.callout-warning}
## Limitation
この結果の限界を書く。
:::

### Question 2

分析結果を書く。

## Comparison

| Option | Strength | Weakness | Best use case |
|---|---|---|---|
|  |  |  |  |

## Workflow

```{mermaid}
flowchart LR
  A[Input] --> B[Analysis]
  B --> C[HTML report]
  C --> D[Decision]
```

**読み方**: 左から右へ、入力、分析、HTML レポート、意思決定の順に進む。

## Recommendations

::: {.callout-important}
## Recommended action
推奨方針を書く。
:::

## Open questions

- 未検証事項 1
- 未検証事項 2

## Appendix

詳細、コード、追加表、補足図。
````

## 最終チェック

QMD ベース HTML レポートを確定する前に、以下を確認してください。

- `.qmd` が一次ソースとしてレビュー可能か。
- HTML を直接編集していないか。
- 冒頭に結論、根拠、限界があるか。
- 比較は表、流れは図、注意点は callout で表現されているか。
- インタラクティブ要素には静的要約があるか。
- 主要結果の近くに限界、代替説明、再現性リスクがあるか。
- 図には読み方が添えられているか。
- 重要な分析上の前提が隠しコードだけに埋もれていないか。
- HTML の見た目が、根拠の弱さや未検証事項を隠していないか。
