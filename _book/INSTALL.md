# グローバル学術指示の導入

このリポジトリは、自己完結したグローバル `AGENTS.md` と、必要なときだけ読む詳細文書を配布します。

導入先は `$CODEX_HOME` です。
`CODEX_HOME` が未設定の場合は `~/.codex` を使います。

このリポジトリには、導入判断を行う `manage-academic-agent-instructions` skillと、変更処理を行うOS別スクリプトがあります。
skillは実行環境と導入先を確認し、`inspect`、`dry-run`、`install`、`validate`、`rollback` のどれを行うかを選びます。
ファイルの配置、退避、検証、失敗時の復元は、macOSとLinuxではBash版、native WindowsではPowerShell版のスクリプトが担当します。

skillは `.agents/skills/manage-academic-agent-instructions/` にあるため、このリポジトリをCodexで開いてから利用できます。
初回導入など、skillをまだ利用できない場合は、この文書のOS別手順からスクリプトを直接実行してください。

WSLはnative Windowsと別の環境として扱います。
Windows側のCodexへ導入する場合はWindows側の `CODEX_HOME` とPowerShell版を使い、WSL内のCodexへ導入する場合はWSL側の `CODEX_HOME` とBash版を使います。
OS名だけで導入先を決めず、実際に利用するCodex側のパスを明示してください。

以後の手動確認とロールバックでは、実際の導入先を別名の変数へ設定します。

```sh
GLOBAL_CODEX_HOME=${CODEX_HOME:-"$HOME/.codex"}
```

native Windowsでは、同じ目的でPowerShell変数を設定します。

```powershell
$GlobalCodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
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

## 全standalone Skillのセットアップ

個人作成Skillのリンクと、`skills.lock.json` で固定したOpenAI公式・第三者Skillの実体配置は、統合スクリプトからまとめて確認できます。

macOS、Linux、WSLでは次を使います。

```sh
bash scripts/setup-skills.sh inspect
bash scripts/setup-skills.sh dry-run
bash scripts/setup-skills.sh install
bash scripts/setup-skills.sh validate
```

native WindowsではPowerShell版を使います。

```powershell
& .\scripts\setup-skills.ps1 -Mode Inspect
& .\scripts\setup-skills.ps1 -Mode DryRun
& .\scripts\setup-skills.ps1 -Mode Install
& .\scripts\setup-skills.ps1 -Mode Validate
```

公式・第三者Skillは、固定したGitHub commitから一時領域へ取得します。全対象について安全なarchive path、link不在、frontmatter名、内容ハッシュを確認した後だけ配置します。既存の同名パスは `$CODEX_HOME/backups/locked-skills/<timestamp>/existing/` へ退避し、配置途中の失敗時は同じ実行内で復元します。

取得したSkill内のスクリプト、外部CLIインストーラー、package managerは自動実行しません。Plugin由来Skillもこのスクリプトではコピーせず、CodexのPlugin管理機構を使います。対象一覧と固定した配布元は [`SKILLS.md`](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/SKILLS.md) を確認してください。

繰り返し導入用のarchive cacheと、networkを使わない導入も選択できます。

```sh
bash scripts/setup-skills.sh install --source-cache /absolute/cache/path
bash scripts/setup-skills.sh install --source-cache /absolute/cache/path --offline
```

```powershell
& .\scripts\setup-skills.ps1 -Mode Install -SourceCache "C:\absolute\cache\path"
& .\scripts\setup-skills.ps1 -Mode Install -SourceCache "C:\absolute\cache\path" -Offline
```

公式・第三者Skillだけを明示した退避先へ戻す場合は、下位管理スクリプトを直接使います。現在のSkill内容が導入時のhashから変わっていれば、安全のため停止します。

```sh
python3 scripts/manage-locked-skills.py rollback \
  --backup /absolute/path/to/backup
```

個人Skillと固定Skillは別々の退避namespaceとtransactionを持つため、統合スクリプトに一括rollbackはありません。

## 個人作成Skillのリンク管理

個人作成Skillの正本は、このリポジトリの `.agents/skills/<skill-name>/` に置きます。
グローバル環境にはコピーを作らず、次の対応となるディレクトリリンクを作成します。

```text
$CODEX_HOME/skills/<skill-name> -> <repository>/.agents/skills/<skill-name>
```

リンク管理スクリプトは正本の `SKILL.md` を列挙するため、[`ATOMIC_ANALYSIS_SKILLS.md`](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/ATOMIC_ANALYSIS_SKILLS.md) の解析仕様37件と、対話型の [`glm-glmm-modeling`](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/glm-glmm-modeling/SKILL.md) を含む個人Skill71件を検出します。名前を別の導入リストへ追加する必要はありません。通常は依頼されたSkillだけを指定し、全件導入を依頼された場合だけ名前指定を省略します。Skillの導入はファイルのリンク作成だけで、元データの読込・解析・作図・Rや解析packageの導入は行いません。

OpenAI公式Skill、第三者配布Skill、plugin cacheは個人作成Skillのリンク管理対象に含めません。公式・第三者standalone Skillは前節のlock管理対象です。
リンク先は現在のcheckoutなので、リポジトリ内の変更はグローバル利用にも反映されます。
checkoutを移動または削除した場合、リンクは無効になるため、新しい場所から再導入してください。

macOS、Linux、WSLでは `--skill` で対象を限定します。複数なら `--skill name1 --skill name2` と繰り返します。

```sh
bash scripts/manage-personal-skills.sh inspect --codex-home /absolute/codex-home --skill collective-manuscript-writing
bash scripts/manage-personal-skills.sh dry-run --codex-home /absolute/codex-home --skill collective-manuscript-writing
bash scripts/manage-personal-skills.sh install --codex-home /absolute/codex-home --skill collective-manuscript-writing
bash scripts/manage-personal-skills.sh validate --codex-home /absolute/codex-home --skill collective-manuscript-writing
```

native Windowsでは同じモードをPowerShell版へ渡します。
ディレクトリのシンボリックリンクを作成できる権限またはDeveloper Modeが必要です。

```powershell
& .\scripts\manage-personal-skills.ps1 -Mode Inspect -CodexHome "C:\absolute\codex-home" -Skill collective-manuscript-writing
& .\scripts\manage-personal-skills.ps1 -Mode DryRun -CodexHome "C:\absolute\codex-home" -Skill collective-manuscript-writing
& .\scripts\manage-personal-skills.ps1 -Mode Install -CodexHome "C:\absolute\codex-home" -Skill collective-manuscript-writing
& .\scripts\manage-personal-skills.ps1 -Mode Validate -CodexHome "C:\absolute\codex-home" -Skill collective-manuscript-writing
```

PowerShellで複数選ぶ場合は `-Skill name1,name2` とします。指定は実在する正本のディレクトリ名に限り、パスやワイルドカードは受け付けません。重複指定は1件として扱い、不明な名前は変更前に拒否します。名前指定を省略する従来の全件操作も維持しています。単独導入のために全件用の `setup-skills` を実行する必要はありません。

既存リンクが同じ正本を参照していれば、検証だけで完了できます。再度 `install` してもリンクは作り直さず、退避も発生しません。正本の更新もリンク経由で反映されるため、再コピーや再導入は不要です。

`install` は、同名の既存ファイル、ディレクトリ、別のリンクを直接上書きしません。
それらを `$CODEX_HOME/backups/personal-skills/<timestamp>/existing/` へ退避し、管理対象名をmanifestへ記録してからリンクを作成します。
配置に失敗した場合は、それまでに移動した既存パスを同じ処理内で復元します。

明示した退避先へ戻す場合だけ `rollback` を使います。復元範囲は退避先のmanifestで決まるため、`--skill` / `-Skill` は併用できません。
現在の対象が期待するリポジトリSkillへのリンクから変更されている場合、ロールバックは停止します。

```sh
bash scripts/manage-personal-skills.sh rollback --backup /absolute/path/to/backup
```

```powershell
& .\scripts\manage-personal-skills.ps1 -Mode Rollback -Backup "C:\absolute\path\to\backup"
```

このリンク配線は、実体ファイルだけを配置するグローバルAGENTSの導入とは独立しています。
グローバルAGENTSと詳細文書ライブラリには、引き続きシンボリックリンクを許可しません。

追加・統合したSkillの検出は、新しいCodex runで確認してください。同位体統計の旧3件は `isotope-statistical-processing` へ、GLM・GLMM・二項前処理・診断・多重比較の旧15件は `glm-glmm-modeling` へ統合済みです。旧名と変更点は [GLM・GLMM移行記録](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/glm-glmm-modeling/references/migration.md) を参照してください。現在の正本だけをリンクし、過去の受入台帳から旧Skillを再配置しないでください。

統合によってグローバル環境を自動変更することはありません。リンク管理スクリプトは正本に存在しない旧名を自動削除しないため、以前のグローバルリンクが残る場合は対象・リンク先・利用者変更を確認して別途整理します。異なるリンクや実体ファイルを無断で削除せず、置換が必要なら退避して復元可能にしてください。

## 導入前の条件

導入は、次の条件をすべて満たす場合だけ進みます。

- 配布元がcleanなGit作業ツリーである。
- `global/AGENTS.md.in` と `global/docs/` が存在する。
- `$CODEX_HOME/AGENTS.override.md` が存在しない。
- 導入元と導入先にシンボリックリンクがない。
- native Windowsでは、導入元と導入先にjunctionを含むreparse pointがない。
- `$CODEX_HOME` が絶対パスであり、ファイルシステムルート、ユーザーhome、OSの上位ディレクトリ、配布元リポジトリではない。
- `$CODEX_HOME` の親ディレクトリが存在する。

作業ツリーがdirtyな場合に停止するため、導入元commitと導入内容の対応が崩れません。
skillや実行担当agentに、これらの条件を緩和する裁量はありません。
未対応の環境では即興でファイルを移動せず、停止して状況を報告します。

Bash版にはBash、Git、Perlが必要です。
PowerShell版にはGitとWindows PowerShell 5.1以降、またはPowerShell 7以降が必要です。
統合Skillセットアップでは、どちらのOSでもPython 3が必要です。

## 変更を伴わない検査

配布元のテンプレートを編集した場合は、dirtyな作業ツリーのまま検査できます。

```sh
bash scripts/check-global-distribution.sh
```

この検査は仮の絶対パスを埋め込んだ完成形を一時領域へ生成し、導入時と同じ静的検査を実行します。

最初に導入先の状態を確認し、次にdry runを実行します。

macOS、Linux、WSL内のCodexではBash版を使います。

```sh
bash scripts/manage-global.sh inspect
bash scripts/manage-global.sh dry-run
```

native WindowsではPowerShell版を使います。

```powershell
& .\scripts\manage-global.ps1 -Mode Inspect
& .\scripts\manage-global.ps1 -Mode DryRun
```

dry runは一時ディレクトリへ完成形を生成します。
`$CODEX_HOME` の既存ファイル、バックアップ、ロックは変更しません。

別の導入先を検査する場合は、絶対パスを指定します。

```sh
GLOBAL_CODEX_HOME=/absolute/path/to/.codex
bash scripts/manage-global.sh inspect --codex-home "$GLOBAL_CODEX_HOME"
bash scripts/manage-global.sh dry-run --codex-home "$GLOBAL_CODEX_HOME"
```

```powershell
$GlobalCodexHome = "C:\absolute\path\to\.codex"
& .\scripts\manage-global.ps1 -Mode Inspect -CodexHome $GlobalCodexHome
& .\scripts\manage-global.ps1 -Mode DryRun -CodexHome $GlobalCodexHome
```

以後の検査とロールバックでも同じ `GLOBAL_CODEX_HOME` を使います。
`--codex-home` の指定だけではshell変数は更新されません。

## 導入

dry runが成功した後、導入を実行します。
導入は既存のグローバルAGENTSと詳細文書を変更するため、skillまたはagentは解決された導入先と操作を利用者の明示的な依頼・承認に照合します。同じ対象・操作が許可済みなら追加の会話承認は求めず、対象の変更や実行環境上の承認が必要な場合だけ確認します。

```sh
bash scripts/manage-global.sh install
```

```powershell
& .\scripts\manage-global.ps1 -Mode Install
```

カスタム導入先へ実際に配置する場合は、確認用変数とCLI引数を同じ絶対パスにします。

```sh
GLOBAL_CODEX_HOME=/absolute/path/to/.codex
bash scripts/manage-global.sh install --codex-home "$GLOBAL_CODEX_HOME"
```

```powershell
$GlobalCodexHome = "C:\absolute\path\to\.codex"
& .\scripts\manage-global.ps1 -Mode Install -CodexHome $GlobalCodexHome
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
bash scripts/manage-global.sh validate --codex-home "$GLOBAL_CODEX_HOME"
```

```powershell
& .\scripts\manage-global.ps1 -Mode Validate -CodexHome $GlobalCodexHome
```

Bash版の下位検証スクリプトを直接使う場合は、次のように実行します。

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
- 配置一式にシンボリックリンクがなく、native Windowsではjunctionを含むreparse pointもない。

## ロールバック

導入時の出力または `install-metadata.txt` で `backup_directory` を確認します。
以下では、その値を `BACKUP_DIRECTORY` と表記します。

ロールバックでは導入先・退避先・復元操作を既存の依頼・承認に照合します。同じ範囲が許可済みなら、実行直前という理由だけで会話承認を取り直しません。対象が未確定または変更された場合は、その不足だけを確認します。
OS別スクリプトのrollback機能を使います。

```sh
bash scripts/manage-global.sh rollback \
  --codex-home "$GLOBAL_CODEX_HOME" \
  --backup "$BACKUP_DIRECTORY"
```

```powershell
& .\scripts\manage-global.ps1 `
  -Mode Rollback `
  -CodexHome $GlobalCodexHome `
  -BackupDirectory $BackupDirectory
```

OS別スクリプトを実行できない場合は、手作業でファイルを移動しません。
導入先、`install-metadata.txt`、退避先、ロックの状態を変更せずに記録し、対応できない環境として停止します。

ロールバック後も、新しいCodex runでinstruction chainを確認します。

### 統廃合済みの旧名リンクを退避する

旧名は通常の `--skill` 導入では選択できません。移行台帳に登録した旧名を明示し、同じ選択で `retire-inspect` → `retire-dry-run` → `retire` → `retire-validate` を実行します。Bash・PowerShellともこの5つの `retire-*` / `retire` モードを共通Python 3 helperへ渡します。

```sh
bash scripts/manage-personal-skills.sh retire-inspect --codex-home /path/to/codex-home --skill cognitive-rhythm-writing
bash scripts/manage-personal-skills.sh retire-dry-run --codex-home /path/to/codex-home --skill cognitive-rhythm-writing
bash scripts/manage-personal-skills.sh retire --codex-home /path/to/codex-home --skill cognitive-rhythm-writing
bash scripts/manage-personal-skills.sh retire-validate --codex-home /path/to/codex-home --skill cognitive-rhythm-writing
```

PowerShellでは例として `./scripts/manage-personal-skills.ps1 retire-inspect -CodexHome C:\path\to\codex-home -Skill cognitive-rhythm-writing` を使います。既存実体や独自リンクは退避対象にせず、このrepoの削除済み正本への絶対リンクだけを扱います。退避先は `backups/retired-personal-skills/` です。復元は `retire-rollback --backup PATH`（PowerShellは `-Backup PATH`）で行い、新しい同名パスがあれば停止します。後継Skillは通常の選択導入で別途導入します。

worktreeから正本checkoutのリンクを管理する場合は、retirementモードだけに `--source-repo PATH`（PowerShellは `-SourceRepo PATH`）を指定できます。同じGitリポジトリのcheckoutであることを検証し、退避時は実装側・正本側ともcleanであることを要求します。inspectからrollbackまで同じ正本指定を使います。正本の独立したcommitを移動・改変しません。

BookのSkill一覧コピーは `python3 scripts/sync-book-skill-indexes.py` で同期し、`--check` で正本との内容対応と参照先を検査します。配布BookからはGitHub上の正本へリンクし、古い同梱Skillコピーへ誘導しません。

## Astra最適化後のSkill移行

[現行Skill一覧](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/SKILLS.md#astra向けの入口整理2026-09-17)と[移行表](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/docs/skill-consolidation-2026-09.md)で必要な名前を選び、個人Skillの既存install/validateを使います。統合前のグローバルリンクは依頼された名前だけをretireし、退避を残します。リポジトリの更新だけで利用者のリンクを削除・付け替えしません。

研究用Rテンプレートのdocsを選んで読む入口は `research-r-workflow` です。Skillを導入しない環境でも、テンプレートのAGENTSから直接docsを参照できます。グローバルAGENTSへのR固有規則の導入はありません。導入後は新しいCodex runでSkill発見とinstruction chainを確認します。
