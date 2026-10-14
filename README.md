# Academic Agent Instructions

グローバル既定には、表データ更新・Rパッケージ不足・report/book生成・保存済みRDSの要約に関する実行規則を含めます。以下のR固有規則の分離・混入防止は、この明示された共通実行規則を除く研究プロジェクトの規約に適用します。

研究者向けの Codex 指示セットと個人作成 Skill を、安全に導入・保守するための配布リポジトリです。

すべてのプロジェクトに共通する学術的な判断基準を、軽量なグローバル指示として提供します。R、tidyverse、Quarto、Air、ggplot2 に固有の規則は研究用 R プロジェクトテンプレートへ分離しているため、必要な環境でだけ有効化できます。

Quarto Bookの [`_book/index.html`](_book/index.html) は、初心者向けの「はじめて使う」2章と、共同研究者向けの「ラボの基盤として使う」4章で構成しています。基礎と最初の依頼から、基盤の設計、共同作業、導入と日常運用、実装例へ進めます。現在のSkill配布構成は [`SKILLS.md`](SKILLS.md)、Bookの正本と表示資材は [`man/`](man/) にあります。

リリースごとの主な変更と、次回リリースに向けた更新は [`NEWS.md`](NEWS.md) に記録します。

原稿やresults一式の指定成果を再現し、理解・修正・再実行できる構成へ整理する場合は、[`research-project-reorganization`](.agents/skills/research-project-reorganization/SKILL.md) を使います。仕様確定と段階commit、差分検証、README・Quarto Book・単独HTMLと環境記録の作成を経て、依頼範囲の共有まで進めます。

解析スクリプトから抽出した再利用可能な手順仕様は、[`ATOMIC_ANALYSIS_SKILLS.md`](ATOMIC_ANALYSIS_SKILLS.md) の現行28 Skill一覧を参照してください。初回66件のうち同位体統計3件は [`isotope-statistical-processing`](.agents/skills/isotope-statistical-processing/SKILL.md) へ、GLM・GLMM関連15件は [`glm-glmm-modeling`](.agents/skills/glm-glmm-modeling/SKILL.md) へ統合し、季節別同位体作図2件は配布対象から削除しました。2026年9月17日のAstra最適化で9入口を4 Skillへ統合し、R文書配線Skillを追加しました。個人作成Skillは計73件です（通常利用対象68件、submission-check系の非推奨5件）。[統合先と移行条件](docs/skill-consolidation-2026-09.md)を参照してください。非推奨の範囲と互換性維持方針は [`SKILLS.md`](SKILLS.md#非推奨の個人skill) を参照してください。

[`collective-manuscript-writing`](.agents/skills/collective-manuscript-writing/SKILL.md) は、独立した文献サーベイ、原稿評価、文体評価と、多数決による修正採択を組み合わせます。文献サーベイは3件、初稿作成と編集は `gpt-5.6-sol / high` を既定とし、JSON manifestで設定を変更できます。

`glm-glmm-modeling` は、モデル構成の推奨とユーザー確認、適合結果・DHARMa診断を踏まえた改訂、承認済みモデルのemmeans比較・RDS／CSV保存を3段階で進めます。確認なしにモデルの選択や改訂を確定しません。

[`github-issue-collaboration`](.agents/skills/github-issue-collaboration/SKILL.md) は、共有Issueから各agentが未着手の開発・研究タスクを選び、作業前のpullと作業後のcommit・pushで引き継ぐ手順です。候補がなければrepo全体を読み取りで調査して課題を提案・作成します。`in-progress` は作業中、`memo` は作業対象外、`manual-check` は影響の大きい変更の人間確認待ちを示します。完了後は `need_final_check` を付けて待ち、ユーザーが `pass_check` を付けたIssueを次回巡回で閉じます。対象repoでの初回自律実行前にGitHub認証・権限、project-local rules、Codex設定領域と分離したGit管理外のproject内一時領域を確認し、必要なセットアップだけ一度承認を求めます。認証・repo権限の読取り確認がsandbox制約で失敗し得る場合は、同じcommandをsandbox外で1回だけ自動再試行します。セットアップ後はversioned manifest、再開可能なcycle state、外部操作marker、決定的claim、件数・時間budgetを使い、通常サイクルを操作ごとの承認なしで進めます。変更または解析出力を伴うcycleは、source checkoutがcleanでも登録済みの書込み可能なIssue専用worktreeで開始し、保護pathへの個別の書込み承認を避けます。PR運用のrepoでは、同一repo・検証済みHEAD・CI・review・merge方式を再確認し、HEAD SHAを固定したcommandだけで自律mergeします。

`integrated-artifact-design`は、成果物の目的・構造・内容・根拠・表現・実装を合わせて設計・批評するSkillです。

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

このリポジトリを Codex で開くと、`manage-academic-agent-instructions` skill を利用できます。skill は native Windows、WSL、macOS、Linux を区別し、グローバル指示または個人作成 Skill リンクに対する `inspect`、`dry-run`、`install`、`validate`、`rollback` の適切な操作と対象パスを確認します。

個人Skillのグローバル導入は、依頼された名前だけを `--skill`（PowerShellは `-Skill`）で指定するのが既定です。コピーは作らず、同じ正本への既存リンクはそのまま維持します。正本を更新した場合も再導入は不要です。対象指定を省略する全件操作は、全件導入を依頼された場合に使います。

Codex に導入または更新を任せる場合は、[`prompts/install-or-update-global-instructions.md`](prompts/install-or-update-global-instructions.md) を開き、次の一文を送れば、skill の選択から検査までを開始できます。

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

導入処理を変更した場合は、Bash 版と PowerShell 版のインターフェース、および `.agents/skills/manage-academic-agent-instructions/` の安全境界を一致させてください。Skill配布は `scripts/check-skills.sh` で個人Skill構造、lock、管理スクリプトを検査し、一時的な `CODEX_HOME` でリンクと固定Skillの退避、配置、検証、rollbackを回帰確認します。R テンプレートを変更した場合の確認項目は [`templates/research-r/README.md`](templates/research-r/README.md) にあります。

原子的解析Skillだけをオフライン検証する場合は、次を実行します。

```sh
python3 -B scripts/check-atomic-analysis-skills.py --root .
```

検査対象は現行配布台帳 `scripts/atomic-analysis-active-index.json` に列挙したSkillに限り、仕様ファイル・検証器・最小contract testの内容hashを確認してから、その構造検査だけを実行します。既存の研究用helperや元の解析スクリプトは実行しません。この検査は `scripts/check-skills.sh` にも含まれます。

## Codex の instruction chain

Codex は `$CODEX_HOME`（既定は `~/.codex`）の `AGENTS.md` をグローバル指示として読みます。プロジェクト側では、作業ディレクトリに近い `AGENTS.md` ほど具体的な指示として後から追加されます。

この配布物は instruction chain の既定上限を変更せず、グローバル `AGENTS.md` を 8 KiB 以下に保ちます。仕様の正本は [OpenAI Docs の AGENTS.md ガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md)を参照してください。
