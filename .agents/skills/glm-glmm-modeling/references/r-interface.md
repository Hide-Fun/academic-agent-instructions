# R実行インターフェース

projectへ配置する編集可能なスクリプトが必要なら、[実データ用雛形](project-template.md)を初期化する。以下は関数を直接呼び出す場合のインターフェース。

必要なpackageはglmmTMB、DHARMa、emmeans、broom.mixed、digest、jsonlite。導入は自動で行わない。関数ファイルを対象projectへコピーする場合は、既存の異なるファイルを上書きせず、コピーした版を解析スクリプトとともに管理する。

```r
source("scripts/glm_glmm_preparation.R")
source("scripts/glm_glmm_modeling.R")
```

以下の `user_answer_*` は実際のユーザー回答を呼出側で設定する変数であり、架空の確認文を代入してはいけない。

## 必要な場合のみ前処理

```r
data <- prep_binomial_counts(data, successes = "successes", trials = "trials")
# 実分母の列と割合の単位を確認した場合のみ:
# data <- prep_binomial_proportions(data, "percent", "actual_trials", scale = "percent",
#                                  conversion_confirmed = TRUE,
#                                  decision_note = user_answer_preparation)
# 二値試行を承認された単位に集計する場合のみ:
# data <- aggregate_binomial_trials(data, "outcome", by = c("subject", "treatment"),
#                                  aggregation_confirmed = TRUE,
#                                  decision_note = user_answer_preparation)
```

割合からの導出値に実質的な端数があれば停止する。浮動小数点の表現誤差だけを正規化し、観測値を整数へ丸めて帳尻を合わせない。集計後の行を独立な実験単位と見なせるかは別の科学的判断である。

## Step 1

モデル式は例であり、ユーザーが確認したものへ置換する。対話で合意したfactor水準、offsetと解析行を準備してから確認を結びつける。

```r
spec1 <- glm_glmm_spec(
  formula = "cbind(successes, failures) ~ treatment + (1 | subject)",
  family = "binomial", link = "logit",
  ziformula = "~0", dispformula = "~1", priors = NULL
)
confirmation1 <- glm_glmm_confirm(
  list(spec = spec1, data = data), note = user_answer_step1, confirmed = TRUE
)
# 図用の新規ディレクトリを排他的に作り、既存の図を上書きしない。
plot_dir1 <- .glm_glmm_fresh_directory("new-step1-plots")
grDevices::png(file.path(plot_dir1, "dharma.png"), width = 1200, height = 600, res = 120)
candidate1 <- glm_glmm_step1(data, spec1, confirmation1,
                           seed = 1, n_sim = 250,
                           checkpoint_dir = "new-step1-checkpoint")
grDevices::dev.off()
```

`candidate1$model` が実モデル、`candidate1$revision` が対象revision。summaryと診断を表示して対話を停止する。checkpointの `candidate.rds` を `readRDS()` して別のR呼出へ引き継げる。自分が作成した信頼できるcheckpointだけを読み、ユーザーの未確認モデルを承認済みとして扱わない。

## Step 2

診断に基づく変更案を説明し、回答後にspecを作る。変更なしの判断でもこの段階で再適合する。

```r
spec2 <- spec1  # 維持もユーザー判断。変更する場合はglm_glmm_spec()で再構成する。
confirmation2 <- glm_glmm_confirm(
  list(spec = spec2, data = data), note = user_answer_step2,
  confirmed = TRUE, revision = candidate1$revision
)
plot_dir2 <- .glm_glmm_fresh_directory("new-step2-plots")
grDevices::png(file.path(plot_dir2, "dharma.png"), width = 1200, height = 600, res = 120)
candidate2 <- glm_glmm_step2(candidate1, spec2, confirmation2, data = data,
                           seed = 1, n_sim = 250,
                           checkpoint_dir = "new-step2-checkpoint")
grDevices::dev.off()
# 上記の結果をユーザーへ表示し、返答を待つ。次の行を続けて自動実行しない。
approval <- glm_glmm_approve(candidate2, list(
  confirmed = TRUE, note = user_answer_model_ok, revision = candidate2$revision
))
```

承認前に式・データ・実モデルが変わった場合、既存確認を使い回せない。統計的な診断上の注意と、収束や診断実行自体の失敗を区別する。

## Step 3

```r
comparison <- glm_glmm_comparisons(
  specs = "treatment", by = NULL, at = list(),
  scale = "response", component = "cond", adjust = "tukey", weights = "equal", level = .95,
  multiplicity_scope = "within_by"
)
confirmation3 <- glm_glmm_confirm(
  comparison, note = user_answer_comparisons, confirmed = TRUE, revision = candidate2$revision
)
result <- glm_glmm_step3(candidate2, approval, comparison, confirmation3,
                         output_dir = "new-approved-analysis")
```

`at` に評価する共変量の値を指定できる。指定名は選択componentの実際のreference gridに照合し、誤記や対象外の変数は無視せず停止する。比較用gridは承認候補に保存した解析表から作り、モデルの捕捉環境に残る別の `data` を再取得しない。既定の `multiplicity_scope="within_by"` では `by` の各層が別familyになる。層内比較の集合をまとめて補正する場合は `multiplicity_scope="across_by"` とTukey以外の承認済み補正法（例: Holm）を指定する。これは異なる層同士の対比較を追加する操作ではない。`component="cond"` はZIも含めた周辺平均と同じではないので、対象を確認する。

主な保存ファイルは `model.rds`（実モデル）、`model-tidy.csv`、`emmeans-estimates.csv`、`emmeans-pairs.csv`。tidy表はbroom.mixedのconditional/ZI係数・ランダム効果パラメータを含む。使用版のbroom.mixedが出力しないdispersion係数はglmmTMBのfixef/vcovからWald形式で補い、`component` と `source` 列で由来とlog-dispersion尺度を区別する。その他に承認候補・決定記録・summary・DHARMa結果・session情報を残す。`COMPLETE` は全出力の完了印であり、診断の科学的妥当性の保証ではない。

ランダム効果パラメータの信頼区間は未計算としてNAを保存する。固定効果と分散パラメータの区間を別々に処理し、分散パラメータの区間をランダム効果SDへ誤対応させない。診断図は保存済み検定表のp値を使用し、描画時にoutlier bootstrapを再実行しない。

出力ディレクトリは新規にする。既存のパスを渡すと停止する。checkpointやRDSには入力データやモデル環境が含まれるため、非公開データのGit追加や外部送信を自動化しない。

Step 2 はseedとsimulation数を省略すると直前の値を引き継ぐ。同一条件の有効なfit・診断は再利用し、結果を提示して新revisionを作る。条件変更時は再推定する。診断上の理由で再推定する場合は `refit_reason = "具体的な理由"` を渡す。`candidate$provenance` と最終 `decision-record.json` の `computation` に再利用／再推定の理由と出所を記録する。再利用でも最終承認は新しいstep2 revisionに結び付ける。
