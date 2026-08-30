# 推奨を作るための判断メモ

推奨はユーザーの判断材料であり、承認済み値ではない。分布のヒストグラムだけでfamilyを選ばず、何を観測し、どの過程から生じた値かを確認する。

| 入力・目的 | 初期候補 | 確認する点 |
| --- | --- | --- |
| 成功/失敗の二値、または既知試行数の成功数 | binomial / logit | 実分母、独立性、cluster、過分散の原因 |
| 非負整数の発生件数 | poisson / log | 観測時間/面積等のexposure、offset、mean構造 |
| 過分散のある件数への候補 | nbinom1 または nbinom2 / log | 分散と平均の関係、何を変更するかの根拠 |
| 集計二項のextra-binomial variationへの候補 | betabinomial / logit | 分母を維持できるか、clusterとの区別 |
| 厳密に正の連続応答 | Gamma / log | 0/負値の不在、測定過程、linkが目的に合うか |

`formula`は研究デザインから作る。例の `y ~ treatment + (1 | subject)` を、subject反復が存在しないデータへ一律適用しない。nestedとcrossedを同一視せず、ランダム傾きの必要性や推定可能性も確認する。factorの参照水準と共変量の単位・中心化を記録する。

負の二項1/2やbeta-binomial、dispersion・ZI・priorの追加は、診断後の候補であって自動修正ではない。モデルを変えてp値を小さくすることを目的にしない。

glmmTMBの `dispformula` は対応familyでのみ意味を持つ。二項/Poissonに対する非自明なdispformulaを、効いたふりで受け入れない。`ziformula` は別の0発生過程を表す。`priors=NULL` を基本候補にし、priorを使うなら特に切片と他係数の対象指定・尺度の違いを明示する。

Tukeyは一組の全対比較に対する既定提案。交互作用では、全cell同士の比較と、他因子を固定した単純比較は異なる。EMMの平均化の重み、評価する共変量、conditional/response component、response/link尺度の違いをユーザーに説明する。

## 参照した一次資料

- [glmmTMB model arguments](https://glmmtmb.github.io/glmmTMB/reference/glmmTMB.html)：formula、ZI、dispersion、priorの指定。
- [glmmTMB families](https://glmmtmb.github.io/glmmTMB/reference/nbinom2.html)：family/link、負の二項とbeta-binomial。
- [glmmTMB priors](https://glmmtmb.github.io/glmmTMB/articles/priors.html)：MAP推定とprior対象の指定。
- [DHARMa reference manual](https://florianhartig.r-universe.dev/DHARMa/doc/manual.html)：simulateResidualsと残差診断。公開manualとインストール済み版は異なる場合があるため、利用版の引数も確認する。
- [emmeans comparisons](https://rvlenth.github.io/emmeans/articles/comparisons.html)：全対比較、表示尺度、補正。
- [emmeans quick start](https://rvlenth.github.io/emmeans/articles/AQuickStart.html)：byごとの比較family。
- [emmeans confidence intervals](https://rvlenth.github.io/emmeans/articles/confidence-intervals.html)：EMM区間と対比較区間の補正の違い。
