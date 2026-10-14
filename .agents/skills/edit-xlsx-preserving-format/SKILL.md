---
name: edit-xlsx-preserving-format
description: Make targeted edits to an existing standalone .xlsx while preserving its formatting and package structure. Excludes live Excel sessions and workbook redesigns.
---

# Edit XLSX While Preserving Format

既存xlsxの指定範囲を既存R環境で更新し、対象外の値・数式・書式・構造を保つ。原本は保持し、上書き指定がなければ別の出力先へ保存する。

## 対象と停止条件

- 対象は既存のstandalone `.xlsx`。新規ブック、全面再設計、ライブExcel操作は扱わない。Spreadsheets Skillは明示指定がある場合だけ使う。
- `.xls` は `readxl::read_excel()` で読めるが、本Skillでは元形式を保った更新を扱わない。変換は黙って行わず、必要な出力形式を確認する。`.xlsb`、`.xlsm`、暗号化・電子署名付きブックも対象外とする。
- Excel GUIや、この処理用の `.mjs` は使わない。必要なRパッケージがなく既存の代替もなければ、未承認の導入について判断を求める。別言語や不足機能の独自実装へ切り替えない。
- 対象外のブック機能を保持できない場合は原本へ反映せず、影響と必要な判断を示す。

## 入力と加工

1. 原本、対象シート・セル、更新内容、出力先を特定する。日時だけで複数候補から選ばない。
2. `readxl::read_excel()` 等で読み、既存R環境で加工する。識別子、数値、欠損、数式と値の区別を保つ。
3. 更新対象と隣接範囲の値・数式・書式、シート順、結合セルなど、変更の影響を受ける構造を確認する。
4. 中間表は装飾しないCSVとする。空欄表示のための全列文字列化や表示桁数への丸めはせず、表示側で処理する。
5. データ処理後、納品形式と装飾が未指定なら判断を求める。既存xlsxの指定セル更新なら、その形式と既存書式の維持は指定済みとして再確認しない。

## 保存と通常の成功確認

`openxlsx::loadWorkbook()` で原本を読み、`writeData()` で対象シートの指定範囲へ書き込み、`saveWorkbook()` で出力する。シートやブックを再構築しない。データのみの更新では列名・行名の書込みによる範囲のずれを避け、既存の数式セルを計算済み値で置換しない。

指定されていないセル結合、色、罫線、列幅、全体の自動調整は追加しない。依頼された装飾だけを最終工程で行う。

保存後は対象値を再読込みし、指定範囲への反映、型・欠損、対象外の値・数式と関係する書式・構造を確認する。数式を変更した場合は式と依存先を確認し、Rでの保存だけでExcelによる再計算済みとは扱わない。表示に影響する変更があれば実出力も確認する。

変更内容と無関係な全ブック監査を追加しない。通常確認で説明できない差が出た場合は修復し、完了条件を超える追加検証は目的を示して判断を求める。納品時は出力先、変更範囲、確認結果、未確認事項を短く示す。

## 必要時の構造比較

同梱の `scripts/audit_xlsx_structure.py` は読取り専用の補助であり、Excel加工には使わない。構造保持の確認に必要な場合だけ、Skillフォルダ基準で次を実行する。

```sh
python3 scripts/audit_xlsx_structure.py snapshot INPUT.xlsx --output BEFORE.json
python3 scripts/audit_xlsx_structure.py compare BEFORE.json OUTPUT.xlsx
```

作業用snapshotはプロジェクトの一時領域に置く。終了コード1は構造差を表し、自動的に破損と判定しない。R再保存によるXML表現の差と、数式・書式・関係性の実質的な差を区別する。未説明の実質的な差があれば出力を完成扱いしない。この補助は値の正しさ、視覚的一致、数式の再計算を保証しない。
