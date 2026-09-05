# Tidyverseによる研究データ処理

この文書は、tidyverseを研究データへ適用するときにローカルで保持すべき判断条件を示します。
一般的な概念、API、長い実装例は公式文書を正本とし、ここでは結果の妥当性と再現性に影響する確認だけを残します。

## ローカルで保持する条件

| 対象 | 研究データで確認すること | 公式正本 |
|---|---|---|
| tidy data | 行の観測単位、列の変数、cellの値を定義し、reshape前後で値の意味と件数を確認する | [R4DS: Data tidying](https://r4ds.hadley.nz/data-tidy.html) |
| 列型 | IDは見た目が数値でも意味に応じて型を決め、単位・factor水準・日付型を明示する | [R4DS: Data import](https://r4ds.hadley.nz/data-import.html) |
| pipeline | 除外、変換、要約、作図、保存を一つの長い処理へ隠さず、監査境界に名前を付ける | [R4DS: Data transformation](https://r4ds.hadley.nz/data-transform.html) |
| join | 各keyの役割、一意性、欠測、未対応行、期待する関係、行数変化を結合前後で検証する | [R4DS: Joins](https://r4ds.hadley.nz/joins.html) |
| 欠測 | `NA`、暗黙的欠測、ゼロ、未検出、検出限界未満、非該当を区別し、除外・補完理由と件数を残す | [R4DS: Missing values](https://r4ds.hadley.nz/missing-values.html) |
| 日付時刻 | 解析に必要な最小の型を使い、parse規則とtimezoneが結果へ影響する場合は明示する | [R4DS: Dates and times](https://r4ds.hadley.nz/datetimes.html) |
| 大きなデータ | parquet等への変換元、列型、partition、変換scriptを記録し、必要な列と行へ絞ってから収集する | [R4DS: Arrow](https://r4ds.hadley.nz/arrow.html) |
| 列・行方向の処理 | 対象列、group状態、出力列名を明示し、行方向処理ではベクトル化できない理由を確認する | [dplyr: Column-wise](https://dplyr.tidyverse.org/articles/colwise.html)、[Row-wise](https://dplyr.tidyverse.org/articles/rowwise.html) |

外部正本を読めない場合でも、表の観測単位、型、key、欠測、件数変化を確認してから処理を確定します。
API名や引数を記憶から補わず、利用中のpackage versionとローカルhelpで確認してください。

## 結合と欠測

- join前にkeyの重複と欠測を調べ、未対応keyを両側から確認する。
- many-to-manyを許す場合は研究上妥当な理由をコードまたは設定へ残す。
- join、filter、pivot、欠測処理の前後で行数と解析単位の変化を記録する。
- `drop_na()`やゼロ置換は、その意味と結論への影響を確認できる場合だけ使う。
- 構造上の暗黙的欠測を明示化しても、観測済みのゼロへ読み替えない。

## 反復と出力

- group状態を後続処理へ意図せず残さず、`.groups`、`.by`または `ungroup()` で境界を示す。
- `across()`や `rowwise()` の対象列を明示し、新しく作った列やID列を誤って処理対象へ含めない。
- 同種の統計結果は、データセット、応答、比較など反復単位を列として持つtidy tableへまとめる。
- 出力列の意味と順序を確定し、形式と保存先は `../core/output-and-reproducibility.md` に従う。

## 確認項目

- 観測単位、主key、列型、単位、factor水準を説明できるか。
- joinの関係と前後の件数、未対応keyを確認したか。
- 欠測、ゼロ、未検出、非該当を区別したか。
- 日付時刻とtimezone、除外と補完の規則を追跡できるか。
- grouping、反復単位、出力列が明示されているか。
