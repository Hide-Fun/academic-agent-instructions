# 実データ用の解析スクリプト雛形

既存の関数ライブラリや架空デモとは別に、ユーザーのprojectへ配置して編集する雛形を用意している。初期化はファイルを配置するだけで、解析やpackage導入は実行しない。

## 配置

Skillのルートから実行する。親ディレクトリは存在し、出力先自体はまだ存在しない必要がある。既存project内でも、新しい解析用サブディレクトリを指定する。

```sh
Rscript --vanilla scripts/init_glm_glmm_analysis.R /absolute/path/project/glm-analysis
```

```text
glm-analysis/
  scripts/
    00_settings.R          入力・前処理・モデル設定・実際のユーザー回答
    01_fit_base.R          Step 1だけ実行し、summaryとDHARMa診断を保存
    02_update_model.R      確認済みの更新モデルを適合し、再び表示
    03_compare_export.R    Step 2モデルのOK後だけemmeans・RDS・CSV保存
    _shared.R              パス解決・確認・レビュー保存の補助
    lib/
      glm_glmm_modeling.R
      glm_glmm_preparation.R
  results/
```

関数ライブラリは配置時の版をコピーするため、解析projectはグローバルSkillの所在に依存しない。既存ファイル・ディレクトリ・壊れたリンクへの配置は拒否する。Skill更新時も配置済みprojectを自動で書き換えない。

## 編集と実行

1. `00_settings.R`で入力CSVのパス、実際の前処理合意を記録し、`prepare_data()`に確認した列・factor水準・必要な計数変換だけを書く。初期状態では明示的に停止する。
2. Step 1のモデル式・family/link・他の構成を確認して設定し、実際の返答を`user_answer`へ記録してから`confirmed=TRUE`にする。`01_fit_base.R`を単独で実行する。
3. 出力の`model-review.txt`と`dharma.png`をユーザーに見せ、更新方針を相談する。回答後にStep 2の全モデル設定・確認文・`reviewed_revision`を埋め、`02_update_model.R`を単独で実行する。revisionは直前の`revision.txt`から確認する。
4. 表示したStep 2モデルへのOKと比較条件の合意を別々に記録する。`approved_revision`、比較対象・component等を確認してから`03_compare_export.R`を実行する。

解析projectのルートで、各段階に対応するコマンドを**別々に**実行する。

```sh
Rscript --vanilla scripts/01_fit_base.R
# 結果表示 → ユーザー確認 → 00_settings.Rを更新
Rscript --vanilla scripts/02_update_model.R
# 結果表示 → モデルOK・比較設定確認 → 00_settings.Rを更新
Rscript --vanilla scripts/03_compare_export.R
```

確認欄はすべて未承認を初期値とする。推奨値や架空デモの確認文を実際の回答として流用しない。設定ファイルの承認flagは本人認証ではないので、エージェント自身が返答を捏造して埋めてはいけない。

Step 1・2はcandidate RDS、準備済み解析表CSV、summaryと診断表、診断PNG、revision、当時の設定ファイルを保存する。Step 2は前段のcandidateに保存された解析表を引き継ぎ、後から変更された入力CSVを自動で読み直さない。解析対象や前処理を変更する場合は、別のStep 1出力先で新しい解析を開始する。

Step 2を繰り返す場合は直前のcandidateとrevisionを指定し、`results/step2-v2`等の新規保存先を使う。そのモデルへの新たなOKがなければStep 3は実行できない。既存出力はどの段階でも上書きしない。RDS・設定・解析表には非公開データや説明が含まれ得るので、自動でGit追加や外部送信をしない。

## 検証

Skillルートから、配置だけのbase-R検査と、架空データによるR package使用検査を実行できる。

```sh
Rscript --vanilla tests/test_project_initializer.R
Rscript --vanilla tests/test_project_template.R
```

後者は使い捨てprojectで各スクリプトを別Rプロセスとして実行する。実データや実ユーザーの確認は使用しない。
