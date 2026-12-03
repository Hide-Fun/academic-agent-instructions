# 配布物の保守契約

この文書は、学術指示セットの配布リポジトリを保守するときだけ適用する契約です（利用者のプロジェクトへそのまま配布しません）。

グローバル既定には、表データ更新・Rパッケージ不足・report/book生成・保存済みRDSの要約に関する共通実行規則を含めます。以下のR固有規則の分離・混入防止は、この明示された共通実行規則を除く研究プロジェクト規約に適用します。

## 配布物の境界

- グローバルAGENTSの正本は `global/AGENTS.md.in`、言語や解析環境に依存しない詳細文書は `global/docs/` に置く。
- R、tidyverse、Quarto、Air、ggplot2に固有のプロジェクト規則は `templates/research-r/` に置き、グローバル指示へ混入させない。
- 個別研究に固有の分類群・サンプル・データセット条件や、導入先の絶対パスは共通配布物へ固定しない（詳細文書パスは導入スクリプトが `{{GLOBAL_DOCS_ROOT}}` から生成する）。
- 個人作成Skillの正本は `.agents/skills/<skill-name>/` に置く。グローバル利用時は `scripts/manage-personal-skills.sh` で `$CODEX_HOME/skills/<skill-name>` から正本へのリンクを作成し、コピーを別管理しない。公式・第三者Skillやplugin cacheは `.agents/skills/` へ取り込まない。

## 変更時の確認と検証範囲

1. 配布構成と導入方法は `README.md`・`INSTALL.md`・`SKILLS.md` と整合させる。
2. 利用者に影響する変更は `NEWS.md` の `Unreleased` に追記する（リリース時はバージョンと日付の節へ移し、空の `Unreleased` を残す）。
3. グローバル指示・詳細文書・配線を変更した場合は `bash scripts/check-global-distribution.sh` を実行する。
4. 個人Skillや導入スクリプトを変更した場合は、影響範囲に応じて検証を選ぶ：
   - **局所文面の修正**（振る舞い・発動条件・共有境界を変えない）：対象Skillの構造・参照先・差分の整合を確認する。
   - **Skill内部の判断・処理の変更**：上記に加え、対象スクリプトや既存テストで振る舞いを確認する。
   - **発見性・配布・共有境界の変更**（Skillの追加・統廃合、名前・発動条件・依存関係、導入スクリプトの変更）：`bash scripts/check-skills.sh` と一時的な `CODEX_HOME` での導入・退避・検証・rollback確認を行う。
5. Rテンプレートを変更した場合は `templates/research-r/README.md` の確認項目とhookテストを照合する。
6. マニュアル（`man/`）を変更した場合は `quarto render man` で `_book/` を再生成し、リンク切れや表示崩れがないことを確認する。
7. 検証済みの対象差分は、ユーザーが禁止しない限り意味的に原子的な単位でローカルcommitする（既存差分から安全に分離できない場合はcommitせず報告する）。

## 完了条件

- 生成後のグローバル `AGENTS.md` が 8 KiB 以下であり、未解決プレースホルダーや不正な相対参照、Rテンプレート固有規則の混入がない。
- 既存の利用者ファイルを退避せず上書きする経路がない。
- 個人作成Skillの実体が `.agents/skills/` にあり、`scripts/check-skills.sh` が通過する。
- 完了報告に検証範囲・結果・未検証事項と、新しいCodex runで確認すべき項目を示す。
