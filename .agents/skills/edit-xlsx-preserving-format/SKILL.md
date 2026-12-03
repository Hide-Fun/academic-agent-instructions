---
name: edit-xlsx-preserving-format
description: Make targeted edits to an existing standalone .xlsx while preserving its formatting and package structure. Excludes live Excel sessions and workbook redesigns.
---

# Edit XLSX While Preserving Format

既存standalone `.xlsx` の指定範囲を既存R環境で更新し、対象外の値・数式・書式・シート構造を保持する。原本は保護し、上書き指定がなければ別パスへ保存する。

## 境界と停止条件

- 新規ブック作成、全面再設計、ライブExcel操作、`.xls` の形式維持更新、`.xlsb`/`.xlsm`、暗号化・署名付きブックは対象外（`.xls` は読込みのみ可。変換が必要なら出力形式を確認する）。
- データの更新・保存はRで行い、Excel GUIは保存後の目視確認に限る。更新用の `.mjs` は使わず、明示指定がない限りSpreadsheets Skillも使わない。必要なRパッケージがなく代替もなければ導入前に判断を求める。保持できないブック機能がある場合は原本へ反映せず報告する。

## 更新と確認の手順

1. 原本、対象シート・セル範囲、更新内容、出力先を特定し（更新日時だけで候補を選ばない）、`readxl::read_excel()` 等で読み込んでRで加工する。計算データの全列文字列化や丸めは行わない。
2. `openxlsx::loadWorkbook()` → `writeData()` → `saveWorkbook()` で対象範囲だけを更新し、シートやブック全体を再構築しない。列名・行名の書込みによる範囲ずれや、既存数式セルの値上書きを避ける。未指定のセル結合・色・罫線・列幅調整を追加しない。
3. 保存後に再読込みし、指定範囲の反映・型・欠損と、隣接・関連範囲の値・数式・書式を確認する（R保存だけでExcel再計算済みとは扱わない）。
4. 構造保持の厳密な比較が必要な場合だけ、読取り専用補助で差分を確認する（snapshotは一時領域に置き、XML表現差と数式・書式・構造の実質差を区別する）：

```sh
python3 scripts/audit_xlsx_structure.py snapshot INPUT.xlsx --output BEFORE.json
python3 scripts/audit_xlsx_structure.py compare BEFORE.json OUTPUT.xlsx
```

5. 最後にComputer Useで、出力した `.xlsx` をデスクトップ版Microsoft Excelで直接開く。ファイルが開き、破損や修復を知らせる警告が出ないことを確認する。対象シートの更新セルと関連する見出しを表示し、文字化け、文字の欠けや見切れ、書式の崩れがないか目視する。確認中に編集や修復を行わず、保存せずに閉じる。異常があればR側で原因を調べ、修正後に再確認する。ExcelやComputer Useを利用できない場合は、Excelでの目視確認を未実施と報告する。
