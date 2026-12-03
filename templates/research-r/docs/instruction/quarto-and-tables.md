# Quartoレポートと共有表

この文書は、Quartoレポート、解析表、supplementary tableを扱います。

## Quarto

- `.qmd`を変更する前に、既存のYAML、format、freeze、execute設定、参照文献、拡張機能を確認する。
- 本文の主張と計算を分離せず、値と図表を可能な範囲でコードから生成する。
- chunk labelは一意で役割が分かる名前にする。
- 重い解析をrender時に暗黙に再実行しない。
- cacheやfreezeを使う場合は、入力変更後に古い結果が残る条件を確認する。
- HTML、PDF、Wordのどれを正本にするかは既存プロジェクトまたは依頼に従う。
- Quartoが未導入の場合、依頼なしに導入せず、render未実行として報告する。

renderを求められた場合は、対象formatを限定して実行し、警告、欠落参照、図表の見切れを確認します。

```sh
quarto render path/to/report.qmd --to html
```

## 解析表

- 正確な値を監査できるCSVを先に保存する。
- 列名、単位、欠測値表記、丸め前の値、並び順をコードで管理する。
- `NA`、空欄、0、未検出、非該当を区別する。
- p値だけでなく、効果量、信頼区間、サンプル数を必要に応じて示す。
- 表示用の丸めと解析に使う値を混同しない。

## supplementary table

解析表の正本は保存済みCSVとし、共有用XLSXはそのCSVから生成します。新規XLSXの作成には、必要な機能と既存環境に合うツールを選びます。

以下はR環境で `openxlsx` を使う場合の例です。

```r
table_data <- readr::read_csv("results/table_s1.csv", show_col_types = FALSE)

wb <- openxlsx::createWorkbook()
openxlsx::addWorksheet(wb, "Table S1")
openxlsx::writeData(wb, "Table S1", table_data, withFilter = TRUE)
openxlsx::freezePane(wb, "Table S1", firstActiveRow = 2)
openxlsx::setColWidths(wb, "Table S1", cols = seq_along(table_data), widths = "auto")
openxlsx::saveWorkbook(wb, "results/table_s1.xlsx", overwrite = TRUE)
```

- sheet名は31文字以内で一意にする。
- header、filter、freeze pane、列幅を設定する。
- 特定フォントはテンプレート既定にせず、共同研究者または投稿先の要件がある場合だけ指定する。
- workbook保存後に再度開き、列型、文字化け、折返し、欠測表記を確認する。
- CSVとXLSXの行数、列名、主要keyが一致することを検査する。
