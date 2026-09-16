# 研究用Rプロジェクト

このプロジェクトのREADME・既存実装・CI・ユーザーの具体的な依頼を優先する。既存方針と競合しなければ表処理はR/tidyverse、作図はggplot2を使う。

## 作業環境と裁量

生データ、手動キュレーション、利用者の差分を保護する。許可された環境と出力先で、依頼範囲の変更・実行・検証・修正を完了まで進める。同じ入力・操作の承認は再利用し、未確定事項に依存しない作業を継続する。レビューだけの依頼は原本や成果物を更新しない。

## 必要な規則

`research-r-workflow` Skillで、対象プロジェクトの `docs/instruction/` から必要な文書を選ぶ。Skillが未導入でも以下を直接読める。リンク先は自動読込されない。

- Rコード・表変換・Air: `docs/instruction/research-code.md`
- 入出力・seed・再計算: `docs/instruction/reproducibility.md`
- Quarto・共有表: `docs/instruction/quarto-and-tables.md`
- 図表・保存: `docs/instruction/visualization.md`
- PDF/SVG hook: 導入・診断時だけ `docs/instruction/git-pdf-svg-hook.md`

追加の図種別規則は `docs/visualization/README.md`。参照先がない場合は不足と影響を報告し、読めたローカル規約で継続する。

## 完了条件

除外・モデル・変換・seedと出力の対応をコードから追跡できること。変更したコードや成果物を関連する入力で検証し、今回生じた失敗を修正する。検証済みの対象差分は、ユーザーが禁止しない限り原子的にローカルcommitし、結果と未検証事項を報告する。push等の外部変更は依頼・承認された範囲に限る。
