# AGENTS.md

この文書は、学術指示セットの配布リポジトリを保守するときだけ適用する入口です。
利用者のプロジェクトへ、この文書をそのまま配布しません。

## 配布物の境界

- グローバルAGENTSの正本は `global/AGENTS.md.in` とする。
- 言語や解析環境に依存しない詳細文書は `global/docs/` に置く。
- R、tidyverse、Quarto、Air、ggplot2に依存する規則は `templates/research-r/` にだけ置く。
- 対象分類群、サンプル、データセットなど、個別研究に固有の規則を追加しない。
- 導入先の絶対パスは配布物へ固定せず、導入スクリプトがプレースホルダーから生成する。

## 変更時の確認

1. 配布構成と導入方法は `README.md` と `INSTALL.md` で確認する。
2. グローバル配線を変更した場合は `scripts/check-global-distribution.sh` を実行する。
3. Rテンプレートを変更した場合は `templates/research-r/README.md` の確認手順に従う。
4. 導入処理を変更した場合は、`.agents/skills/manage-academic-agent-instructions/` の安全境界とOS別スクリプトのインターフェースを一致させる。
5. 導入処理を変更した場合は、一時的な `CODEX_HOME` を使って配置、退避、復元を検証する。
6. commitはユーザーが明示的に依頼した場合だけ行い、対象差分だけをstageする。

## 完了条件

- 生成後のグローバルAGENTSが8KiB以下である。
- グローバル文書にR固有規則やプロジェクト相対のinstruction参照が残っていない。
- 研究用R規則がグローバル配布物へ混入していない。
- 既存の利用者ファイルを退避せず上書きする経路がない。
- 新しいCodex runで確認すべき項目を完了報告に示す。
