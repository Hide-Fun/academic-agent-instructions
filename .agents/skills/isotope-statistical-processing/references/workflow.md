# 同位体データの統計処理：モデル診断・EMM・CLD

## 対象範囲

この手順は、1 projectに限定済みの入力dataを対象とし、ε計算済みの観測値から解析dataを作り、`glmmTMB`または`lm`を適合し、DHARMa診断、`emmeans`、Tukey全対比較、compact letter display（CLD）を作るところまでを対象にする。

次は対象外とする。

- δ・εの計算とデータ正規化
- projectによる抽出、分割、project間比較
- 作図と文字レイヤーの配置
- ファイル保存
- パッケージ関数の内部処理と、明示していない既定値

処理値の正本は `isotope_statistical_processing_params.json` とする。

## 1. 解析デザインを確定する

モデルを実行する前に、JSONの `design_decisions` に残した `AUTHOR_INPUT_NEEDED` を研究デザインに基づいて確定する。

- 独立実験単位は何か。
- 技術反復がある場合、モデル投入前にどう集約するか。
- `plot` は母集団へ一般化するランダムブロックか、観測した区画へ条件付ける固定ブロックか。
- 1観測しかない群を推論対象に含めるか。
- 事前に定めた欠測・除外規則は何か。

plot水準数が少ない場合、ランダム効果分散は不安定になり得るため、単純な「plotが2水準以上なら混合モデル」という自動判定は行わない。

また、ε値は同じplotのreference平均を共有する。この依存性を無視できることが確認されない限り、`lm(response ~ label)`を選ばない。

## 2. 解析集合を作る

次の4応答を別々に扱う。

```text
d13c
d15n
e13c
e15n
```

入力dataは解析対象の1 projectへ事前に限定されているものとし、この手順内ではprojectによる抽出や分割を行わない。各応答の解析dataで `label` と `plot` をfactorにし、JSONの `factor_levels` で順序を固定する。

各モデルの前に次を記録・確認する。

- 解析行数と欠測数
- label別の独立単位数
- plot数
- `label × plot` の観測被覆
- モデル行列のrank
- singleton群の有無

欠測や非有限値があれば自動削除せず、対象行数と理由を確定してから解析dataを作る。モデル関数には `na.action = stats::na.fail` を渡す。

## 3. モデル枝を研究デザインで選ぶ

### `plot`をランダムブロックとして扱う場合

```r
model <- glmmTMB::glmmTMB(
  response ~ label + (1 | plot),
  data = analysis_data,
  family = stats::gaussian(link = "identity"),
  dispformula = ~ 1,
  REML = FALSE,
  na.action = stats::na.fail
)
```

### `plot`を固定ブロックとして扱う場合

```r
model <- stats::lm(
  response ~ plot + label,
  data = analysis_data,
  na.action = stats::na.fail
)
```

### plot内の独立性が確認されている場合

```r
model <- stats::lm(
  response ~ label,
  data = analysis_data,
  na.action = stats::na.fail
)
```

モデル枝は適合前に選ぶ。DHARMaのp値、収束警告、結果の有意性を理由に別枝へ自動切替しない。適合失敗は `review_required` とし、原因を確認する。

交互作用や共変量を追加する場合はJSONを先に変更する。交互作用モデルでは、後段のEMMを `~ label | moderator` のような条件付き比較へ変更する。

## 4. 適合状態を検査する

`glmmTMB`では次を確認する。

- convergence codeが0
- Hessianがpositive definite
- fit warningの有無
- `plot`ランダム効果分散が境界付近にないか

JSONではランダム効果分散 `1e-8` 以下をreview flagとする。このflagだけで観測を削除したり、`lm`へ自動変更したりしない。

`lm`ではモデル行列がfull rankで、aliased coefficientがなく、fit warningがないことを確認する。

## 5. DHARMa診断を実行する

各解析に一意な `analysis_index` を割り当て、seedを `123 + analysis_index` とする。

```r
simulated <- DHARMa::simulateResiduals(
  fittedModel = model,
  n = 1000,
  refit = FALSE,
  plot = FALSE,
  seed = 123 + analysis_index
)
```

同じsimulation objectへ次の4検定を適用する。

```r
DHARMa::testUniformity(simulated, plot = FALSE)
DHARMa::testDispersion(simulated, plot = FALSE)
DHARMa::testOutliers(simulated, plot = FALSE)
DHARMa::testQuantiles(simulated, plot = FALSE)
```

診断の判定水準は0.05とする。ただし、p値が0.05未満でも変換、除外、family変更を自動実行しない。診断結果を `review_required` として、残差パターン、データ分布、研究デザインを確認する。符号を取り得る連続量のGaussianモデルなので、zero-inflation検定は標準手順に含めない。

## 6. 推定周辺平均と全対比較を作る

診断後に採用した同じモデルからEMMを計算する。

```r
emm <- emmeans::emmeans(
  model,
  specs = ~ label,
  type = "response",
  weights = "equal"
)

emm_table <- summary(
  emm,
  infer = c(TRUE, TRUE),
  level = 0.95
)

pairwise_table <- summary(
  emmeans::contrast(
    emm,
    method = "pairwise",
    adjust = "tukey"
  ),
  infer = c(TRUE, TRUE),
  level = 0.95
)
```

EMM表では、エンジンごとの列名を `estimate`, `se`, `df`, `lower_ci`, `upper_ci` に正規化する。

多重比較familyは各response内のlabel全対比較とする。異なる応答変数の間で、同じCLD文字を比較しない。

交互作用がある場合は、周辺主効果だけを比較せず、JSONの `interaction_specs_template` を使って条件別EMMと条件別比較familyを作る。

## 7. CLD文字を作る

EMMと同じTukey補正・有意水準からCLDを作る。

```r
cld_table <- multcomp::cld(
  emm,
  adjust = "tukey",
  alpha = 0.05,
  Letters = letters,
  sort = FALSE
) |>
  as.data.frame() |>
  dplyr::transmute(
    label,
    cld = trimws(.group)
  )
```

`sort = FALSE` とfactor level固定により、文字割当の順序を再現可能にする。`.group` にはpadding空白が含まれるため、結合前に除去する。

同じ文字を共有する群は「指定した有意水準と補正法で差を検出できなかった」ことを表す。群平均が等しいことや同等であることを意味しない。EMM、95%信頼区間、全pairwise tableを統計結果の本体とし、CLDは表示補助として扱う。

## 8. 文字テーブルを結合する

各結果へ次のIDを付ける。

```text
{response}__{model_branch}
```

CLDを作図用dataへ結合するときは、行位置や `label` 単独を使わない。基本キーは次の3列とする。

```text
analysis_id + response + label
```

交互作用の条件別EMMでは、すべての`by`変数をキーへ追加する。結合前に両側でキーの重複がないことを確認し、one-to-one join以外は停止する。

## 9. 完了条件を確認する

- 4応答すべてにdesignに基づくmodel branchが記録されている。
- 使用行数、独立単位、plot数、singleton、欠測・除外が記録されている。
- `glmmTMB`の収束・Hessian、または`lm`のrankが確認済みである。
- 各モデルに同じ設定のDHARMa結果がある。
- EMM、95%信頼区間、Tukey全対比較、CLDが同じ採用モデルから作られている。
- CLDの結合キーが一意で、欠落文字や多対多joinがない。
- CLDだけで結果を解釈せず、効果量・信頼区間・調整済みp値を保持している。
