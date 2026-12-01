# 詳細文書のタスク索引

このディレクトリの文書は、グローバルAGENTSを補う条件付きガイドです。
現在の判断に必要な文書だけを選びます。解決済みの判断について再読込や索引全体の巡回は不要です。

## タスク別の選択

- 論文、主張、研究計画の批判的検討：`{{GLOBAL_DOCS_ROOT}}/academic-stance.md`
- 自律判断、変更権限、検証範囲、安全境界：`{{GLOBAL_DOCS_ROOT}}/decision-safety.md`
- 入力、変換、出力、provenance、成果物の鮮度：`{{GLOBAL_DOCS_ROOT}}/reproducibility.md`
- 複数工程の解析、入口、出口、受け渡し：`{{GLOBAL_DOCS_ROOT}}/analysis-workflow.md`
- 文献、PDF、識別子、証拠表、出典確認：`{{GLOBAL_DOCS_ROOT}}/research-evidence.md`
- commit、push、tag、履歴操作：`{{GLOBAL_DOCS_ROOT}}/git-workflow.md`
- レポート、論文本文、結果と解釈の文章化：`{{GLOBAL_DOCS_ROOT}}/reporting-scientific-writing.md`
- 配色、アクセシビリティ、カテゴリ色：`{{GLOBAL_DOCS_ROOT}}/color.md`
- 論文向けの図表設計、パネル、キャプション：`{{GLOBAL_DOCS_ROOT}}/scientific-figures-tables.md`
- グローバルまたはプロジェクトのAGENTS配線：`{{GLOBAL_DOCS_ROOT}}/codex-instruction-wiring.md`
- Rの入出力や変更の影響をastrで調べる：`{{GLOBAL_DOCS_ROOT}}/astr.md`

## 組み合わせの既定

- 研究解析の実装：`{{GLOBAL_DOCS_ROOT}}/analysis-workflow.md` と `{{GLOBAL_DOCS_ROOT}}/reproducibility.md`
- 文献レビューと証拠表：`{{GLOBAL_DOCS_ROOT}}/research-evidence.md` と `{{GLOBAL_DOCS_ROOT}}/academic-stance.md`
- 論文または報告書：`{{GLOBAL_DOCS_ROOT}}/reporting-scientific-writing.md` に、必要なら `{{GLOBAL_DOCS_ROOT}}/academic-stance.md` を追加する。
- 論文図表：`{{GLOBAL_DOCS_ROOT}}/scientific-figures-tables.md` と `{{GLOBAL_DOCS_ROOT}}/color.md`
- Git操作：`{{GLOBAL_DOCS_ROOT}}/git-workflow.md` だけを開き、安全判断が複雑な場合に `{{GLOBAL_DOCS_ROOT}}/decision-safety.md` を追加する。

## 優先順位

上位の指示とポリシーを最優先とします。
その範囲内で、ユーザーの具体的な依頼、現在の作業対象に近いプロジェクト指示、このグローバル詳細文書の順に具体性を評価してください。
詳細文書同士が衝突した場合は、現在のタスクへ直接対応する文書を優先します。
