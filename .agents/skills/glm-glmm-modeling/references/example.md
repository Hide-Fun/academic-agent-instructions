# 架空データによる実行例

`assets/mock-binomial.csv` は完全に架空の216行。18 block、3 treatment、各組合せ4反復、各行25試行で、beta-binomial型の変動を含むよう生成した。実在する研究結果ではない。生成手順は `scripts/make_mock_data.R` にある。

このデモだけは、事前に定めた架空の確認回答を使い、3段階を通して実行する。実データのユーザー確認を代替しない。データを外部から渡す入口はなく、`--synthetic-example` の明示指定が必要。

```sh
Rscript --vanilla scripts/example_glm_glmm_modeling.R /absolute/path/new-example-output --synthetic-example
```

親ディレクトリだけを先に用意し、指定する出力ディレクトリ自体は存在しない状態にする。既存出力は上書きしない。

1. binomial/logit + blockランダム切片を適合し、summaryとDHARMaの図・検査表を保存。
2. データ生成過程に対応するbetabinomial/logitへ変更して再適合。同じ図・表を再表示し、デモ用のrevision限定承認を作る。
3. treatmentの3群を一つのfamilyとしてemmeans/Tukey比較し、`approved/` にモデルRDS、tidy/EMM/対比較CSV、診断・決定記録を保存。

`step1-dharma.png` と `step2-dharma.png` が対話で提示する図の例。現実の解析では各段階の表示後に停止してユーザーの返答を待ち、デモ用の確認文を流用しない。

## 回帰テスト

```sh
Rscript --vanilla tests/test_preparation.R
Rscript --vanilla tests/test_modeling.R
Rscript --vanilla tests/test_diagnostic_reproducibility.R
```

前処理の入力保存・整数性・明示分母、モデル確認の欠如、変更後の古い確認、step2の省略、モデル改変、保存先の衝突などを検査する。R packageが不足した場合は停止し、自動インストールしない。データを生成・適合するテストは構造検査とは分けて実行する。
