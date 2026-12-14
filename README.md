# Academic Agent Instructions

研究者向けの Codex グローバル指示・個人作成 Skill・研究用 R テンプレートを、最小構成で安全に導入・保守するための配布リポジトリです。

共通の判断原則と安全境界を軽量なグローバル指示（`global/`）にまとめ、R・tidyverse・Quarto・Air・ggplot2 に固有のプロジェクト規約は研究用テンプレート（[`templates/research-r/`](templates/research-r/)）へ分離しています（表データ更新・Rパッケージ不足・report/book生成・保存済みRDS要約の共通実行規則のみグローバル既定に含みます）。

初めて使う研究者およびラボ共有向けの案内は Quarto Book（[`_book/index.html`](_book/index.html)、正本は [`man/`](man/)）、個人Skillの一覧は [`SKILLS.md`](SKILLS.md)、変更履歴は [`NEWS.md`](NEWS.md) を参照してください。

## 配布構成

| パス | 役割 |
| --- | --- |
| [`global/AGENTS.md.in`](global/AGENTS.md.in) | グローバル `AGENTS.md` の正本（8 KiB 以下） |
| [`global/docs/`](global/docs/) | タスクに応じて参照する条件付き詳細文書（索引・批判的検討と証拠・図表と配色・`astr`） |
| [`.agents/skills/`](.agents/skills/) | 個人作成 Skill（10件）の正本。グローバル環境からはリンクで参照 |
| [`templates/research-r/`](templates/research-r/) | 研究用 R プロジェクト向けのローカル指示、`air.toml`、作図 helper、Git hook |
| [`prompts/`](prompts/) | Codex にグローバル指示の導入・更新を依頼する定型プロンプト |
| [`scripts/`](scripts/) | グローバル指示と個人Skillの検査・導入・退避・検証・ロールバック用スクリプト（Bash / Python） |
| [`man/`](man/)・[`_book/`](_book/) | ラボ向けマニュアル（Quarto Book）の正本と生成済みHTML |
| [`INSTALL.md`](INSTALL.md) | 導入条件、手順、ロールバックの詳細 |
| [`SKILLS.md`](SKILLS.md) | 個人Skill 10件の用途、導入方法、保守方針 |
| [`docs/maintenance-contract.md`](docs/maintenance-contract.md) | 配布物の境界と変更時の検証契約 |

## クイックスタート（macOS / Linux / WSL）

既定の導入先は `$CODEX_HOME`（未設定時は `~/.codex`）です。導入処理は配布元 commit を記録するため、作業ツリーを clean にしてから実行します（編集中でも `bash scripts/check-global-distribution.sh` による静的検査は実行できます）。

### 1. グローバル指示の導入

```sh
bash scripts/manage-global.sh inspect
bash scripts/manage-global.sh dry-run
bash scripts/manage-global.sh install
bash scripts/manage-global.sh validate
```

Codex に導入・更新を任せる場合は [`prompts/install-or-update-global-instructions.md`](prompts/install-or-update-global-instructions.md) を指定して依頼できます。導入後の instruction chain は新しい Codex run から有効になります。

### 2. 個人Skillのリンク導入

必要な Skill 名を `--skill` で指定して `$CODEX_HOME/skills/` へリンクします（全10件を一括導入する場合のみ `--skill` を省略します）。

```sh
bash scripts/manage-personal-skills.sh inspect --skill research-project-reorganization
bash scripts/manage-personal-skills.sh dry-run --skill research-project-reorganization
bash scripts/manage-personal-skills.sh install --skill research-project-reorganization
bash scripts/manage-personal-skills.sh validate --skill research-project-reorganization
```

既存の同名パスは上書きせず `$CODEX_HOME/backups/personal-skills/` へ退避します。カスタム導入先やロールバック手順は [`INSTALL.md`](INSTALL.md) を参照してください。

### 3. 研究用 R テンプレートの導入

必要な R プロジェクトにだけ [`templates/research-r/`](templates/research-r/) を導入します。既存ファイルを機械的に上書きしないよう、事前に [`templates/research-r/README.md`](templates/research-r/README.md) を確認してください。

## 保守と検証

```sh
# グローバル配布物の静的検査
bash scripts/check-global-distribution.sh

# 個人Skill構造と導入・hookテスト一式
bash scripts/check-skills.sh

# Quarto Bookの再生成（man/ 変更時）
quarto render man
```

Pull Request では [`.github/workflows/validation.yml`](.github/workflows/validation.yml) が `check-global-distribution.sh` と `check-skills.sh` を自動実行します。仕様の詳細は [OpenAI Docs の AGENTS.md ガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md)および [`docs/maintenance-contract.md`](docs/maintenance-contract.md) を参照してください。
