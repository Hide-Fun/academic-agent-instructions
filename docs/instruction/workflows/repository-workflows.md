# リポジトリ運用ワークフロー

この文書は、リポジトリ全体で作業するときの入口と実行順をまとめる運用ガイドです。文献・証拠表、文書配置、R コード、出力再現性の詳細ルールはここに再掲せず、専用文書へ委譲します。

## この文書の責務

- どの専用ガイドを読むべきか判断する。
- 作業前後にリポジトリ状態と影響範囲を確認する。
- 新しいファイル群を追加するときに、配置先と参照文書の更新漏れを防ぐ。
- GitHub や remote repository に関わる実務手順の入口を示す。

## 参照先の切り分け

- Codex による `AGENTS.md` の探索、下位 instruction、override の配線: `docs/instruction/core/codex-instruction-wiring.md`
- 文献、PDF、accession、分類情報、証拠表の整理: `docs/instruction/workflows/research-evidence-workflow.md`
- 解析ワークフロー、スクリプトの入口と出口、README に書く入出力: `docs/instruction/workflows/analysis-entry-exit-workflow.md`
- `AGENTS.md`、`docs/instruction/`、`docs/manual/`、`docs/analysis_memo/` の置き場判断: `docs/instruction/core/documentation-organization.md`
- Git commit / push: `docs/instruction/workflows/git-workflow.md`
- R スクリプト、補助関数、コード構造: `docs/instruction/research-code/research-code-guidelines.md`
- 出力形式、保存先、再生成可能性、provenance: `docs/instruction/core/output-and-reproducibility.md`
- 図表作成: `docs/instruction/visualization/visualization-guidelines.md`
- レポートや `.qmd`: `docs/instruction/reporting/reporting-guidelines.md`
- QMD から HTML レポートを作る表現規約: `docs/instruction/reporting/qmd-html-report-guidelines.md`
- 科学的文章の主張制御: `docs/instruction/reporting/scientific-writing.md`
- 品質チェックと実行コマンド: `docs/instruction/core/quality-checks.md`

## 通常の作業順

1. `git status --short --branch` で作業状態を確認する。
2. 作業開始時、作業が長時間化したとき、対象ファイル群や役割が変わるとき、commit 前には `AGENTS.md` に戻り、読むべき専用文書が変わっていないか確認する。
3. 実在する入力、スクリプト、出力だけを確認し、存在しない標準ディレクトリを前提にしない。
4. 作業の種類に応じて、上の「参照先の切り分け」から専用文書を読む。
5. 新しい `data/`、`scripts/`、`results/`、`docs/manual/` を追加する場合は、配置理由と再生成方法が説明できる名前にする。
6. 解析、抽出、変換、レンダリングを実行した場合は、使った入力、主要オプション、出力先を作業メモまたは会話で追跡できるようにする。
   複数段階の解析や領域間の受け渡しを編集する場合は `docs/instruction/workflows/analysis-entry-exit-workflow.md` を優先する。
7. 挙動、設定、schema、ファイルの役割、公開 interface を変更した場合は、対応する README、spec、architecture、列辞書、manual が実在するか確認し、必要な契約文書を同じ論理変更で更新する。
8. 作業内容に応じて `docs/instruction/core/quality-checks.md` の確認コマンドを実行する。
9. 作業後に `git status --short` を確認し、意図しない生成物やローカル artifact が混ざっていないか見る。
10. commit または push が必要な場合は、`docs/instruction/workflows/git-workflow.md` に従う。

## 共有ファイルを追加する場合

- 複数スクリプトで本当に再利用する補助関数だけ、`scripts/function.R` のような明確な場所に置く。
- 複数図で使うテーマや色対応だけ、`scripts/theme.R` や `config/*.csv` のような共有ファイルにする。
- 単発作業のために共有ファイルを増やさない。共有化の判断は `docs/instruction/research-code/research-code-guidelines.md` と `docs/instruction/visualization/visualization-guidelines.md` を優先する。

## GitHub 実務

- GitHub に関わる issue、pull request、Actions、remote repository の確認は、原則として `gh` コマンドを使う。
- issue に切り分けられる内容がある場合は、積極的に issue 化を提案する。
- 外部に見える作成・更新操作は、ユーザーが明示的に依頼した場合を除き、まず本文案や操作案を提示して確認を取る。
- `gh issue create` は、ユーザーが issue 作成を明示した場合、または作成前に本文案を提示して承認を得た場合にだけ実行する。
- issue 作成前には、可能な範囲で既存 issue との重複を確認する。
- 既存 issue と関連する新規 issue を作る場合は、新規 issue 本文に `Related: #<issue-number>` のように関連 issue を明記する。
- 新規 issue 作成後、関連先 issue 側にも必要に応じてコメントし、issue 同士が相互に辿れるようにする。
- issue 本文は日本語で作成し、背景、再現手順または根拠、期待される対応、関連ファイルを必要十分な短さで含める。
- issue / PR / comment 本文に Markdown の code span、code block、`$`、backslash、引用符を含める場合は、shell の inline 文字列で渡さず、本文を Markdown ファイルにして `--body-file <path>` で渡す。
  特に backtick を double quote 内へ入れると command substitution として解釈されるため避ける。
- `gh issue create`、`gh issue edit`、`gh issue comment`、`gh pr create`、`gh pr edit`、`gh pr comment` では、長い本文や Markdown 本文に原則として `--body-file` を使う。
  短い plain text を `--body` で渡す場合も、shell 展開される文字がないか確認する。
- 操作時は対象 repository、issue / PR 番号、作成・更新後の URL を会話または作業ログに残す。
- issue に切り分けた作業の commit は、commit message で該当 issue 番号を必ず参照する。
- PR 作成、issue の close、label / milestone / assignee の大きな変更は、ユーザーの依頼または明確な文脈がある場合に限る。
- commit / push 自体の手順と禁止事項は `docs/instruction/workflows/git-workflow.md` を優先する。

## 完了前チェック

- 専用ガイドへ委譲すべき詳細ルールを、この文書に追加していないか。
- 新規ファイルの置き場は `docs/instruction/core/documentation-organization.md` と整合するか。
- 出力や派生表を作った場合、`docs/instruction/core/output-and-reproducibility.md` の観点で入力・出力・再生成方法が追跡できるか。
- 作業ツリーに、`.DS_Store`、一時ファイル、ローカル cache などが混ざっていないか。
