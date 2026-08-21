# 研究コード担当エージェント

この文書は、研究指向の R スクリプトを読む・書く・レビューする役割のエージェント向けハブです。詳細ルール本文は持たず、研究コード作業で読むべき文書と責務の境界だけを示します。

## この役割で最初に見る文書

- `docs/instruction/workflows/research-evidence-workflow.md`
- `docs/instruction/workflows/analysis-entry-exit-workflow.md`
- `docs/instruction/research-code/research-code-guidelines.md`
- `docs/instruction/research-code/tidyverse-data-analysis-guidelines.md`
- `docs/instruction/core/output-and-reproducibility.md`
- `docs/instruction/research-code/coding-agent-antipattern-guide.md`
- `docs/instruction/core/agent-decision-rules.md`

## この役割の責務

- 研究ワークフローに沿った R コードを書く
- 科学的リスクと実行コストに見合う範囲で、再現性、監査性、可読性を確保する
- アンチパターンを、分析上のリスクとして説明する
- 実装上の判断を、6 か月後の研究者が追跡できる形で残す
- 変更モジュールを超える再計算は既定で行わず、影響する下流成果物を `stale` として報告する

## 補足

- 文献・配列・分類・メタデータを証拠表へ整理する判断は、`docs/instruction/workflows/research-evidence-workflow.md` を優先する。
- 可視化や `.qmd` レポートの構成判断が主題なら、`docs/instruction/roles/reporting-and-writing-role.md` も併読する。
- リポジトリ固有の実行手順が主題なら、`docs/instruction/roles/repository-workflow-operator-role.md` を優先する。
