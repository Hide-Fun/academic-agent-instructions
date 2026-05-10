# 文献・証拠表整理ワークフロー

この文書は、研究文献、PDF、配列 accession、分類情報、メタデータなどを、後から監査できる証拠表へ整理するための汎用 workflow です。対象生物・分類群・データセットに固有の規約は、必要になった時点で別文書として追加します。

## 基本方針

- 原典、抽出メモ、派生表、解析結果を混同しない。
- 原典に書かれた表記と、後で正規化した表記を同じ列に上書きしない。
- 直接証拠、比較証拠、推測、未確認情報を分ける。
- 判断に迷う場合は、推測で埋めず、未解決理由を残す。
- 一回限りの読解・点検は `docs/analysis_memo/` に、長期的な規約は `docs/instruction/` に置く。

## Source of Truth

- 原典 PDF、補足資料、取得元 URL などは `docs/reference/` または明示された raw data 置き場に置く。プロジェクト固有の参考文献を置く `docs/reference/` は、著作権上のリスクを避けるため常に `.gitignore` で Git 管理外にする。
- 人手で読んだ判断、抽出条件、除外理由、差分確認は `docs/analysis_memo/` に日付付きで残す。
- 研究者向けに安定して参照する列辞書、ファイル構造、解釈入口は `docs/manual/` に置く。
- 派生表を作る場合は、手作業の最終表だけに依存せず、入力と再生成手順を記録する。

## 証拠表に残すべき情報

文献や公開データから evidence table を作る場合、必要に応じて次を分けて記録します。

- `source_citation`: 論文、DOI、PMID、PDF ファイル名、データベース URL など
- `entity_original`: 原典に書かれた対象名、分類名、処理名など
- `entity_normalized`: 必要に応じて正規化した名前
- `evidence_type`: sequence、microscopy、experiment、metadata、literature_comparison など
- `method_or_marker`: 使用手法、marker、測定法、解析法
- `sample_or_context`: sample、組織、時点、地域、処理群など
- `accession_or_id`: accession、run ID、sample ID、標本番号など
- `confidence`: high / medium / low などの簡潔な判定
- `normalization_reference`: 正規化や分類更新に使った根拠
- `notes`: 不確実性、除外理由、代替解釈、未解決事項

列名は対象に合わせて変更してよいですが、原典表記、正規化後表記、証拠種別、根拠、留保を追跡できることを優先します。

## 証拠強度の扱い

- 直接測定または直接観察された証拠と、他研究・他対象からの類推を区別する。
- データ取得法、測定部位、サンプルサイズ、同定精度、統計手法の限界を明示する。
- 短い配列断片、粗い分類単位、低い support、混合サンプル、metadata だけの記録は、強い生物学的主張の根拠として過大評価しない。
- 「similar to」「associated with」「suggests」などの弱い表現を、確定的な同定や因果表現へ勝手に強めない。

## 通常運用 Runbook

1. 追加・確認対象の原典またはデータを特定する。
2. DOI、PMID、title、year、著者、対象、データ種別を確認する。
3. 原典から evidence、accession、method、sample context を抽出する。
4. 直接証拠、比較証拠、分類・名称正規化、未解決事項を分ける。
5. 一回限りの判断は `docs/analysis_memo/` に日付付きで記録する。
6. 繰り返し使う列設計や規約は `docs/manual/` または `docs/instruction/` に反映する。
7. 派生 CSV や図表を作る場合は、入力、出力、再生成コマンドを記録する。

## 完了条件

作業は次を満たしたとき完了とします。

- 原典、対象、方法、証拠種別、未解決事項が追跡できる。
- 原典表記と正規化後表記が区別されている。
- 直接証拠と比較・類推が混ざっていない。
- 派生表や図表を作った場合、入力、出力、再生成方法が明示されている。
