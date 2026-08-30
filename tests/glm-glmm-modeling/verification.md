# GLM / GLMM統合の検証記録

検証日: 2026-08-30。対象は [glm-glmm-modeling](../../.agents/skills/glm-glmm-modeling/SKILL.md)。実在研究の入力は使用せず、すべて架空データで実行した。

## 結果

旧15入口を1個の対話型Skillへ統合し、次を確認した。

| 検査 | 実行結果 |
| --- | --- |
| `tests/test_preparation.R` | PASS: 成功数・分母、割合からの明示的変換、二値試行集計、不正値・未承認操作の拒否 |
| `tests/test_modeling.R` | PASS: 6 family、固定・ランダム効果、offset、ZI・dispersion・prior、承認ゲート、RDS再読込、比較、保存先保護 |
| `tests/test_diagnostic_reproducibility.R` | PASS: Poisson GLMと二項GLMMで同一seedの残差・検定表が一致、乱数状態を復元、図は保存済みp値を使用 |
| 統合関連Pythonテスト | 8件PASS: GLM/GLMM 5件と既存同位体統合3件 |
| `scripts/check-skills.sh` | PASS: 個人Skill74件、既存Pythonテスト97件、固定仕様46件のquick_validateとcontract_test |
| 一時環境の個人Skillリンク管理 | PASS: 74件を検出、既存正規リンク1件を維持、73件を配置。衝突するディレクトリ・ファイルを退避し、74件検証、再導入の不変性、rollback後の完全復元、正本の不変性を確認 |
| `scripts/check-global-distribution.sh` | PASS: 生成AGENTS 5,793 bytes、詳細文書11件、参照11件 |
| skill-creatorのquick_validate | PASS |
| 新規対話の独立演習 | 3ケースで確認待ち、Poissonへの無効なdispersion指定、一括Tukeyの扱いを確認 |
| 独立コードレビューの再現テスト | 下記の共変量名・捕捉環境データの2問題を再現後、修正版で解消を確認 |

Rテストは配置後の正本でも実行した。全構造検査ではRの個人profileを読み込まず、Python bytecodeは一時ディレクトリへ出力した。パッケージのインストール、実グローバル環境の変更、外部送信、元研究の再実行はしていない。

## 合成例の保存結果

[example-results](example-results/) に初回・更新後のsummaryと診断図、準備済み架空CSVを保存した。[approved](example-results/approved/) にはStep 3が生成した13ファイルを保持する。Git保存用にテキストの行末空白だけを除去し、数値・RDS・CSV・画像は変更していない。途中checkpointはここでは重複保存せず、実行例スクリプトで再生成できる。

- 216行、18 block、3 treatment、各行25試行。生成seed=104。
- Step 1: `cbind(successes, failures) ~ treatment + (1 | block)`、binomial/logit。
- Step 2: 同じ式のbetabinomial/logit。`ziformula=~0`、`dispformula=~1`、priorなし。
- DHARMa: 各250 simulations、seed=1、refit=FALSE。outlier bootstrapは100回。
- Step 3: treatmentの3全対比較、conditional response尺度、equal weights、Tukey、信頼水準95%。EMM本体の区間は無補正。

| 診断 | Step 1 | Step 2 |
| --- | ---: | ---: |
| dispersion statistic | 1.484430 | 1.013337 |
| dispersion p | 0.008 | 0.816 |
| uniformity p | 0.056426 | 0.941776 |
| outlier bootstrap p | 0.020 | 0.940 |

この例の更新は、既知の架空データ生成過程に対応する事前設定であり、p値による自動モデル選択ではない。診断の非有意性から真のモデルや研究上の妥当性を保証しない。

最終EMMはcontrol=0.327、low=0.448、high=0.538。logitリンクの対比較は平均差ではなくオッズ比として保存される。ランダム切片SD=0.3407306402、beta-binomialのlog-dispersion係数=2.9121642492。保存モデルはRDSから再読込して予測・revision検査に使用できる。

最終モデルrevision:

```text
323e3932883497ea3665b7166dba66e21c4bb54478da9a2e886e38aaa5a9137a
```

![Step 1 DHARMa diagnostics](example-results/step1-dharma.png)

![Step 2 DHARMa diagnostics](example-results/step2-dharma.png)

## 検証中に見つけて修正した点

1. `broom.mixed`の固定効果・ランダム効果を同時に区間付きtidy化すると、この実行環境では分散パラメータの区間がランダム効果SDへ誤対応した。別々にtidy化し、ランダム効果の区間は未計算のNAと明記した。固定効果・分散係数はfixef/vcov、SDはVarCorrと独立照合する回帰テストを追加した。
2. DHARMaの既定描画がoutlier bootstrapを再実行し、保存表と図のp値が変わり得た。診断全体の乱数状態を管理し、描画は保存済み表を使う。再現性テストと画像の目視確認を実施した。
3. emmeansが未知の`at`名を無警告で無視した。選択componentのreference gridに指定名を照合し、出力前に拒否する。`log(x)`のモデルに対する`at=list(x=...)`も検証した。
4. モデルの捕捉環境にある`data`が変化すると、承認済み解析表と異なる値で比較され得た。`ref_grid(..., data=candidate$data)`で承認対象に固定した。独立再検証では、環境側のxを10増やしてもEMMはA=5.20350044、B=12.94170965のまま一致し、未修正相当の対照ではA=204.04393804、B=507.48096029へ変わることを確認した。

既存出力の上書き、承認なしのStep 3、Step 1からの直接承認、古いrevisionの再利用、通常の式・解析表・係数・分散共分散行列の変更は拒否される。Tukeyの層別familyと全層一括Holmを区別し、Holmのp値補正と区間に実際に使われたBonferroni補正を別々に記録する。

## 環境と対象版

R 4.6.0、macOS aarch64。主要package: glmmTMB 1.1.14、DHARMa 0.4.7、emmeans 2.0.3、broom.mixed 0.2.9.7、broom 1.0.12、digest 0.6.39、jsonlite 2.0.0。詳細は [session-info.txt](example-results/approved/session-info.txt)。

| 対象 | SHA256 |
| --- | --- |
| `scripts/glm_glmm_modeling.R` | `676c4de932cce43394fc06bd20602495f7f504053762dec7e981b5e08013d1c4` |
| `scripts/glm_glmm_preparation.R` | `57a11db225671e5d5df2336bb5743bf619ecb4706220ef5ee88794ff0cd1ac87` |
| `assets/mock-binomial.csv` | `cba0f91f2f850052dbe80e723536ed046ff09a803b944508ec75cc5785076acf` |
| `tests/test_modeling.R` | `ce0c5369dec1dcf47506bfbf79549b3646f23a9381e8405acc6d7e8669d5e8d1` |
| `tests/test_diagnostic_reproducibility.R` | `8a90003d08f917bc19e0301ba13d1fde7e3328a0cad3aa312251e0ea54191933` |

## 制限・未実施

- ユーザー確認flagは呼出側が記録するもので、本人の認証機構ではない。実運用では必ず実際の返答を待つ。
- 全family/link/ZI/ランダム効果/priorの組合せを網羅した試験ではない。別のR・package版やWindows実行、旧glht/blmeとの数値互換性、実研究の科学的妥当性は未検証。
- ランダム効果の信頼区間と完全なBayesian posteriorは出力しない。prior付き推定はglmmTMBのMAP/罰則付き推定として扱う。
- 旧15入口の実体は統合時に退避し、Git履歴と移行記録に由来を保持した。過去の受入台帳・manifests、同位体Skill、無関係な`tmp/`は変更していない。
- この作業ではグローバルリンクを追加しない。通常セットアップの対象には新Skillが含まれるが、実グローバル環境での導入と新しいCodex runでの検出は別途確認する。
