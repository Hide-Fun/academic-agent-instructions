# 解析スクリプト雛形の検証

2026-08-30。対象は [glm-glmm-modelingのproject雛形](../../.agents/skills/glm-glmm-modeling/references/project-template.md)。モデル本体・前処理本体・既存の合成結果は変更していない。

## 追加した構成

- `scripts/init_glm_glmm_analysis.R`: 新規ディレクトリへ雛形と関数ライブラリを配置する。解析・package導入は実行しない。
- `assets/project-template/scripts/00_settings.R`: 入力・前処理・モデル・比較条件と実際の確認回答。
- `01_fit_base.R`、`02_update_model.R`、`03_compare_export.R`: 一段階ずつ実行する独立スクリプト。
- `_shared.R`: パス解決、確認欄の検査、レビュー保存。

## 実行確認

`tests/test_project_initializer.R` と `tests/test_project_template.R` を、配置前の検証コピーと配置後の正本の両方で `Rscript --vanilla` により実行し、PASSした。実在研究のデータや実ユーザーの承認は使っていない。

`scripts/check-skills.sh` もPASS。個人Skill74件の構造、Python97テスト、固定仕様46件の検証に加え、一時環境での74件の検出・既存内容の退避・リンク作成・検証・完全rollbackを確認した。

| 検査 | 結果 |
| --- | --- |
| 通常配置 | 必須スクリプトと関数2本の内容が元ファイルと一致し、結果ディレクトリは空 |
| 保存先保護 | 既存ファイル・ディレクトリ・リンク・壊れたリンクを拒否し、既存内容を保持 |
| 配置前検査 | 不足ファイル、リンクされた入力、型の不一致、親ディレクトリ不在を拒否 |
| 解析非実行 | 初期化時やinitializerをsourceしただけでは解析コードを実行しない |
| 空白入りパス | 初期化元・配置先・段階スクリプトのパスに空白があっても成功 |
| 未編集の雛形 | 全3段階が確認不足で停止し、結果を作らない |
| 合成データの全工程 | 別RプロセスでStep 1→Step 2→Step 3が成功。最終13ファイル、3対比較を確認 |
| 前段データの保持 | Step 1後に元CSVを変更しても、Step 2はcandidateに保存した同じ解析表を使用 |
| 明示承認 | モデルOKと比較条件を別々に要求。古いrevisionやStep 2再更新前の承認を拒否 |
| 再実行 | 同じ保存先でのStep 1・3を拒否し、保存済みファイルのhashを維持 |
| Step 2反復 | 新しい保存先へ更新でき、Step 3には更新後モデルへの新たなOKが必要 |

架空データは既存の216行のmock二項データを使用した。試験時間を抑えるためDHARMaは30 simulationsで、雛形の初期提案250とは異なる。ソフトウェアの遷移・保存・承認待ちの試験であり、科学的なモデル選択の根拠にはしない。

機械生成の [テスト結果](template-test-result.txt) を保存した。詳細な統計結果・図の例は既存の [統合検証](verification.md) を参照できる。

## 対象版

| ファイル | SHA256 |
| --- | --- |
| `scripts/init_glm_glmm_analysis.R` | `b4a14116545d93cf50782f1abd845bf56a1c431ca268de5bd970db423fbdfb91` |
| `tests/test_project_initializer.R` | `4828cebc587b1908bea35c7faa0c4f8a0f2d523515296b08261a9f98b2b8a63f` |
| `tests/test_project_template.R` | `b43c0e4d772fbde40f39880857d529b8e244326ea1d1a17fc931d4084c217ec4` |

R 4.6.0・macOS aarch64、glmmTMB 1.1.14、DHARMa 0.4.7、emmeans 2.0.3を使用。別のOS・package版での実行は未検証。グローバルSkill配置や実データ解析は実施していない。
