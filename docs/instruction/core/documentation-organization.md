# ドキュメント配置ルール

この文書は、リポジトリ内の指示文書、恒常文書、解析メモの置き場を整理するためのルールをまとめたものです。

## 基本方針

- `AGENTS.md` には `docs/instruction/` への導線だけを残し、規約本文は置かない。
- 解析メモ、差分確認、データ確認ログ、PDF 点検ログ、分類更新ログは `docs/analysis_memo/` に置く。
- 参照論文 PDF や分類文献 PDF は `docs/reference/` に置く。
  共有 bibliography が必要なら `docs/reference/references.bib` だけを Git 管理し、PDF、Word、補足資料などの原典ファイル本体は `.gitignore` で Git 管理外にする。
- フォルダごとにローカルな指示が異なる場合は、サブディレクトリに追加の `AGENTS.md` を置く。
  Codex の起動位置による適用範囲と override の扱いは `docs/instruction/core/codex-instruction-wiring.md` に従う。

## 使い分け

- コーディング規約、再現性、可視化、レポート、科学的文章、リポジトリ固有 workflow のような恒常的な指示は `docs/instruction/` に置く。
- 解析途中のメモ、レビュー記録、差分確認、データ点検ログ、日付付きの監査記録は `docs/analysis_memo/` に置く。
- 研究者向けの stable な参照文書は `docs/manual/` に置く。
- 原典 PDF は Git 管理外の `docs/reference/` に置き、そこから抽出した判断や要約は `docs/analysis_memo/` または `docs/manual/` に分離する。
  共同管理する文献情報は、必要に応じて `docs/reference/references.bib` に集約する。
- 図の種類ごとの可視化ガイドラインは `docs/visualization/` に置き、jitter、UpSet plot などの図種ごとに 1 ファイルへ分ける。

## `docs/instruction/` の階層

- **`core/`**：学術的な対話姿勢、判断ルール、再現性、文書配置、品質チェック。
- **`roles/`**：役割別の入口。
- **`workflows/`**：リポジトリ運用、解析の入口と出口、Git、文献と証拠表整理。
- **`research-code/`**：R コード規約、アンチパターン。
- **`reporting/`**：レポート、QMD/HTML、科学的文章。
- **`visualization/`**：可視化、論文図表デザイン。

## 更新時の判断

- ある指示が長期的に再利用されるなら `docs/instruction/` の該当カテゴリ配下に移す。
- ある内容が一回限りの確認結果や作業ログなら `docs/analysis_memo/` に置く。
- 特定ディレクトリだけに適用される指示は、そのディレクトリ配下の `AGENTS.md` に限定して書く。
  ルートから開始する作業でも必ず必要なら、ルート `AGENTS.md` または task index から明示的に開く導線も置く。
- 旧プロジェクト由来の文書を残す場合は、現行の汎用規約と誤読されないよう、冒頭で legacy であることを明示する。

## 入口文書と role 文書の保守

- ルート `AGENTS.md` と role 文書は導線として短く保ち、長い手順、例外一覧、コマンド例は対応する guideline または workflow に置く。
- 新しい role は、既存 role では説明できない独立した判断責務があり、「責務」「最初に見る文書」「併読先」を個別に定義できる場合にだけ追加する。
- 成果物の種類や置き場が違うだけで判断責務が同じなら、新しい role を増やさず、既存 role または workflow を更新する。
- 複数 role に共通する規則は role 文書へ重複記載せず、共通 instruction 文書へ集約する。
- 新しい文書を追加した場合は、`AGENTS.md`、`docs/instruction/README.md`、role 文書、workflow 文書のうち、実際に入口となる最小限の導線だけを更新する。
- `AGENTS.override.md` は同じディレクトリの `AGENTS.md` を置き換えるため、通常の指示への追記目的では使わない。
