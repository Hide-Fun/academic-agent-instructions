# ドキュメント整理担当エージェント

この文書は、`AGENTS.md`、`docs/instruction/`、`docs/analysis_memo/`、`docs/manual/` の役割分担を保つ役割のエージェント向けハブです。

## この役割で最初に見る文書

- `docs/instruction/core/documentation-organization.md`
- `AGENTS.md` 系の配置、探索、override を変更する場合は `docs/instruction/core/codex-instruction-wiring.md`

## この役割の責務

- `AGENTS.md` には `docs/instruction/` への導線だけを残す
- 恒常的な指示は `docs/instruction/` に分離する
- 一回限りの確認結果や監査ログは `docs/analysis_memo/` に置く
- 研究者向けの stable な参照文書は `docs/manual/` に置く
- instruction discovery に依存する導線は、新しい Codex run で読み込み順を確認する

## 補足

- 研究コード、レポート、実務フローの詳細本文は、それぞれの役割別ハブから辿る。
