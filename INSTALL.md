# グローバル学術指示の導入

このリポジトリは、自己完結したグローバル `AGENTS.md` と、必要なときだけ読む詳細文書を配布します。

導入先は `$CODEX_HOME` です。
`CODEX_HOME` が未設定の場合は `~/.codex` を使います。

以後の手動確認とロールバックでは、実際の導入先を別名の変数へ設定します。

```sh
GLOBAL_CODEX_HOME=${CODEX_HOME:-"$HOME/.codex"}
```

## 導入されるファイル

導入スクリプトは、次の実体ファイルをコピーします。
シンボリックリンクは作成しません。

```text
$CODEX_HOME/
├── AGENTS.md
└── academic-agent-instructions/
    ├── docs/
    └── install-metadata.txt
```

`install-metadata.txt` には、導入日時、配布元commit、配布元パス、退避先を記録します。

研究用Rプロジェクトの規則と `air.toml` はグローバル導入に含まれません。
必要なプロジェクトへ `templates/research-r/` を別途コピーしてください。

## 導入前の条件

導入は、次の条件をすべて満たす場合だけ進みます。

- 配布元がcleanなGit作業ツリーである。
- `global/AGENTS.md.in` と `global/docs/` が存在する。
- `$CODEX_HOME/AGENTS.override.md` が存在しない。
- 導入元と導入先にシンボリックリンクがない。
- `$CODEX_HOME` が絶対パスであり、ファイルシステムルート、ユーザーhome、OSの上位ディレクトリ、配布元リポジトリではない。
- `$CODEX_HOME` の親ディレクトリが存在する。

作業ツリーがdirtyな場合に停止するため、導入元commitと導入内容の対応が崩れません。

## 変更を伴わない検査

配布元のテンプレートを編集した場合は、dirtyな作業ツリーのまま検査できます。

```sh
bash scripts/check-global-distribution.sh
```

この検査は仮の絶対パスを埋め込んだ完成形を一時領域へ生成し、導入時と同じ静的検査を実行します。

最初にdry runを実行します。

```sh
bash scripts/install-global.sh --dry-run
```

dry runは一時ディレクトリへ完成形を生成します。
`$CODEX_HOME` の既存ファイル、バックアップ、ロックは変更しません。

別の導入先を検査する場合は、絶対パスを指定します。

```sh
GLOBAL_CODEX_HOME=/absolute/path/to/.codex
bash scripts/install-global.sh --dry-run --codex-home /absolute/path/to/.codex
```

以後の検査とロールバックでも同じ `GLOBAL_CODEX_HOME` を使います。
`--codex-home` の指定だけではshell変数は更新されません。

## 導入

dry runが成功した後、導入を実行します。

```sh
bash scripts/install-global.sh
```

カスタム導入先へ実際に配置する場合は、確認用変数とCLI引数を同じ絶対パスにします。

```sh
GLOBAL_CODEX_HOME=/absolute/path/to/.codex
bash scripts/install-global.sh --codex-home "$GLOBAL_CODEX_HOME"
```

スクリプトは同一ファイルシステム上の一時ディレクトリへ全ファイルを準備します。
すべてのMarkdownにある `{{GLOBAL_DOCS_ROOT}}` を、導入先の解決済み絶対パスへ置換します。

静的検査が成功した後、既存の `AGENTS.md` と詳細文書ライブラリを次の場所へ移します。

```text
$CODEX_HOME/backups/academic-agent-instructions/YYYYMMDDTHHMMSSZ/
```

その後、準備した二つの実体を導入先へ移します。
途中で失敗した場合は、同じ実行内で以前の二つの実体を復元します。

導入後のinstruction chainは、新しいCodex runから有効になります。

## 静的検査

静的検査は導入スクリプトから自動実行されます。
完成済みの導入先だけを再検査する場合は、次のように実行します。

```sh
bash scripts/validate-global-install.sh \
  --bundle-root "$GLOBAL_CODEX_HOME" \
  --reference-docs-root "$GLOBAL_CODEX_HOME/academic-agent-instructions/docs"
```

このコマンドは、導入先の詳細文書が存在する場合に物理的な絶対パスへ正規化して検査します。

検査項目は次のとおりです。

- `AGENTS.md` が8KiB以下である。
- 未解決のプレースホルダーが残っていない。
- プロジェクト相対の `docs/instruction/` と配布元相対の `global/docs/` が残っていない。
- 絶対パスで参照された詳細文書がすべて存在する。
- グローバル `AGENTS.md` と詳細文書にRプロジェクト固有の道具が残っていない。
- 配置一式にシンボリックリンクがない。

## ロールバック

導入時の出力または `install-metadata.txt` で `backup_directory` を確認します。
以下では、その値を `BACKUP_DIRECTORY` と表記します。

最初に、現在の導入物と退避物を確認してください。

```sh
ls -ld "$GLOBAL_CODEX_HOME/AGENTS.md" \
  "$GLOBAL_CODEX_HOME/academic-agent-instructions" \
  "$BACKUP_DIRECTORY"
```

現在の導入物を失わないように、別名へ移します。
`ROLLBACK_TIMESTAMP` には重複しないUTC時刻を指定してください。

```sh
mkdir -p "$GLOBAL_CODEX_HOME/backups/academic-agent-instructions/rollback-$ROLLBACK_TIMESTAMP"
mv "$GLOBAL_CODEX_HOME/AGENTS.md" \
  "$GLOBAL_CODEX_HOME/backups/academic-agent-instructions/rollback-$ROLLBACK_TIMESTAMP/AGENTS.md"
mv "$GLOBAL_CODEX_HOME/academic-agent-instructions" \
  "$GLOBAL_CODEX_HOME/backups/academic-agent-instructions/rollback-$ROLLBACK_TIMESTAMP/academic-agent-instructions"
```

退避先に以前の実体がある場合だけ、それぞれを復元します。

```sh
mv "$BACKUP_DIRECTORY/AGENTS.md" "$GLOBAL_CODEX_HOME/AGENTS.md"
mv "$BACKUP_DIRECTORY/academic-agent-instructions" \
  "$GLOBAL_CODEX_HOME/academic-agent-instructions"
```

初回導入など、`previous_agents=false` または `previous_library=false` の対象には以前の実体がありません。
その場合は、対応する復元コマンドを実行しないでください。

ロールバック後も、新しいCodex runでinstruction chainを確認します。
