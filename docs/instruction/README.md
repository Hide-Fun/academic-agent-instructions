# Instruction documents

このディレクトリは、このリポジトリでエージェントが読む恒常的な指示を階層化して管理します。

これらの Markdown 文書は Codex の instruction discovery による自動読込の対象ではありません。
ルート `AGENTS.md` の作業開始手順に従い、担当 role と作業内容に対応する文書を明示的に開いてください。

## 読む順序

1. `AGENTS.md` で入口を確認する。
2. この README でカテゴリと優先順位を確認する。
3. 作業内容に対応するカテゴリの文書を読む。
4. より具体的な文書がある場合は、具体的な文書を優先する。

## タスク別の索引

- Codex の instruction discovery、下位 `AGENTS.md`、`AGENTS.override.md`: `docs/instruction/core/codex-instruction-wiring.md`
- 学術的な対話姿勢、批判的検討: `docs/instruction/core/academic-assistant-stance.md`
- 自律判断、依頼範囲、段階的検証: `docs/instruction/core/agent-decision-rules.md`
- 出力、再現性、provenance: `docs/instruction/core/output-and-reproducibility.md`
- 文書の配置と導線: `docs/instruction/core/documentation-organization.md`
- 完了前の品質チェック: `docs/instruction/core/quality-checks.md`
- リポジトリ作業の順序: `docs/instruction/workflows/repository-workflows.md`
- 解析スクリプトの入口、出口、受け渡し: `docs/instruction/workflows/analysis-entry-exit-workflow.md`
- 文献、PDF、証拠表: `docs/instruction/workflows/research-evidence-workflow.md`
- commit、push、GitHub 実務: `docs/instruction/workflows/git-workflow.md`
- R コードと関数設計: `docs/instruction/research-code/research-code-guidelines.md`
- コードレビューのアンチパターン: `docs/instruction/research-code/coding-agent-antipattern-guide.md`
- Tidyverse データ解析: `docs/instruction/research-code/tidyverse-data-analysis-guidelines.md`
- レポート構成: `docs/instruction/reporting/reporting-guidelines.md`
- QMD ベースの HTML レポート: `docs/instruction/reporting/qmd-html-report-guidelines.md`
- 科学的文章: `docs/instruction/reporting/scientific-writing.md`
- Supplementary table: `docs/instruction/reporting/supplementary-table-guidelines.md`
- 可視化: `docs/instruction/visualization/visualization-guidelines.md`
- 論文図表デザイン: `docs/instruction/visualization/scientific-paper-figure-table-design.md`
- 科学論文向けの色選択: `docs/instruction/visualization/color-selection-guidelines.md`

## 優先順位

指示が衝突する場合は、次の順で優先してください。

1. ユーザーの明示的な依頼
2. 現在の作業対象に近い、またはより具体的な指示
3. 役割別ハブより、詳細ガイド
4. 汎用ルールより、タスク固有ルール

ただし、ユーザーの明示的な依頼であっても、次の制約は上書きしないでください。

- 機密情報、認証情報、非公開データを露出させる操作
- 著作権上問題のある資料の Git 管理や再配布
- 破壊的なファイル操作、履歴改変、force push
- 外部に見える GitHub 操作
- 研究結果の再現性、provenance、証拠強度を損なう省略

例外的に指示から逸脱する場合は、逸脱理由、影響範囲、未実行の確認項目を会話または作業メモに残してください。

## カテゴリ

- **`core/`**：学術的な対話姿勢、判断ルール、再現性、文書配置、品質チェック。
- **`roles/`**：役割別の入口。
- **`workflows/`**：リポジトリ運用、解析の入口と出口、Git、文献と証拠表整理。
- **`research-code/`**：R コード規約、アンチパターン。
- **`reporting/`**：レポート、QMD/HTML、科学的文章。
- **`visualization/`**：可視化、論文図表デザイン。

## 参考にした構造

- [OpenAI Codex の AGENTS.md 仕様](https://learn.chatgpt.com/docs/agent-configuration/agents-md): project root から作業ディレクトリまでの instruction chain を構築し、近いディレクトリの指示を後から結合する。
- Diataxis: 目的別に文書を分け、参照文書と手順文書を混ぜない。
- Google Developer Documentation Style Guide: project-specific な指示を一般スタイルより優先する。

## リリース

- `v1.2`: OpenAI Codex の instruction discovery に合わせ、明示的に読む文書、下位 instruction の適用範囲、override と検証方法を分離した。
- `v1.1`: 学術的な対話姿勢、段階的検証、解析ワークフローの入口と出口、手動キュレーションの正本管理、構造化データ抽出の監査、安全な GitHub 本文送信、共有 bibliography の扱いを追加した。
- `v1.0`: 研究コード、出力再現性、レポート、可視化、図種別ガイド、Tidyverse データ解析、科学論文向け色選択を含む初期安定版の instruction set。

## 品質チェック

実行コマンドと未実行時の扱いは `docs/instruction/core/quality-checks.md` を参照してください。
