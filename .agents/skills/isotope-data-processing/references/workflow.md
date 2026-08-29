# 同位体データ処理：ε計算と群要約

## 対象範囲

この手順は、読み込み済みdata frameから同位体列を整え、referenceを定義し、`project × plot` 内でεを計算して群要約を作るところまでを対象にする。

次は対象外とする。

- ファイルの読み込みと保存
- 統計モデル、検定、多重比較
- 作図
- 使用関数の内部処理と、明示していない既定値

処理値の正本は `isotope_data_processing_params.json` とする。

## 1. 必須列を確認する

ε計算には次の列を使う。

- `project`
- `plot`
- `label`
- `d13c`
- `d15n`

群要約も作る場合は、`c_concentration_mmol_g` と `n_concentration_mmol_g` を追加で必要とする。既存の `type`、`e13c`、`e15n` は再計算して上書きする。

`project` と `plot` の組合せごとにreferenceが存在し、referenceの `d13c` と `d15n` が有限の数値であることを計算前に検証する。条件を満たさない群は処理を停止し、`NaN`を生成したまま続行しない。

## 2. 列名と文字列を正規化する

次の順序を固定する。

```r
normalized <- input_data |>
  janitor::clean_names() |>
  dplyr::mutate(
    dplyr::across(tidyselect::where(is.character), stringi::stri_trans_nfkc),
    dplyr::across(tidyselect::where(is.character), stringr::str_squish)
  )
```

NFKC正規化の後に、文字列の前後空白と連続空白を整理する。reference判定は正規化後の `label` に対して行う。

## 3. reference profileを選ぶ

同時に混ぜず、JSONの `active_reference_profile` で1系統を選ぶ。

### 独立栄養植物基準

Figure 7型のδ・ε図にはこのprofileを使う。行の事前抽出は行わない。

```r
type = dplyr::if_else(
  label == "Autotrophic plants",
  "reference",
  "target"
)
```

### ペロトン基準

`project %in% c(1, 2)` に限定し、`label` が大文字小文字を区別して `peloton` を含む行をreferenceにする。

```r
peloton_data <- normalized |>
  dplyr::filter(project %in% c(1, 2)) |>
  dplyr::mutate(
    type = dplyr::if_else(
      stringr::str_detect(label, "peloton"),
      "reference",
      "target"
    )
  )
```

同じ `project × plot` に複数のpelotonラベルがある場合は、それらを一つのreference集合として扱う。

## 4. `project × plot` 内でεを計算する

選択したprofileの全行を `project` と `plot` でグループ化する。各同位体について、同じ群のreference算術平均を各観測値から引く。

\[
\varepsilon^{13}\mathrm{C}_i
=
\delta^{13}\mathrm{C}_i
-
\operatorname{mean}(\delta^{13}\mathrm{C}_{\mathrm{reference}})
\]

\[
\varepsilon^{15}\mathrm{N}_i
=
\delta^{15}\mathrm{N}_i
-
\operatorname{mean}(\delta^{15}\mathrm{N}_{\mathrm{reference}})
\]

R処理は次の形にする。

```r
enriched <- typed_data |>
  dplyr::group_by(project, plot) |>
  dplyr::mutate(
    reference_d13c = mean(d13c[type == "reference"], na.rm = FALSE),
    reference_d15n = mean(d15n[type == "reference"], na.rm = FALSE),
    e13c = d13c - reference_d13c,
    e15n = d15n - reference_d15n
  ) |>
  dplyr::ungroup() |>
  dplyr::select(-reference_d13c, -reference_d15n)
```

reference行にも同じ式を適用する。各reference観測のεが個別に0になるのではなく、各 `project × plot` におけるreference群のε平均が0になる。

欠損は除外しない。referenceのδ値に欠損があれば、その群を事前検査で停止させる。

## 5. 群要約を作る

ε付加後の全行を `project × label × type` で要約する。`plot` は要約キーに含めないため、複数plotの観測がここでプールされる。

対象変数は次の6列である。

- `c_concentration_mmol_g`
- `n_concentration_mmol_g`
- `d13c`
- `d15n`
- `e13c`
- `e15n`

```r
isotope_summary <- enriched |>
  dplyr::summarise(
    dplyr::across(
      c(
        c_concentration_mmol_g,
        n_concentration_mmol_g,
        d13c, d15n, e13c, e15n
      ),
      list(mean = mean, sd = stats::sd),
      .names = "{.fn}_{.col}"
    ),
    .by = c(project, label, type)
  )
```

`mean()` と `sd()` はともに `na.rm = FALSE` とする。`sd()` は標本標準偏差であり、1観測だけの群では `NA` になる。`n` はこの要約表には追加しない。

## 6. 完了条件を確認する

- 選択したprofile内で、処理前後に行の欠落や重複がない。
- `e13c` と `e15n` に `NaN` がない。
- 各 `project × plot` のreference群で、ε平均の絶対値が `1e-10` 以下である。
- 要約表のキー `project × label × type` が一意である。
- 1観測群の `sd_*` が `NA` である。

群要約は記述統計であり、plot間の階層構造を考慮したモデル推定値ではない。推論と文字付与には、別の統計処理仕様を使う。
