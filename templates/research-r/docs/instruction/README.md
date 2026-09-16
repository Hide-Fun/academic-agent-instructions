# 研究用R指示の索引

このディレクトリの文書は自動読込されません。
`AGENTS.md`と`research-r-workflow`を入口として、現在の判断に必要な文書だけを開きます。

## タスク別索引

| 作業 | 読む文書 |
|---|---|
| Rスクリプト、関数、データ加工 | `research-code.md` |
| 入出力、seed、provenance、成果物 | `reproducibility.md` |
| Quartoレポート | `quarto-and-tables.md` と必要なら `reproducibility.md` |
| 補足表、共有用Excel | `quarto-and-tables.md` |
| ggplot2、論文図表 | `visualization.md` と、必要なら共通詳細文書または図種別Skillを一つ |
| PDFとSVGのGit運用 | `git-pdf-svg-hook.md` |

複数の文書が関係する場合も、現在の判断に直接必要なものへ絞ります。
詳細文書が見つからない場合は未読を明示し、別プロジェクトの同名文書を代用しません。

## 正本の区分

| 内容 | 正本 |
|---|---|
| データ保全、再現性、変更権限、成果物、Git hook | このテンプレートの該当文書 |
| 一般的なR・tidyverse・ggplot2・patchworkの構文とAPI | 入口文書からリンクする公式文書 |
| 図種固有の集計、軸、seed、保存手順 | `docs/visualization/README.md`から案内する個人作成Skill |
| 科学文章、レポート設計、詳細な失敗例 | `reporting/`または`coding-agent-antipattern-guide.md`を作業に必要な場合だけ読む |

外部正本を読めない場合も、ローカル文書に残した安全条件は省略しません。
公式文書の一般解説をこのテンプレートへ再複製せず、project固有の差分だけを追加します。

## 必要な場合だけ読む詳細資料

短い入口文書だけでは判断できない場合は、次から該当する一つを追加で開きます。

- Rコードの構造と抽象化：`research-code/research-code-guidelines.md`
- tidyverseのjoin、欠測、日付、反復処理：`research-code/tidyverse-data-analysis-guidelines.md`
- コードレビューの失敗例：`research-code/coding-agent-antipattern-guide.md`
- R出力とprovenanceの詳細：`core/output-and-reproducibility.md`
- QMDとHTMLの詳細：`reporting/qmd-html-report-guidelines.md`
- レポート構成、科学文章、補足表：`reporting/` 内の該当文書
- ggplot2実装、配色、論文図表：`visualization/` 内の該当文書を一つ

詳細資料はRプロジェクトの参考規則です。
プロジェクトのREADME、CI、投稿規程、既存実装がより具体的な場合は、それらを優先します。
