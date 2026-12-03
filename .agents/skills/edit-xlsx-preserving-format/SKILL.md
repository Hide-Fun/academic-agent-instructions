---
name: edit-xlsx-preserving-format
description: Create standalone .xlsx workbooks or make targeted edits to existing .xlsx files while preserving their formatting and package structure. Excludes live Excel editing and workbook redesigns.
---

# Create or Edit Standalone XLSX Files

既存R環境で新規 `.xlsx` を作成するか、既存ブックの指定範囲を更新する。既存ブックでは対象外の値・数式・書式・シート構造を保持し、上書き指定がなければ別パスへ保存する。

## 境界と停止条件

- 既存ブックの全面再設計、ライブExcelでの編集、`.xls` の形式維持更新、`.xlsb`/`.xlsm`、暗号化・署名付きブックは対象外（`.xls` は読込みのみ可。変換が必要なら出力形式を確認する）。
- データの更新・保存はRで行い、Excel GUIは保存後の目視確認に限る。更新用の `.mjs` は使わず、明示指定がない限りSpreadsheets Skillも使わない。必要なRパッケージがなく代替もなければ導入前に判断を求める。保持できないブック機能がある場合は原本へ反映せず報告する。

## 新規作成または既存ブックの更新

- **新規作成**。入力データ、出力先、シート名、列・見出し、指定された書式を確認する。`openxlsx::createWorkbook()` → `addWorksheet()` → `writeData()` → `saveWorkbook()` で保存する。シートが複数ある場合は、追加と書込みをシートごとに行う。出力先にファイルがあれば、上書き指定がない限り別パスへ保存する。
- **既存ブックの更新**。原本、対象シート・セル範囲、更新内容、出力先を特定し（更新日時だけで候補を選ばない）、`readxl::read_excel()` 等で読み込んでRで加工する。`openxlsx::loadWorkbook()` → `writeData()` → `saveWorkbook()` で対象範囲だけを更新する。列名・行名の書込みによる範囲ずれや、既存数式セルの値上書きを避ける。
- 計算データの型と精度を維持する。指定された表示書式は出力側で適用する。

## 保存後の確認

1. ブックを再読込みし、シート名、対象範囲の値・型・欠損、指定された数式や書式を照合する。既存ブックの更新では隣接・関連範囲の値・数式・書式も確認する。R保存だけでExcel再計算済みとは扱わない。
2. 既存ブックで構造保持の厳密な比較が必要な場合は、読取り専用補助で差分を確認する。snapshotは一時領域に置き、XML表現差と数式・書式・構造の実質差を区別する。

```sh
python3 scripts/audit_xlsx_structure.py snapshot INPUT.xlsx --output BEFORE.json
python3 scripts/audit_xlsx_structure.py compare BEFORE.json OUTPUT.xlsx
```

3. 最後にComputer Useで、出力した `.xlsx` をデスクトップ版Microsoft Excelで直接開く。ファイルが開き、破損や修復を知らせる警告が出ないことを確認する。書き込んだ範囲と関連する見出しを表示し、文字化け、文字の欠けや見切れ、書式の崩れがないか目視する。確認中に編集や修復を行わず、保存せずに閉じる。異常があればR側で原因を調べ、修正後に再確認する。ExcelやComputer Useを利用できない場合は、Excelでの目視確認を未実施と報告する。
