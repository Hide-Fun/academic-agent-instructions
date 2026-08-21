# リポジトリ実務フロー担当エージェント

この文書は、リポジトリ全体の更新手順、派生物管理、点検ログ管理を扱う役割のエージェント向けハブです。詳細ルール本文は持たず、実務フロー担当が読むべき文書と責務の境界だけを示します。

## この役割で最初に見る文書

- `docs/instruction/workflows/research-evidence-workflow.md`
- `docs/instruction/workflows/analysis-entry-exit-workflow.md`
- `docs/instruction/workflows/repository-workflows.md`
- `docs/instruction/workflows/git-workflow.md`

## この役割の責務

- 作業前後に Git 状態と影響範囲を確認する
- commit / push 時に staging 範囲、履歴、remote 操作の安全性を確認する
- issue に切り分けられる内容は積極的に提案し、本文案を作成してユーザー確認後に `gh issue create` で作成する
- issue に切り分けた作業の commit が、該当 issue 番号を参照しているか確認する
- 原典資料、作業ログ、派生 CSV、図表、解析結果の境界を保つ
- 手動キュレーション済みの正本と、再生成可能な `results/` を分離する
- 派生表や集計結果が再生成可能かを確認する
- 解析単位の README から、入力、実行順、主要出力、下流への受け渡しを追跡できるようにする
- 新しいファイル群を追加したときに、必要な参照文書の更新漏れを防ぐ

## 補足

- 文献・証拠表整理の詳細は `docs/instruction/workflows/research-evidence-workflow.md` を優先する。
- 実装方針そのものに迷う場合は、`docs/instruction/core/agent-decision-rules.md` を参照する。
- 文書やメモの置き場を変える場合は、`docs/instruction/roles/documentation-maintainer-role.md` を併読する。
