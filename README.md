# Academic Agent Instructions

研究者向けの Codex 指示セットを、安全に導入・保守するための配布リポジトリです。

すべてのプロジェクトに共通する学術的な判断基準を、軽量なグローバル指示として提供します。R、tidyverse、Quarto、Air、ggplot2 に固有の規則は研究用 R プロジェクトテンプレートへ分離しているため、必要な環境でだけ有効化できます。

リポジトリ全体の構成、AGENTS、skill、hook、導入とロールバックは、standalone HTML の [`MANUAL.html`](MANUAL.html) で確認できます。

## 特徴

- 主張や論文を、論理、方法、再現性、代替説明の観点から批判的に検討する。
- タスクに必要な詳細文書だけを選んで読み、通常時のコンテキスト消費を抑える。
- グローバル規則と R 固有規則を分離し、無関係なプロジェクトへの混入を防ぐ。
- 導入前の検査、dry run、既存ファイルの退避、導入後の検証、ロールバックを OS 別スクリプトで行う。
- 既存の override、symlink、junction、dirty な配布元などを検出した場合は、安全側に停止する。

## 配布構成

| パス | 役割 |
| --- | --- |
| [`global/AGENTS.md.in`](global/AGENTS.md.in) | グローバル `AGENTS.md` の正本 |
| [`global/docs/`](global/docs/) | タスクに応じて参照する、言語や解析環境に依存しない詳細文書 |
| [`templates/research-r/`](templates/research-r/) | 研究用 R プロジェクト向けのローカル指示、Air 設定、Git hook |
| [`prompts/`](prompts/) | Codex に定型作業を依頼する、そのまま参照可能なプロンプト |
| [`.agents/skills/manage-academic-agent-instructions/`](.agents/skills/manage-academic-agent-instructions/) | 実行環境と導入先を確認し、適切な管理操作を選ぶリポジトリローカル skill |
| [`.agents/skills/create-docx-redline-diff/`](.agents/skills/create-docx-redline-diff/) | 2つの Word 原稿を比較し、細粒度の変更履歴付き DOCX を作成する skill |
| [`.agents/skills/edit-xlsx-preserving-format/`](.agents/skills/edit-xlsx-preserving-format/) | 既存 XLSX の書式と構造を保ちながら局所編集する skill |
| [`.agents/skills/new-phytologist-submission-check/`](.agents/skills/new-phytologist-submission-check/) | New Phytologist の原稿・Supporting Information・投稿パッケージを監査する skill |
| [`.agents/skills/mycorrhiza-submission-check/`](.agents/skills/mycorrhiza-submission-check/) | Mycorrhiza の原稿・ESM・Online Resource を監査する skill |
| [`.agents/skills/annals-of-botany-submission-check/`](.agents/skills/annals-of-botany-submission-check/) | Annals of Botany の原稿・補足資料・段階別投稿パッケージを監査する skill |
| [`.agents/skills/bmc-plant-biology-submission-check/`](.agents/skills/bmc-plant-biology-submission-check/) | BMC Plant Biology の原稿・Additional file・投稿パッケージを監査する skill |
| [`.agents/skills/journal-submission-shared/`](.agents/skills/journal-submission-shared/) | 4誌別投稿監査 skill が共有する決定論的 CLI、契約、テンプレート |
| [`scripts/`](scripts/) | 配布物の検査、導入、検証、退避、ロールバックを行う OS 別スクリプト |
| [`INSTALL.md`](INSTALL.md) | 導入条件、OS 別手順、ロールバックの詳細 |

グローバル `AGENTS.md` は、日本語出力、学術的な批判姿勢、安全な変更境界を自己完結して保持します。詳細文書は該当タスクでだけ参照されます。

## クイックスタート

導入処理は配布元 commit を記録するため、dry run または実際の導入を行う前に、このリポジトリの作業ツリーを clean にしてください。テンプレートの編集中は、作業ツリーが dirty なままでも次の静的検査を実行できます。

```sh
bash scripts/check-global-distribution.sh
```

### macOS、Linux、WSL

まず導入先の状態を確認し、ファイルを変更しない dry run を実行します。

```sh
bash scripts/manage-global.sh inspect
bash scripts/manage-global.sh dry-run
```

結果と導入先を確認した後、グローバル指示を導入します。

```sh
bash scripts/manage-global.sh install
```

### Native Windows

PowerShell では次のコマンドを使います。

```powershell
& .\scripts\manage-global.ps1 -Mode Inspect
& .\scripts\manage-global.ps1 -Mode DryRun
& .\scripts\manage-global.ps1 -Mode Install
```

既定の導入先は `$CODEX_HOME`、未設定の場合はユーザーの `~/.codex` です。WSL と native Windows は別環境として扱い、実際に Codex を使う側の `CODEX_HOME` へ導入してください。カスタム導入先、検証、ロールバックを含む完全な手順は [`INSTALL.md`](INSTALL.md) を参照してください。

導入後の instruction chain は、新しい Codex run から有効になります。

## Codex から管理する

このリポジトリを Codex で開くと、`manage-academic-agent-instructions` skill を利用できます。skill は native Windows、WSL、macOS、Linux を区別し、`inspect`、`dry-run`、`install`、`validate`、`rollback` の適切な操作と対象パスを確認します。

Codex に導入または更新を任せる場合は、[`prompts/install-or-update-global-instructions.md`](prompts/install-or-update-global-instructions.md) を開き、次の一文を送れば、skill の選択から検査までを開始できます。

```text
prompts/install-or-update-global-instructions.md を読み、書かれている依頼を実行してください。
```

実際にファイルを変更する直前には、解決された `CODEX_HOME` を示して Codex が承認を求めます。

`install` と `rollback` は既存ファイルを変更するため、実行直前に利用者の明示的な許可が必要です。初回導入など、リポジトリローカル skill をまだ利用できない場合は、上記の OS 別スクリプトを直接使用できます。

## 研究用 R テンプレート

R 固有の規則はグローバル導入に含まれません。必要なプロジェクトにだけ [`templates/research-r/`](templates/research-r/) の内容を導入します。

テンプレートには次のものが含まれます。

- プロジェクトローカルの `AGENTS.md`
- Air のプロジェクト設定 `air.toml`
- R、tidyverse、Quarto、再現性、作図、論文表に関する条件付きガイド
- 同名 SVG に差分がない PDF を commit 対象から外す、任意の pre-commit hook

既存ファイルや Git hook を機械的に上書きしないため、導入前に [`templates/research-r/README.md`](templates/research-r/README.md) の手順を確認してください。

## 保守と検証

グローバル配線または詳細文書を変更した場合は、次を実行します。

```sh
bash scripts/check-global-distribution.sh
```

この検査では、生成後のグローバル `AGENTS.md` が 8 KiB 以下であること、未解決のプレースホルダーや不正な相対参照がないこと、R 固有規則がグローバル配布物へ混入していないことなどを確認します。

導入処理を変更した場合は、Bash 版と PowerShell 版のインターフェース、および `.agents/skills/manage-academic-agent-instructions/` の安全境界を一致させてください。R テンプレートを変更した場合の確認項目は [`templates/research-r/README.md`](templates/research-r/README.md) にあります。

## Codex の instruction chain

Codex は `$CODEX_HOME`（既定は `~/.codex`）の `AGENTS.md` をグローバル指示として読みます。プロジェクト側では、作業ディレクトリに近い `AGENTS.md` ほど具体的な指示として後から追加されます。

この配布物は instruction chain の既定上限を変更せず、グローバル `AGENTS.md` を 8 KiB 以下に保ちます。仕様の正本は [OpenAI Docs の AGENTS.md ガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md)を参照してください。
