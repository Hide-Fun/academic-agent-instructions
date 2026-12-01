# Academic Agent Instructions

グローバル既定には、表データ更新・Rパッケージ不足・report/book生成・保存済みRDSの要約に関する実行規則を含めます。以下のR固有規則の分離・混入防止は、この明示された共通実行規則を除く研究プロジェクトの規約に適用します。

研究者向けの Codex 指示セットと個人作成 Skill を、安全に導入・保守するための配布リポジトリです。

すべてのプロジェクトに共通する学術的な判断基準を、軽量なグローバル指示として提供します。R、tidyverse、Quarto、Air、ggplot2 に固有の規則は研究用 R プロジェクトテンプレートへ分離しているため、必要な環境でだけ有効化できます。

Quarto Bookの [`_book/index.html`](_book/index.html) は、初心者向けの「はじめて使う」2章と、共同研究者向けの「ラボの基盤として使う」4章で構成しています。基礎と最初の依頼から、基盤の設計、共同作業、導入と日常運用、実装例へ進めます。現在のSkill配布構成は [`SKILLS.md`](SKILLS.md)、Bookの正本と表示資材は [`man/`](man/) にあります。

リリースごとの主な変更と、次回リリースに向けた更新は [`NEWS.md`](NEWS.md) に記録します。

原稿やresults一式の指定成果を再現し、理解・修正・再実行できる構成へ整理する場合は、[`research-project-reorganization`](.agents/skills/research-project-reorganization/SKILL.md) を使います。仕様確定と段階commit、差分検証、README・Quarto Book・単独HTMLと環境記録の作成を経て、依頼範囲の共有まで進めます。

個人Skillは、指定維持の4件（`create-docx-redline-diff`、`research-project-reorganization`、`edit-xlsx-preserving-format`、`rdna-phylogeny`）と依存先7件の計11件です。現行一覧と依存関係は[SKILLS.md](SKILLS.md)を参照してください。その他の62件は退避せず削除しました。

## 特徴

- 主張や論文を、論理、方法、再現性、代替説明の観点から批判的に検討する。
- タスクに必要な詳細文書だけを選んで読み、通常時のコンテキスト消費を抑える。
- グローバル規則と R 固有規則を分離し、無関係なプロジェクトへの混入を防ぐ。
- 導入前の検査、dry run、既存ファイルの退避、導入後の検証、ロールバックを OS 別スクリプトで行う。
- 既存の override、symlink、junction、dirty な配布元などを検出した場合は、安全側に停止する。
- 個人作成 Skill の実体を `.agents/skills/` に集約し、グローバル環境ではこの正本へのリンクとして利用する。
- 公式・第三者 standalone Skill はURL、commit、path、内容ハッシュを固定し、検証後に配置する。

## 配布構成

| パス | 役割 |
| --- | --- |
| [`global/AGENTS.md.in`](global/AGENTS.md.in) | グローバル `AGENTS.md` の正本 |
| [`global/docs/`](global/docs/) | タスクに応じて参照する、言語や解析環境に依存しない詳細文書 |
| [`templates/research-r/`](templates/research-r/) | 研究用 R プロジェクト向けのローカル指示、Air 設定、Git hook |
| [`prompts/`](prompts/) | Codex に定型作業を依頼する、そのまま参照可能なプロンプト |
| [`.agents/skills/`](.agents/skills/) | 個人作成 Skill の正本。リポジトリ内利用とグローバルリンクの共通ソース |
| [`skills.lock.json`](skills.lock.json) | 公式・第三者 standalone Skill の配布元、commit、内容ハッシュ |
| [`SKILLS.md`](SKILLS.md) | Skillの分類、配布元、セットアップ、安全境界 |
| [`ATOMIC_ANALYSIS_SKILLS.md`](ATOMIC_ANALYSIS_SKILLS.md) | 原子的解析Skillの用途、入力契約、未確定条件、静的検証の限界 |
| [`NEWS.md`](NEWS.md) | リリース済みおよび次回リリース向けの変更履歴 |
| [`man/`](man/) | Quarto Bookの正本、構成、テーマ、表示資材 |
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

### 全 standalone Skill のセットアップ

個人作成Skillのリンクと、commit固定した公式・第三者Skillの配置をまとめて行えます。状態確認とdry runの後に導入してください。

```sh
bash scripts/setup-skills.sh inspect
bash scripts/setup-skills.sh dry-run
bash scripts/setup-skills.sh install
bash scripts/setup-skills.sh validate
```

native Windowsでは `scripts/setup-skills.ps1` の同名モードを使います。既存の同名パスは上書きせず、個人Skillは `$CODEX_HOME/backups/personal-skills/`、公式・外部Skillは `$CODEX_HOME/backups/locked-skills/` へ退避します。リンク先はこのcheckoutなので、リポジトリを移動した場合は再導入が必要です。配布元と安全条件の詳細は [`SKILLS.md`](SKILLS.md) を参照してください。

## Codex から管理する

グローバル指示はOS別の `scripts/manage-global.*`、個人Skillは `scripts/manage-personal-skills.*` で管理します。導入管理用Skillは廃止したため、[INSTALL.md](INSTALL.md)のコマンドを直接使用してください。

個人Skillのグローバル導入は、依頼された名前だけを `--skill`（PowerShellは `-Skill`）で指定するのが既定です。コピーは作らず、同じ正本への既存リンクはそのまま維持します。正本を更新した場合も再導入は不要です。対象指定を省略する全件操作は、全件導入を依頼された場合に使います。

Codex に導入または更新を任せる場合は、[`prompts/install-or-update-global-instructions.md`](prompts/install-or-update-global-instructions.md) を開き、次の一文を送れば、OS別スクリプトの選択から検査までを開始できます。

```text
prompts/install-or-update-global-instructions.md を読み、書かれている依頼を実行してください。
```

実際にファイルを変更する前に、解決された `CODEX_HOME` と操作を既存の依頼・承認に照合します。同じ範囲が許可済みなら、新しい会話承認を挟まず実行します。

`install` と `rollback` には利用者の明示的な依頼または承認が必要です。同じ対象・操作がすでに依頼されていれば、実行環境上の承認を除き、確認を繰り返しません。初回導入など、リポジトリローカル skill をまだ利用できない場合は、上記の OS 別スクリプトを直接使用できます。

## 研究用 R テンプレート

R 固有の規則はグローバル導入に含まれません。必要なプロジェクトにだけ [`templates/research-r/`](templates/research-r/) の内容を導入します。

テンプレートには次のものが含まれます。

- プロジェクトローカルの `AGENTS.md`
- Air のプロジェクト設定 `air.toml`
- R、tidyverse、Quarto、再現性、作図、論文表に関する条件付きガイド
- 同名 SVG に差分がない PDF を commit 対象から外す、任意の pre-commit hook

既存ファイルや Git hook を機械的に上書きしないため、導入前に [`templates/research-r/README.md`](templates/research-r/README.md) の手順を確認してください。

## 保守と検証

マニュアルを変更した場合は、Quarto Bookを再生成します。

```sh
quarto render man
```

マニュアルの数値比較図は本文の表から生成します。設定値やベンチマーク表を更新した場合は、`python3 scripts/generate-manual-charts.py`で図を更新してからBookを再生成します。`--check`を付けると本文と図の一致を検査できます。

グローバル配線または詳細文書を変更した場合は、次を実行します。

```sh
bash scripts/check-global-distribution.sh
```

この検査では、生成後のグローバル `AGENTS.md` が 8 KiB 以下であること、未解決のプレースホルダーや不正な相対参照がないこと、R 固有規則がグローバル配布物へ混入していないことなどを確認します。

Pull Requestでは [`.github/workflows/validation.yml`](.github/workflows/validation.yml) がUbuntu上でこの検査と `scripts/check-skills.sh` を実行し、`Global distribution` と `Skill distribution` のstatus checkを報告します。Quarto Bookの再生成、Rのmock解析、native Windows・WSLでの確認、networkを伴う導入・rollback、生成物の目視確認はCIに含めず、変更内容に応じてローカルで実施します。

導入処理を変更した場合は、Bash版とPowerShell版のインターフェース、および本書と `INSTALL.md` の安全境界を一致させてください。Skill配布は `scripts/check-skills.sh` で個人Skill構造、lock、管理スクリプトを検査し、一時的な `CODEX_HOME` でリンクと固定Skillの退避、配置、検証、rollbackを回帰確認します。R テンプレートを変更した場合の確認項目は [`templates/research-r/README.md`](templates/research-r/README.md) にあります。

原子的解析Skillの現行配布は0件です。台帳と検出対象が一致することは、次のオフライン検査で確認できます。

```sh
python3 -B scripts/check-atomic-analysis-skills.py --root .
```

検査対象は現行配布台帳 `scripts/atomic-analysis-active-index.json` に列挙したSkillに限り、配布終了後の対象が空であることを確認します。既存の研究用helperや元の解析スクリプトは実行しません。この検査は `scripts/check-skills.sh` にも含まれます。

## Codex の instruction chain

Codex は `$CODEX_HOME`（既定は `~/.codex`）の `AGENTS.md` をグローバル指示として読みます。プロジェクト側では、作業ディレクトリに近い `AGENTS.md` ほど具体的な指示として後から追加されます。

この配布物は instruction chain の既定上限を変更せず、グローバル `AGENTS.md` を 8 KiB 以下に保ちます。仕様の正本は [OpenAI Docs の AGENTS.md ガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md)を参照してください。
