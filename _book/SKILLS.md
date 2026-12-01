# Skill 配布設計

2026年12月1日に、指定された4件と直接・間接の依存先7件、計11件へ個人Skillを整理しました。それ以外の62件は退避せず削除しました。
公式・第三者standalone Skillのlock、Codex system、Pluginの管理範囲は維持します。

## 現行の個人Skill

| Skill | 維持する用途・依存関係 |
| --- | --- |
| [create-docx-redline-diff](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/create-docx-redline-diff/SKILL.md) | 指定維持：2版のDOCXを比較し変更履歴を作成 |
| [research-project-reorganization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/research-project-reorganization/SKILL.md) | 指定維持：研究プロジェクトの構成整理 |
| [edit-xlsx-preserving-format](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/edit-xlsx-preserving-format/SKILL.md) | 指定維持：既存xlsxの書式を維持した更新 |
| [rdna-phylogeny](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/rdna-phylogeny/SKILL.md) | 指定維持：SSU・ITS・LSUの整列と系統推定 |
| [persona](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/persona/SKILL.md) | 構成整理の判断基準 |
| [github-issue-collaboration](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/github-issue-collaboration/SKILL.md) | 構成整理後の課題管理・共有 |
| [collective-orchestrator](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/collective-orchestrator/SKILL.md) | 構成整理の大規模・独立工程の調整 |
| [japanese-tech-writing](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/japanese-tech-writing/SKILL.md) | 構成整理とGemini改稿後の日本語推敲 |
| [gemini-japanese-markdown](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/gemini-japanese-markdown/SKILL.md) | 構成整理で依頼されたGemini改稿 |
| [organize-project-artifacts](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/organize-project-artifacts/SKILL.md) | 構成整理に関連する局所的な成果物整理 |
| [consolidate-csv-outputs](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/consolidate-csv-outputs/SKILL.md) | 成果物整理から利用するCSV統合 |

`research-project-reorganization` → `organize-project-artifacts` → `consolidate-csv-outputs`、および `gemini-japanese-markdown` → `japanese-tech-writing` の間接依存も維持します。条件付き・任意の関連工程も含めて残し、残したSkillの実行契約と自動選択設定は変更しません。
外部Skillの `grilling` は構成整理の仕様確定から参照され、既存のlockで管理します。

## 配布と導入

| 分類 | 管理方法 | 対象数 |
| --- | --- | ---: |
| 個人作成 | `.agents/skills/` の正本へ `$CODEX_HOME/skills/` からリンク | 11 |
| 公式・外部standalone | `skills.lock.json` のcommit・内容hashを検証して配置 | 33候補 |
| Codex system | 同梱物を変更せず存在確認 | 6 |

PluginのSkillはこの件数に含めず、CodexのPlugin管理機構で扱います。system版と同名のstandalone版は[共存方針](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/docs/system-skill-coexistence.md)に従います。
個人Skillの導入は、[INSTALL.md](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/INSTALL.md)に従って必要な名前だけを選びます。リンク管理は正本を列挙するため、削除したSkillを全件導入で再配置しません。
既存環境のリンクはこのリポジトリの更新だけでは削除しません。削除済み正本へのリンクが残る場合は導入先を確認して整理します。公式・外部の実体や独自リンクを一括削除しません。

原子的解析Skillの現行配布は0件です。[旧解析Skillの案内](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/ATOMIC_ANALYSIS_SKILLS.md)と過去の受入・統廃合記録は履歴として扱い、再導入の一覧に使いません。

## Skillの保守方針

[OpenAIの記事](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)を踏まえ、descriptionは能力と適用条件に絞り、入口には共通の判断・制約・完了条件を置きます。モード固有の手順やCLI例は、必要になる条件を添えて参照へ分けます。短い単機能Skillには参照層を増やしません。

安全に完了できる作業は結果確認と修復まで進め、同じ入力・条件で得た判断は再利用します。科学的判断、原本保護、外部操作の権限、予算、明示的なモデル承認は維持します。既存モデルや他の利用者にも必要な具体的契約を、Astra向けの短文化だけを理由に削除しません。自動選択の設定やSkillの統廃合は別の変更として扱います。

## 固定した配布元

`skills.lock.json` はbranch名ではなく完全な40桁commit SHAを保持します。各Skillには `sha256-tree-v1` の内容ハッシュも記録し、取得元が同じcommitを名乗っていても内容が一致しなければ配置を停止します。リポジトリ直下にだけライセンスがある外部配布元では、各配置先へ `UPSTREAM-LICENSE.txt` として同梱し、そのファイルもhash対象にします。

| 分類 | 配布元 | 固定ref | Skill |
| --- | --- | --- | --- |
| 公式 | [openai/skills](https://github.com/openai/skills) | `49f948faa9258a0c61caceaf225e179651397431` | `gh-fix-ci`、`hatch-pet`、`openai-docs`、`pdf`、`playwright`、`screenshot`、`security-best-practices`、`yeet` |
| 外部 | [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills) | `a6e6f3456f2065eb555afe8ed2c28637f3cd4e1b` | Nature系20件 |
| 外部 | [yusukebe/ax](https://github.com/yusukebe/ax) | `8abbca2fc400c2ff4866248ba1ec9309b948812f` | `ax` |
| 外部 | [upstash/context7](https://github.com/upstash/context7) | `4e980f6b494d6f970cc5ec1df417ba684b2f6e0b` | `find-docs` |
| 外部 | [mattpocock/skills](https://github.com/mattpocock/skills) | `v1.2.2` → `8b36d4fb2635b3c21998dcd8144439c9e5ba7302` | `grilling` |
| 外部 | [microshuhao/Nature-Paper-Skills](https://github.com/microshuhao/Nature-Paper-Skills) | `44cff42ac22a5ac4dcfb7ba01b2e81c21d689ea6` | `scientific-writing` |

`grilling` と `scientific-writing` の既存ローカル版には上流との差分があります。lockは第三者配布物として検証できる上流内容を正本にしています。`install` で置換する場合、既存版は削除せず `$CODEX_HOME/backups/locked-skills/` へ退避されます。

`i-have-adhd` は [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) のcommit `839872f9d1cd634fed642b4589ce7226199cc15f` に固定しています。上流の明示呼出し設定を保持し、`$i-have-adhd` で応答スタイルを適用します。

## セットアップ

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

`install` はまず全配布元を一時領域へ取得し、lockで指定したSkill subtreeだけを抽出します。archive全体のパストラバーサルと、選択範囲内のlink、特殊ファイル、frontmatter名、tree hashを検査します。全Skillのstagingが成功した後だけ既存パスを退避し、同一ファイルシステム内で配置します。ダウンロードしたSkill内のスクリプトや外部ツール用インストーラーは実行しません。

繰り返し導入またはオフライン導入では、明示したcacheを利用できます。

```sh
bash scripts/setup-skills.sh install --source-cache /absolute/cache/path
bash scripts/setup-skills.sh install --source-cache /absolute/cache/path --offline
```

## 実行時依存とPlugin

Skillファイルの配置は、Skillが呼び出すCLIやAPI認証の導入とは分離します。現在lockで確認する任意依存は次のとおりです。

- `ax`: `ax` executable
- `find-docs`: `npx`（実行時に `ctx7` を呼び出す）

任意依存がなければ検査結果に `runtime-missing-optional` と表示しますが、Skillファイル自体の導入は失敗させません。外部の `curl | sh`、package managerによるglobal install、API key設定は自動実行しません。

Skillの導入では、Rや解析packageの導入、データ取得、解析本体、モデル、図の再生成は実行しません。

Plugin由来Skillを再現する場合は、CodexのPlugin画面または対応する公式管理機構でPluginを導入します。`openai-bundled`、`openai-primary-runtime`、`openai-curated`、personal pluginのcacheパスをlockへ固定したり、そこからSkillだけをコピーしたりしません。

## 更新手順

外部更新は自動追従させません。更新時は次を1単位としてレビューします。

1. 配布元URL、ライセンス、完全なcommit SHAを確認する。
2. 対象Skillを一時領域へ取得し、命令文と同梱スクリプトの差分を確認する。
3. tree hashを計算する。
4. `skills.lock.json` のcommit、path、hashを同時に更新する。
5. 一時的な `CODEX_HOME` とsource cacheで、staging、退避、配置、検証、rollbackを確認する。

tree hashは管理スクリプトと同じ実装で計算できます。

```sh
python3 scripts/manage-locked-skills.py hash-tree --tree /absolute/path/to/skill
```


## 自動選択の運用

残したSkillの `agents/openai.yaml` を維持します。新しいCodex runで11件と依存先が読めること、削除した62件がこの正本から検出されないことを確認してください。
