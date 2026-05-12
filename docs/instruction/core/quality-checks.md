# 品質チェックと実行コマンド

この文書は、このリポジトリで変更を確定する前に確認するコマンドを、変更範囲ごとにまとめます。

## docs-only 変更

Markdown 文書だけを変更した場合は、旧フラット構成のリンクが残っていないか確認してください。

```bash
rg -n "docs/instruction/[A-Za-z0-9_-]+\\.md" AGENTS.md docs/instruction
```

このコマンドで一致が出た場合は、`docs/instruction/<category>/<file>.md` 形式へ更新してください。

## R コード変更

R コードを追加・編集した場合は、commit 前に format し、確定前に check を通してください。

```bash
air format .
air format . --check
```

`air` が未導入の場合は、未実行理由を報告し、代替の整形を勝手に導入しないでください。

## QMD 変更

`.qmd` を変更した場合は、対象ファイルを明示して render してください。

```bash
quarto render <file>
```

`quarto` が未導入、または入力データ不足で実行できない場合は、未実行理由、対象ファイル、確認できなかった範囲を報告してください。

このリポジトリでは、QMD から生成した HTML/PDF は Git 管理対象にしません。render 後は、生成された HTML/PDF が `.gitignore` で除外されているか確認してください。

## commit 前

commit 前には、作業ツリー、差分、大容量ファイル、`docs/reference/` の ignore 状態を確認してください。

```bash
git status --short --branch
git diff
find . -path ./.git -prune -o -type f -size +100M -print
git check-ignore docs/reference/
git check-ignore report.html report.pdf
```

staging と commit の詳細は `docs/instruction/workflows/git-workflow.md` を優先します。

## lint・テスト・型チェック

現時点で、この instruction repository には汎用の test、lint、型チェックコマンドは定義されていません。

R コード変更では `air format . --check` を最低限の機械確認として扱います。別プロジェクトの作業でテスト、lint、型チェックが必要な場合は、そのプロジェクトの `AGENTS.md`、README、CI 設定、package manifest を確認してください。
