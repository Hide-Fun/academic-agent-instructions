# AGENTS.md

この文書は、学術指示セットの配布リポジトリを保守するときだけ適用する入口です。
利用者のプロジェクトへ、この文書をそのまま配布しません。

## 配布物の境界

- グローバルAGENTSの正本は `global/AGENTS.md.in` とする。
- 言語や解析環境に依存しない詳細文書は `global/docs/` に置く。
- R、tidyverse、Quarto、Air、ggplot2に依存するプロジェクト規則は `templates/research-r/` に置き、グローバル指示へ混入させない。個別作業を実行するskillの実装は `.agents/skills/` に置いてよい。
- 対象分類群、サンプル、データセットなど個別研究に固有の規則を、グローバル配布物や共通プロジェクトテンプレートへ追加しない。
- 導入先の絶対パスは配布物へ固定せず、導入スクリプトがプレースホルダーから生成する。
- 個人作成skillの正本は `.agents/skills/<skill-name>/` に置く。グローバル利用時は `scripts/manage-personal-skills.*` で `$CODEX_HOME/skills/<skill-name>` から正本へのリンクを作り、コピーを別管理しない。
- OpenAI公式skill、第三者配布skill、plugin cacheは、個人作成skillとして `.agents/skills/` へ取り込まない。
- OpenAI公式・第三者standalone skillの導入構成は `skills.lock.json` に完全なcommit SHAと内容hashを記録し、`scripts/setup-skills.*` で検証済み実体を配置する。Plugin由来skillとCodex system skillはコピーしない。

## 変更時の確認

1. 配布構成と導入方法は `README.md` と `INSTALL.md` で確認する。
2. 利用者に影響する変更は `NEWS.md` の `Unreleased` に追記する。リリース時はその項目をバージョン番号と日付の節へ移し、空の `Unreleased` を残す。
3. グローバル配線を変更した場合は `scripts/check-global-distribution.sh` を実行する。
4. Rテンプレートを変更した場合は `templates/research-r/README.md` の確認手順に従う。
5. 導入処理を変更した場合は、`.agents/skills/manage-academic-agent-instructions/` の安全境界とOS別スクリプトのインターフェースを一致させる。
6. 導入処理を変更した場合は、一時的な `CODEX_HOME` を使って配置、退避、復元を検証する。
7. 変更を完了したら、ユーザーが禁止しない限り、リスクに見合う検証を実施した対象差分だけを意味的に原子的な単位でローカルcommitする。既存差分から安全に分離できない場合はcommitせず報告する。
8. 個人作成skillまたはその導入処理を変更した場合は、全skillの構造検査と、一時的な `CODEX_HOME` を使ったリンク作成、既存パスの退避、検証、ロールバックを確認する。
9. skill導入処理を変更した場合は、Bash版とPowerShell版のモード、引数、安全境界を一致させる。
10. 公式・第三者skillのlockまたは導入処理を変更した場合は、`scripts/check-skills.sh` と一時的な `CODEX_HOME` を使い、取得済みarchiveの検証、既存パスの退避、配置、rollbackを確認する。

## 完了条件

- 生成後のグローバルAGENTSが8KiB以下である。
- グローバル文書にR固有規則やプロジェクト相対のinstruction参照が残っていない。
- 研究用R規則がグローバル配布物へ混入していない。
- 既存の利用者ファイルを退避せず上書きする経路がない。
- 新しいCodex runで確認すべき項目を完了報告に示す。
- 個人作成skillの実体が `.agents/skills/` にあり、グローバル側に同期コピーや他リポジトリを指す管理対象リンクが残っていない。
- 公式・第三者standalone skillがmutable branchではなく完全なcommit SHAとtree hashで固定され、既存パスを退避せず置換する経路がない。
