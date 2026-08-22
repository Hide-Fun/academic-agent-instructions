# Tidyverse データ解析ガイドライン

この文書は、tidy data、dplyr、tibble、tidyr、lubridate、arrow を使って研究データを解析するときの考え方と実装ルールをまとめます。

中心命題は、tidyverse の価値は関数名の好みではなく、データの単位、変換、結合、欠測、型、出力をコード上で明示し、研究上の判断を追跡可能にすることにあります。

## 基本哲学

解析コードは、データがどのような観測単位を持ち、どの列がどの変数を表し、どの変換で結論に近づいたかを読めるべきです。

望ましい状態:
- 各列が意味のある変数である
- 各行が明確な観測単位である
- 1 つのセルに複数の値や複数の概念を詰め込まない
- 変換、結合、除外、欠測処理がパイプライン上で見える
- 統計結果や図表出力に対応する入力データを追跡できる

避ける状態:
- 見た目が spreadsheet として便利なだけの wide table を解析の正本にする
- 列名に複数の変数が埋め込まれている
- 結合キーや欠測処理が暗黙のままになっている
- 日付や時刻を character のまま解析する
- 大きな CSV を毎回全読み込みして、処理の境界が見えない

## Tidy Data

tidy data では、変数を列、観測を行、値をセルに置きます。この形にすると、dplyr の `filter()`、`mutate()`、`summarise()`、ggplot2 の aesthetic mapping、統計モデルへの入力が自然につながります。

悪い例:

```r
growth_wide <- tibble::tibble(
  sample_id = c("s1", "s2"),
  height_day_0 = c(10.2, 9.8),
  height_day_7 = c(12.4, 11.1),
  height_day_14 = c(15.0, 13.2)
)
```

この表では、`height` と `day` が列名の中に埋め込まれているため、日数ごとの増加率や図を作るたびに列名処理が必要になります。

良い例:

```r
growth_long <- growth_wide |>
  tidyr::pivot_longer(
    cols = dplyr::starts_with("height_day_"),
    names_to = "day",
    names_prefix = "height_day_",
    values_to = "height"
  ) |>
  dplyr::mutate(day = readr::parse_number(day))
```

tidy 化では、表の形を変えても値の意味を変えないことが重要です。`pivot_longer()` や `pivot_wider()` は、解析しやすい形に直すための操作であり、結果を作る操作ではありません。

## Tibble と型

解析の入口では、`tibble` と `glimpse()` を使って列名、型、値の代表例を確認します。列型は解析上の仮定なので、読み込み時または読み込み直後に明示してください。

推奨:
- ID は数値に見えても character として扱う
- 日付は character のまま残さず `Date` または date-time 型へ変換する
- カテゴリ順が意味を持つなら factor levels を明示する
- list-column は、モデル、ネストデータ、反復結果など必要な場合に限定する

例:

```r
samples <- readr::read_csv(
  "data/samples.csv",
  col_types = readr::cols(
    sample_id = readr::col_character(),
    treatment = readr::col_factor(levels = c("control", "low", "high")),
    collected_on = readr::col_date(format = "%Y-%m-%d"),
    biomass_mg = readr::col_double()
  )
)

dplyr::glimpse(samples)
```

## dplyr パイプライン

dplyr のパイプラインは、解析判断を上から下へ読めるようにするために使います。長い処理を 1 本に押し込むのではなく、レビュー上重要な境界では名前付き中間オブジェクトを残してください。

良い例:

```r
analysis_data <- samples |>
  dplyr::filter(!is.na(biomass_mg)) |>
  dplyr::mutate(
    treatment = forcats::fct_relevel(treatment, "control")
  )

summary_by_treatment <- analysis_data |>
  dplyr::summarise(
    n = dplyr::n(),
    mean_biomass_mg = mean(biomass_mg),
    sd_biomass_mg = stats::sd(biomass_mg),
    .by = treatment
  )
```

ここでは、解析対象データと要約表を分けています。除外後データを別名で保持することで、統計結果や図が何に基づくかを追跡できます。

避けること:
- `filter()`、`mutate()`、`summarise()`、`ggplot()`、保存を 1 本の長いパイプへ詰め込む
- 解析上重要な除外条件を helper 関数の奥へ隠す
- `group_by()` 後の grouping を意図せず後続処理へ残す

## 結合

join は、単なる表の横連結ではなく、研究データ間の対応関係を仮定する操作です。結合前に primary key、foreign key、欠測 key、重複 key、期待する関係を確認してください。

推奨:
- 主キーは `count(key) |> filter(n > 1)` で重複を確認する
- key の欠測を `filter(is.na(key))` で確認する
- `anti_join()` で結合できない行を確認する
- dplyr の `join_by()` と `relationship` を使い、期待する関係を明示する
- many-to-many を許す場合は、なぜ妥当かをコメントで残す

例:

```r
sample_metadata |>
  dplyr::count(sample_id) |>
  dplyr::filter(n > 1)

otu_table |>
  dplyr::anti_join(sample_metadata, by = dplyr::join_by(sample_id))

otu_with_metadata <- otu_table |>
  dplyr::left_join(
    sample_metadata,
    by = dplyr::join_by(sample_id),
    relationship = "many-to-one"
  )
```

避けること:
- key の重複確認なしに `left_join()` する
- many-to-many warning を読まずに無視する
- 同じ列名が表ごとに別の意味を持つのに、そのまま join する
- join によって行数が増減したことを確認しない

## 欠測値

欠測は、単なる邪魔な値ではなく、測定、記録、表構造、解析対象の境界を示す情報です。明示的欠測と暗黙的欠測を区別してください。

- 明示的欠測: セルに `NA` が入っている
- 暗黙的欠測: 本来あるべき行が存在しない

例:

```r
stock_prices <- tibble::tibble(
  year = c(2020, 2020, 2020, 2020, 2021, 2021, 2021),
  quarter = c(1, 2, 3, 4, 2, 3, 4),
  price = c(1.88, 0.59, 0.35, NA, 0.92, 0.17, 2.66)
)

stock_prices_complete <- stock_prices |>
  tidyr::complete(year, quarter)
```

この例では、2020 年第 4 四半期の `price = NA` は明示的欠測であり、2021 年第 1 四半期は行自体がない暗黙的欠測です。`complete()` は、暗黙的欠測を明示的欠測に変換し、監査しやすくします。

欠測処理の原則:
- `NA`、`0`、`not detected`、`below detection limit`、`not applicable` を混同しない
- `drop_na()` は、除外する理由が明確な場合だけ使う
- `replace_na()` で `0` に置換するのは、欠測が本当にゼロを意味する場合だけにする
- `pivot_longer(values_drop_na = TRUE)` は、構造上発生した不要な欠測を落とす場合に限る
- 欠測処理後のサンプル数を表やメモに残す

## 日付と時刻

日付と時刻は、できるだけ単純な型で保持します。日付だけで足りるなら `Date` を使い、時刻やタイムゾーンが解析に必要な場合だけ date-time を使います。

推奨:
- ISO 8601 形式なら読み込み時に date / datetime として読む
- 非標準形式は `readr::col_date()`、`readr::col_datetime()`、または `lubridate::ymd()` などで明示的に parse する
- 年、月、日が別列なら `lubridate::make_date()` を使う
- 時刻を扱う場合は timezone を明示する

例:

```r
field_records <- readr::read_csv(
  "data/field_records.csv",
  col_types = readr::cols(
    sample_id = readr::col_character(),
    collected_on = readr::col_date(format = "%Y-%m-%d"),
    collected_at = readr::col_datetime(format = "%Y-%m-%d %H:%M:%S")
  )
)

phenology <- raw_phenology |>
  dplyr::mutate(
    observed_on = lubridate::make_date(year, month, day)
  )
```

避けること:
- `"2026/5/1"` のような文字列を character のまま比較する
- timezone の違いを無視して date-time を比較する
- 日付の表示形式と日付の値を混同する

## Arrow と大きなデータ

CSV は人間が読みやすく、交換形式として有用ですが、大きなデータの反復解析には非効率です。巨大な CSV や繰り返し読む派生データでは、parquet と arrow を検討してください。

Arrow / parquet が有用な場合:
- CSV が大きく、毎回の読み込みが解析時間を支配している
- 列型を保存したい
- フィルタや集計を先に行い、必要な結果だけ R に持ち込みたい
- partition により、よく使う subset を効率よく読みたい

例:

```r
large_dataset <- arrow::open_dataset("data/derived/observations_parquet")

summary_by_year <- large_dataset |>
  dplyr::filter(year >= 2020, taxon_group == "fungi") |>
  dplyr::summarise(
    n_records = dplyr::n(),
    mean_value = mean(value, na.rm = TRUE),
    .by = year
  ) |>
  dplyr::collect()
```

原則:
- `collect()` は、filter / select / summarise で小さくしてから呼ぶ
- parquet へ変換する場合は、元 CSV、変換スクリプト、列型、partition 変数を記録する
- parquet は人間が直接読めないので、必要に応じて確認用の小さな CSV や schema メモを残す
- 100MB を超える CSV は、`docs/instruction/core/output-and-reproducibility.md` の大容量ファイル方針も確認する

## Column-wise 操作

複数列に同じ処理を適用する場合は、`across()` を使います。`mutate_if()`、`summarise_at()`、`*_all()` のような古い scoped variants を新規コードで使わないでください。

例:

```r
numeric_summary <- analysis_data |>
  dplyr::summarise(
    dplyr::across(
      dplyr::where(is.numeric),
      list(
        mean = \(x) mean(x, na.rm = TRUE),
        sd = \(x) stats::sd(x, na.rm = TRUE)
      ),
      .names = "{.col}_{.fn}"
    ),
    .by = treatment
  )
```

注意:
- grouping variables は `across()` の対象から外れる
- 新しく作った列を同じ `summarise()` 内の後続 `across()` が拾わないよう、対象列を明示する
- 出力列名は `.names` で安定させる

## Row-wise 操作

`rowwise()` は、行ごとに異なる入力を持つ処理や list-column を扱うときに有用ですが、通常のベクトル化処理より遅くなりやすいです。行ごとの合計や平均には、まず `rowSums()`、`rowMeans()`、`pick()` などのベクトル化された方法を検討してください。

推奨:

```r
scores <- scores |>
  dplyr::mutate(
    total = rowSums(
      dplyr::pick(dplyr::starts_with("score_")),
      na.rm = TRUE
    )
  )
```

`rowwise()` を使ってよい例:

```r
model_results <- nested_data |>
  dplyr::rowwise(sample_group) |>
  dplyr::mutate(
    model = list(stats::lm(response ~ predictor, data = data)),
    result = list(broom::tidy(model))
  ) |>
  dplyr::ungroup()
```

原則:
- `rowwise()` を使ったら、後続処理の前に `ungroup()` する
- 行ごとの数値要約では、可能なら `rowSums()` / `rowMeans()` を使う
- list-column を作る場合は、その list が何を表すか列名で明示する

## 出力

tidyverse で作った統計結果や要約表は、下流のレポートや supplementary table が読みやすい tidy table として保存します。

- 反復した統計結果は、反復単位を表す列を持つ 1 枚の CSV にまとめる
- 出力前に `select()` で列順を明示する
- `write_excel_csv()` を既定の CSV 出力に使う
- `.xlsx` supplementary table は、保存済み CSV を再ロードして作る

例:

```r
test_results |>
  dplyr::select(dataset_id, response, comparison, method, estimate, statistic, p.value) |>
  readr::write_excel_csv("results/tables/test_results.csv")
```

## 参考

- <https://r4ds.hadley.nz/data-tidy.html>
- <https://r4ds.hadley.nz/joins.html>
- <https://r4ds.hadley.nz/missing-values.html>
- <https://r4ds.hadley.nz/datetimes.html>
- <https://r4ds.hadley.nz/arrow.html>
- <https://dplyr.tidyverse.org/articles/rowwise.html>
- <https://dplyr.tidyverse.org/articles/colwise.html>

## チェックリスト

- 解析対象の観測単位は明確か。
- 列名に複数の変数や値が埋め込まれていないか。
- join 前に key の重複、欠測、不一致を確認したか。
- 欠測は `NA`、`0`、not detected、not applicable と区別されているか。
- 日付や時刻は character ではなく適切な型になっているか。
- 大きな CSV を繰り返し読む場合、parquet / arrow を検討したか。
- 複数列への同一処理は `across()` で明示されているか。
- `rowwise()` は本当に必要か。ベクトル化された代替を検討したか。
- 統計結果や要約表は、反復単位を列として持つ tidy table として保存されているか。
