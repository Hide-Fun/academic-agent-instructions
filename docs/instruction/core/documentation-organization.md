# ドキュメント配置ルール

この文書は、リポジトリ内の指示文書、恒常文書、解析メモの置き場を整理するためのルールをまとめたものです。

## 基本方針

- `AGENTS.md` には `docs/instruction/` への導線だけを残し、規約本文は置かない。
- 解析メモ、差分確認、データ確認ログ、PDF 点検ログ、分類更新ログは `docs/analysis_memo/` に置く。
- 参照論文 PDF や分類文献 PDF は `docs/reference/` に置く。ただし、著作権上のリスクを避けるため、`docs/reference/` は常に `.gitignore` で Git 管理外にする。
- フォルダごとにローカルな指示が異なる場合は、サブディレクトリに追加の `AGENTS.md` を置く。

## 使い分け

- コーディング規約、再現性、可視化、レポート、科学的文章、リポジトリ固有 workflow のような恒常的な指示は `docs/instruction/` に置く。
- 解析途中のメモ、レビュー記録、差分確認、データ点検ログ、日付付きの監査記録は `docs/analysis_memo/` に置く。
- 研究者向けの stable な参照文書は `docs/manual/` に置く。
- 原典 PDF は Git 管理外の `docs/reference/` に置き、そこから抽出した判断や要約は `docs/analysis_memo/` または `docs/manual/` に分離する。
- 図の種類ごとの可視化ガイドラインは `docs/visualization/` に置き、jitter、UpSet plot などの図種ごとに 1 ファイルへ分ける。

## `docs/instruction/` の階層

- `core/`: 判断ルール、再現性、文書配置、品質チェック
- `roles/`: 役割別の入口
- `workflows/`: リポジトリ運用、Git、文献・証拠表整理
- `research-code/`: R コード規約、アンチパターン
- `reporting/`: レポート、QMD/HTML、科学的文章
- `visualization/`: 可視化、論文図表デザイン

## 更新時の判断

- ある指示が長期的に再利用されるなら `docs/instruction/` の該当カテゴリ配下に移す。
- ある内容が一回限りの確認結果や作業ログなら `docs/analysis_memo/` に置く。
- 特定ディレクトリだけに適用される指示は、そのディレクトリ配下の `AGENTS.md` に限定して書く。
- 旧プロジェクト由来の文書を残す場合は、現行の汎用規約と誤読されないよう、冒頭で legacy であることを明示する。
