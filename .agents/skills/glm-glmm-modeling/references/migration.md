# GLM・GLMM Skillの統合

2026-08-30のユーザー依頼により、固定効果GLM、GLMM、二項データの前処理、診断、多重比較を `glm-glmm-modeling` の一つの対話プロセスへ統合した。

## 廃止する独立入口

| 旧Skill | 統合後の責務 |
| --- | --- |
| `fixed-effect-binomial-count-model-analysis` | 二項GLMの候補提示・確認・適合 |
| `gamma-log-fixed-effect-model-analysis` | Gamma GLMの候補提示・確認・適合 |
| `poisson-log-fixed-effect-model-analysis` | Poisson GLMの候補提示・確認・適合 |
| `beta-binomial-mixed-count-model-analysis` | ベータ二項GLMMの検討・適合 |
| `gamma-log-random-intercept-model-analysis` | Gamma GLMMの検討・適合 |
| `nested-random-intercept-binomial-count-model-analysis` | 二項GLMMの反復・入れ子構造の確認 |
| `penalized-binomial-mixed-model-sensitivity-analysis` | priorの必要性と内容を確認する感度解析 |
| `poisson-mixed-count-model-analysis` | Poisson GLMMの検討・適合 |
| `random-intercept-binomial-count-model-analysis` | 二項GLMMの検討・適合 |
| `zero-inflated-binomial-mixed-model-analysis` | ゼロ過剰構造の検討・適合 |
| `binomial-count-role-preparation` | 成功数・失敗数・分母の役割確認 |
| `binomial-denominator-count-preparation` | 分母から算出する二項カウントの妥当性確認 |
| `grouped-binomial-trial-aggregation` | 観測単位を保つ二項試行の集計 |
| `binomial-zero-inflation-diagnostic-audit` | 適合モデルに対するDHARMa診断 |
| `factorial-cell-tukey-contrast-analysis` | 採用モデルに対するemmeans多重比較 |

元の研究スクリプト、データ、既存の同位体Skillは変更していない。[migration-provenance.json](migration-provenance.json) は旧15パッケージの受入tree hash、元manifestのhash、`source_provenance.json` の内容とhashを保持する。研究コードやデータの複製ではない。過去の受入台帳とmanifestsは当時の静的仕様の記録として凍結し、現在の配布一覧とは分ける。

## 意図した仕様変更

1. Step 1では実験単位・反復・応答の尺度を確認し、`formula`、`family`、`link` の推奨案と理由を示す。ユーザーの確認後に基礎モデルを適合し、`summary(mod)` と `DHARMa::simulateResiduals()` の結果を示す。推奨案を確認済み設定として自動採用しない。
2. Step 2では診断を踏まえ、過分散への対応、`dispformula`、`ziformula`、priorの有無と内容を再確認する。確認された変更だけを反映してモデルと診断を再表示する。ユーザーがそのモデルを明示的に承認するまでStep 3へ進まない。診断p値だけによる自動モデル選択はしない。
3. Step 3では比較対象・比較family・尺度を確認し、`emmeans` による多重比較を行う。調整法は適用可能なpairwise比較の `tukey` を既定候補とする。採用モデルのRDS、`broom::tidy` または `broom.mixed::tidy` のCSV、emmeans結果CSVを保存する。

標準エンジンは固定効果・混合効果とも `glmmTMB` とし、対応するpriorも同エンジンの契約で扱う。旧 `blme` のprior指定や `glht` の独立呼出しをそのまま実行する互換層は設けない。推定法・prior・比較familyが異なる可能性があるため、旧モデルの係数やp値との数値的一致は保証しない。必要なモデル条件が未対応なら、黙って別モデルへ変換せず停止して選択肢を確認する。

旧Skillの未確定パラメータを自動で埋めたり、旧designへ確認済みflagを追加したりしない。前処理のみ・fitのみ・外部モデルの比較のみで終わる旧入口とは呼出契約が異なる。今回統合した15件以外の解析Skillと、LM/LMMを中心とする `isotope-statistical-processing` は維持する。

## 配布と既存リンク

新しい正本は `.agents/skills/glm-glmm-modeling/` に置き、通常の個人Skillセットアップで検出する。原子的な固定仕様46件のactive indexへは追加しない。歴史的な受入台帳から廃止Skillを復活させない。

この統合だけではグローバル環境を変更しない。旧15件を既にグローバル導入している場合は、実際の対象・リンク先・利用者変更を調べて別途整理する。リンク管理は正本に存在しない旧名を自動削除しないため、再セットアップだけで旧リンクが片付くとは限らない。利用者の実体ファイルや異なるリンクを無断で削除せず、必要な置換は退避・復元できる形で行う。導入後の検出は新しいCodex runで確認する。
