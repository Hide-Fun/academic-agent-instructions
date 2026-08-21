# AGENTS.md

この文書はリポジトリ全体に適用する最小の入口です。
プロジェクト固有の手順や対象分類群の規約は、必要になった時点で適用範囲に近い文書へ追加します。

Codex が自動的に読み込むのは、起動時に探索した `AGENTS.md` 系の instruction chain です。
ここからリンクする `docs/instruction/` の文書は自動読込されないため、次の順で明示的に開いてください。

## 作業開始時に必ず読む文書

1. 文書の索引と優先順位を確認するため、`docs/instruction/README.md` を開く。
2. 学術的な対話姿勢を確認するため、`docs/instruction/core/academic-assistant-stance.md` を開く。
3. 自律判断の境界を確認するため、`docs/instruction/core/agent-decision-rules.md` を開く。
4. 作業内容に対応する role 文書と詳細ガイドを、README のタスク別索引から選んで開く。
5. リポジトリを変更する場合は `docs/instruction/workflows/repository-workflows.md`、完了前は `docs/instruction/core/quality-checks.md` を開く。
6. commit または push を行う場合は `docs/instruction/workflows/git-workflow.md` を開く。

## 適用範囲と上書き

- ルートのこの文書はリポジトリ全体へ適用する。
- 下位ディレクトリの `AGENTS.md` は、そのディレクトリまたは配下を作業ディレクトリとして Codex を開始した場合に、ルートの指示へ追加される。
- ファイルを下位ディレクトリで編集するだけでは、そのディレクトリの `AGENTS.md` は実行中の instruction chain へ自動追加されない。
- 同じディレクトリに `AGENTS.override.md` がある場合、そのディレクトリの通常の `AGENTS.md` は読み込まれない。
- instruction chain は run または TUI session の開始時に構築されるため、`AGENTS.md` 系を変更した後の確認は新しい run で行う。
- 配置と検証の詳細は `docs/instruction/core/codex-instruction-wiring.md` を参照する。

## 役割別の入口

- 研究コード担当: `docs/instruction/roles/research-code-agent-role.md`
- 可視化・レポート・科学的文章担当: `docs/instruction/roles/reporting-and-writing-role.md`
- リポジトリ実務フロー担当: `docs/instruction/roles/repository-workflow-operator-role.md`
- ドキュメント整理担当: `docs/instruction/roles/documentation-maintainer-role.md`

## 実務フロー別の近道

- 解析ワークフローの入口と出口: `docs/instruction/workflows/analysis-entry-exit-workflow.md`
- 文献・証拠表整理: `docs/instruction/workflows/research-evidence-workflow.md`
- Git commit / push: `docs/instruction/workflows/git-workflow.md`
