# 実行例

同梱のexample_isotope_statistical_processing.Rは架空のデータをメモリ内で作り、モデル適合からemmeans比較までを実行する。実データや元の研究スクリプトは読み込まず、結果ファイルも作らない。

## 合成データで試す

同じscriptsディレクトリにexampleと本体を置く。Rのstats、glmmTMB、DHARMa、emmeans、multcomp、multcompViewが必要。自動インストールはしない。

```sh
Rscript --vanilla scripts/example_isotope_statistical_processing.R --confirm-lm
Rscript --vanilla scripts/example_isotope_statistical_processing.R --confirm-lmm
```

確認flagなしでは停止する。flagは合成例でのモデル選択を表し、実データの研究デザインを確認したことにはならない。

## 実データへの適用

ユーザーにLMを初期候補として提示し、実験単位・反復・ブロックとモデル選択を確認してから、次の構成を解析プロジェクトへコピーする。異なる既存ファイルは上書きしない。

```r
source("scripts/isotope_statistical_processing.R")
design <- isotope_statistical_processing_design()

# ここでユーザーへ確認し、回答を記録する。未確認のままTRUEにしない。
design$model_choice_confirmed <- TRUE
design$model_choice_reason <- "ユーザーが確認した選択理由"
design$experimental_unit <- "ユーザーが確認した実験単位"
design$technical_replicate_policy <- "ユーザーが確認した技術反復の扱い"
design$singleton_policy <- "include"  # 含める判断をした場合
design$exclusion_policy <- "ユーザーが確認した除外規則"
design$within_plot_independence_confirmed <- TRUE  # 独立性を確認した場合

# analysis_dataは一つのproject、準備済みのlabelと数値応答を持つ。
result <- isotope_statistical_processing(
  analysis_data, design,
  label_levels = confirmed_label_order,
  responses = c("d13c", "d15n")
)
result$model_selection
result$model_summary_table
result$contrast_table
```

LMMを選んだ場合はselected_branch="mixed_random_plot"、plot_role="random_intercept"へ変更し、実在するplot列を渡す。独立性確認flagはFALSEでよい。GLMMやランダム傾きなどへ自動拡張しない。

モデル選択・理由を含むdesignと結果は、利用者が指定した保存先・形式で保存する。review_requiredの場合は適合・診断の記録を確認する。
