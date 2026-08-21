# Git Commit / Push ワークフロー

この文書は、このリポジトリで commit と push を行うときの汎用ルールです。作業内容の詳細ルールではなく、Git 履歴を読みやすく保ち、意図しないファイルや履歴操作を避けるための手順を定めます。

## 基本方針

- commit は、1 つの論理的変更単位ごとに作る。
- commit 作成は、作業単位が完結し、差分確認が済んでいればエージェントの判断で行ってよい。
- ただし、ユーザーが「commit しない」「確認だけ」「提案だけ」などと明示した場合は commit しない。
- push は、ユーザーから明示的に依頼された場合にだけ行う。
- staging する前に、必ず作業ツリーと差分を確認する。
- ユーザーや他プロセスが作った可能性のある変更を、理由なく巻き戻さない。
- force push、history rewrite、commit amend は、ユーザーから明示的な依頼がある場合に限る。

## Commit 前チェック

1. `git status --short --branch` で branch、ahead / behind、未追跡・変更・削除を確認する。
2. `git diff` と必要に応じて `git diff --stat` を確認し、意図した変更だけか見る。
3. 新規ファイルがある場合、`.DS_Store`、一時ファイル、cache、ローカル reference、機密情報、巨大な binary が混ざっていないか確認する。
4. 100MB 以上のファイルがないか確認する。特に新規または更新された大きなファイルは commit 前に扱いを決める。
5. `docs/reference/` では `references.bib` 以外が `.gitignore` で Git 管理外になっていることを確認し、PDF、Word、補足資料などの原典ファイルを stage しない。
6. R コードを変更した場合は、`docs/instruction/research-code/research-code-guidelines.md` に従って format / check を行う。
7. 出力や派生表を変更した場合は、`docs/instruction/core/output-and-reproducibility.md` に従って入力・再生成方法が追跡できるか確認する。

100MB 以上のファイル確認例:

```bash
find . -path ./.git -prune -o -type f -size +100M -print
```

## 100MB 以上のファイルの扱い

- 画像、PDF、動画、圧縮ファイル、解析オブジェクト、外部 reference、その他 binary が 100MB 以上の場合は、原則として Git に入れず、path-specific に `.gitignore` へ追加する。
- 100MB 以上の CSV は、そのまま commit する前に、Parquet や Arrow dataset で代替できないか検討する。
- CSV から Parquet へ置き換える場合は、元 CSV の取得元、生成スクリプト、変換条件、Parquet の読み込み方法を追跡できるようにする。
- どうしても 100MB 以上のファイルを Git 管理する必要がある場合は、理由、代替不能性、再生成可否を作業ログまたは commit message 本文に残す。
- GitHub の通常 push では 100MB 超の単一ファイルが問題になりやすいため、push 前に staged / tracked の大容量ファイルを必ず確認する。

## Staging ルール

- 原則として、意図したファイルだけを明示的に `git add <path>` する。
- リポジトリ全体を初期化した直後や、変更範囲を十分確認済みの場合を除き、安易に `git add .` に頼らない。
- 削除を含む場合は、削除理由が今回の作業目的と一致するか確認する。
- unrelated な差分がある場合は、今回の commit に混ぜない。
- 100MB 以上のファイルは、上の扱いを決めるまで staging しない。
- `docs/reference/` 配下では、共有 bibliography として意図した `references.bib` だけを例外とし、PDF、Word、補足資料などの原典ファイルはサイズに関係なく staging しない。

## Commit メッセージ

- 1 行目は命令形または簡潔な名詞句で、変更の目的を表す。
- issue に切り分けられる作業は、commit 前に issue 化を提案する。
- commit に関連する GitHub issue がある場合は、commit message で issue 番号に必ず言及する。
- issue を閉じる意図がない場合は `Refs #<issue-number>` や `Related to #<issue-number>` を使い、`Fixes #<issue-number>` / `Closes #<issue-number>` は本当に close する変更に限る。
- 例:
  - `Clarify instruction document responsibilities`
  - `Remove legacy analysis memos`
  - `Add git workflow rules`
  - `Document large file handling rules`
  - `Handle oversized CSV outputs`

    `Refs #12`
- 変更理由や注意点が必要な場合は、空行を挟んで本文に書く。
- 「update」「fix」だけの曖昧な message は避ける。

## Commit 後チェック

1. `git status --short --branch` で作業ツリーが想定通りか確認する。
2. `git log --oneline --decorate -3` で最新 commit と branch 状態を確認する。
3. push しない場合は、ahead 状態をユーザーに伝える。

## Push ルール

- push はユーザーから明示的に依頼された場合にだけ行う。
- push 前に `git status --short --branch` と `git log --oneline --decorate -3` を確認する。
- remote が未設定の場合は、勝手に remote を作らず、設定先をユーザーに確認する。
- 通常は現在 branch を対応する upstream へ `git push` する。
- `--force`、`--force-with-lease`、タグ push、別 branch への push は、ユーザーから明示的に依頼された場合に限る。
- push 後は、`git status --short --branch` で ahead が解消したことを確認する。

## 避けること

- unrelated な変更を同じ commit に混ぜる。
- ignored されているローカル artifact を force add する。
- 作業ツリーに未確認差分があるまま commit / push する。
- 既存の pre-commit / pre-push hook を `--no-verify` で回避する。
  hook が失敗した場合は出力を確認して原因を修正し、実行不能なら commit せず未実行理由を報告する。
- ユーザーの明示なしに amend、rebase、reset、force push を行う。
- remote や branch 名を推測で作成・変更する。
