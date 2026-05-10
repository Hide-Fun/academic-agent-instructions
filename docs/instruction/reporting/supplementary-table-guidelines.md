# Supplementary table 作成ガイドライン

この文書は、出版用または共同研究者への共有用 `.xlsx` として supplementary table を作成するためのルールです。

## 位置づけ

Supplementary table の `.xlsx` は、人が確認・共有しやすいように整形した成果物です。解析の一次出力や唯一の表データとして扱わないでください。

- 機械可読な一次出力は `.csv` として別に保存する。
- `.xlsx` は、保存済み `.csv` を再度ロードして作成する。
- `.xlsx` 作成ステップで、集計、データ行の抽出・除外、結合、分析結果を変える並べ替えなどを新規に行わない。
- `.xlsx` 作成ステップで行う処理は、列名、列順、シート分割、表示書式、固定行、Excel AutoFilter、列幅調整に限定する。

`.xlsx` を作る段階で必要な表が足りない場合は、上流の解析スクリプトで `.csv` を生成し、その `.csv` を読み直して workbook を作成してください。

## Workbook と sheet

特定の結論を示すひとまとまりの結果は、1 つの workbook にまとめ、関連する詳細表を複数 sheet に分けます。

- 同じ結論を支えるモデル要約、対比較、サンプル数、除外一覧は同じ workbook に置く。
- 互いに独立した結論や解析対象は、無理に 1 workbook にまとめない。
- 1 sheet に複数の独立した表を詰め込まない。
- sheet 名は短く安定した名前にし、Excel で使えない文字や長すぎる名前を避ける。

## 書き出し

`.xlsx` の書き出しには `openxlsx` を使います。既定の体裁は次の通りです。

- フォントは `LINE Seed Sans` を使う。
- 1 行目を固定する。
- ヘッダー行の Excel AutoFilter を ON にする。
- 列幅を自動調整する。
- ヘッダー行を太字にする。

体裁は装飾ではなく、共同研究者が列を確認し、Excel 上で絞り込みや並べ替えを行いやすくするための最低限の書式です。

## 実装例

この例では、すべての sheet を保存済み `.csv` から読み直して workbook を作ります。

```r
csv_paths <- list(
  "Model summary" = "results/tables/model_summary.csv",
  "Pairwise contrasts" = "results/tables/pairwise_contrasts.csv",
  "Sample counts" = "results/tables/sample_counts.csv"
)

wb <- openxlsx::createWorkbook()
openxlsx::modifyBaseFont(wb, fontName = "LINE Seed Sans", fontSize = 10)

header_style <- openxlsx::createStyle(
  fontName = "LINE Seed Sans",
  textDecoration = "bold"
)

for (sheet_name in names(csv_paths)) {
  table_data <- readr::read_csv(csv_paths[[sheet_name]], show_col_types = FALSE)

  openxlsx::addWorksheet(wb, sheetName = sheet_name)
  openxlsx::writeData(
    wb,
    sheet = sheet_name,
    x = table_data,
    withFilter = TRUE,
    headerStyle = header_style
  )
  openxlsx::freezePane(wb, sheet = sheet_name, firstActiveRow = 2)
  openxlsx::setColWidths(
    wb,
    sheet = sheet_name,
    cols = seq_along(table_data),
    widths = "auto"
  )
}

openxlsx::saveWorkbook(
  wb,
  file = "output/spreadsheet/supplementary_table_s1.xlsx",
  overwrite = TRUE
)
```

## 避けること

- 解析中のオブジェクトから直接 `.xlsx` を作る。
- `.xlsx` 作成スクリプト内で新しい分析結果を計算する。
- Excel 上の手作業を前提にした仕上げを行う。
- 共有用 `.xlsx` だけを残し、対応する `.csv` を残さない。
- 無関係な結果を 1 つの workbook にまとめる。
