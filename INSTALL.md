# グローバル学術指示と個人Skillの導入

このリポジトリは、自己完結したグローバル `AGENTS.md`、必要時だけ参照する詳細文書（`global/docs/`）、および個人作成Skill（`.agents/skills/`）を macOS / Linux / WSL 環境へ安全に導入します。

導入先は `$CODEX_HOME`（未設定時は `~/.codex`）です。WSL や SSH リモートサーバーでは、実際に Codex を動かす側の環境で実行してください。

```sh
GLOBAL_CODEX_HOME=${CODEX_HOME:-"$HOME/.codex"}
```

## 1. グローバル指示の導入

導入スクリプトはシンボリックリンクを使わず、実体ファイルを配置します。既存の `AGENTS.md` やライブラリがある場合は `$CODEX_HOME/backups/academic-agent-instructions/<timestamp>/` へ退避し、途中で失敗した場合は自動復元します。

```text
$CODEX_HOME/
├── AGENTS.md
└── academic-agent-instructions/
    ├── docs/
    └── install-metadata.txt
```

### 導入前の条件

- 配布元リポジトリの Git 作業ツリーが clean であること（編集中は `bash scripts/check-global-distribution.sh` で静的検査のみ実行可能）
- `$CODEX_HOME/AGENTS.override.md` が存在せず、導入元・導入先にシンボリックリンクがないこと
- `$CODEX_HOME` が安全な絶対パス（ルート、`$HOME` 直下、システムディレクトリ、配布元リポジトリ内ではない）であり、親ディレクトリが存在すること
- Bash、Git、Perl が利用できること

### 検査・導入・検証

```sh
bash scripts/manage-global.sh inspect
bash scripts/manage-global.sh dry-run
bash scripts/manage-global.sh install
bash scripts/manage-global.sh validate
```

カスタム導入先を指定する場合は `--codex-home "$GLOBAL_CODEX_HOME"` を付けます。導入後の instruction chain は新しい Codex run から有効になります。

### ロールバック

`install-metadata.txt` の `backup_directory` を確認し、明示指定して復元します。

```sh
bash scripts/manage-global.sh rollback \
  --codex-home "$GLOBAL_CODEX_HOME" \
  --backup "$BACKUP_DIRECTORY"
```

## 2. 個人作成Skillのリンク管理

個人作成Skill（全10件、一覧は [`SKILLS.md`](SKILLS.md)）はコピーを作らず、正本へのディレクトリリンクを作成します。正本を更新した場合も再導入は不要です（checkout を移動した場合のみ再導入してください）。

```text
$CODEX_HOME/skills/<skill-name> -> <repository>/.agents/skills/<skill-name>
```

通常は必要な Skill 名を `--skill` で指定します（複数指定は `--skill name1 --skill name2`、全10件の一括操作のみ省略可）。既存の同名パスは `$CODEX_HOME/backups/personal-skills/<timestamp>/existing/` へ退避されます。

```sh
bash scripts/manage-personal-skills.sh inspect --codex-home "$GLOBAL_CODEX_HOME" --skill research-project-reorganization
bash scripts/manage-personal-skills.sh dry-run --codex-home "$GLOBAL_CODEX_HOME" --skill research-project-reorganization
bash scripts/manage-personal-skills.sh install --codex-home "$GLOBAL_CODEX_HOME" --skill research-project-reorganization
bash scripts/manage-personal-skills.sh validate --codex-home "$GLOBAL_CODEX_HOME" --skill research-project-reorganization
```

退避先へ戻す場合は `rollback` を使います（現在のリンク先が変更されている場合は安全のため停止します）。

```sh
bash scripts/manage-personal-skills.sh rollback \
  --codex-home "$GLOBAL_CODEX_HOME" \
  --backup /absolute/path/to/backup
```

リポジトリから削除された旧Skillのリンクが既存の `$CODEX_HOME/skills/` に残っている場合は、リンク先を確認したうえで個別に `unlink` 等で整理してください（実体ディレクトリや別リポジトリへの独自リンクを無断削除しないでください）。

## 3. 研究用Rテンプレート

R固有の規則はグローバル導入に含まれません。必要なプロジェクトへ [`templates/research-r/`](templates/research-r/) を導入してください（手順は [`templates/research-r/README.md`](templates/research-r/README.md) を参照）。
