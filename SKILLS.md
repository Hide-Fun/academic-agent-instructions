# Skill 配布設計

[`publish-github-release`](.agents/skills/publish-github-release/SKILL.md) は、前回リリースから指定版までの主要変更を日本語の箇条書きにまとめ、`japanese-tech-writing` で推敲してGitHub Releaseを公開します。比較範囲と公開先を確定し、公開後のtag、本文、状態まで照合します。

system版とstandalone版が同名の場合は[共存・退役方針](docs/system-skill-coexistence.md)に従い、system版を維持します。lockの33件はfallbackを含む配布候補数であり、各環境へ必ず33件をコピーする意味ではありません。

導入後の同名重複や発動説明量は[導入済みSkillの読取り専用監査](docs/installed-skill-audit.md)で確認します。ディスク配置と実行時候補を区別します。

[`research-project-reorganization`](.agents/skills/research-project-reorganization/SKILL.md) は、原稿やresults一式の指定成果を再現し、研究者が理解・修正・再実行できる構成へ整理します。未確定仕様は `grilling` で固め、解析目的別の配置、段階commit、差分検証、README・Quarto Book・単独HTMLと環境記録を整え、依頼範囲で共有します。局所的な不要物整理には `organize-project-artifacts` を使います。

[`persona`](.agents/skills/persona/SKILL.md) は、本人の五つの理想と条件別の対比から、研究コードの構成・表・commit・検証範囲を判断します。`research-coding-persona`から改名して管理対象へ移し、既存の自動選択を維持します。研究方針や科学条件の採否は代行しません。

このリポジトリは、個人作成 Skill の正本に加え、OpenAI 公式カタログと第三者リポジトリから導入する standalone Skill の再現可能な構成を管理します。

「セットアップ済み」とは、次の3種類をそれぞれの正しい方法で利用可能にした状態を指します。

| 分類 | 管理方法 | 対象数 |
| --- | --- | ---: |
| 個人作成 | `.agents/skills/` を正本とし、`$CODEX_HOME/skills/` からリンク | 73 |
| 公式・外部 standalone | `skills.lock.json` のcommitとtree hashを検証して実体を配置 | 33 |
| Codex system | Codex同梱物を変更せず、存在だけを検証 | 6 |

Pluginが提供する Skill はこの数に含めません。PluginはCodexのPlugin管理機構で導入・有効化し、cache内のSkillを直接コピーしません。認証が必要なAppの接続状態も、このリポジトリのファイル配置だけでは再現できません。plot・保存系Skillを一括Plugin化する案は[設計評価](docs/design/plot-save-plugin.md)に整理し、正本、namespace、移行・rollbackの条件が未確定な現段階では保留しています。

個人作成Skillは計73件（通常利用対象68件、非推奨5件）です。現行の独立した原子的解析仕様28件、その他のSkill45件で構成します。2026年9月6日に、同位体作図、日本語執筆、PERMANOVA、群集前処理、分野別論文執筆を統合し、後期実装のある`word-tracked-editor`を削除しました。[旧名と統合先](docs/skill-consolidation-2026-09.md)を参照してください。原子的解析9件の仕様・出典は統合先のモード別参照へ移し、過去の受入台帳は維持しています。元の研究データは同梱していません。

同位体統計SkillはLMを初期候補として確認を求めるLM/LMMの統合プロセスです。GLM・GLMM Skillは `formula`・`family`・`link` の推奨案をユーザーと確定して基礎モデルを適合し、`summary(mod)` とDHARMa診断を示します。その後、過分散、`dispformula`、`ziformula`、priorを再確認して改訂し、モデルの明示的な承認後だけemmeans比較（Tukeyを既定候補）とモデルRDS・tidy CSV・emmeans CSV保存へ進みます。旧仕様の構造検査は、新しい統合実装の数値的な互換性を保証しません。

原子的解析Skillは、準備済みの入力に対する手順MDとパラメータJSONを案内します。全自動で元の解析を再実行するランナーではありません。未確定の列対応・入力条件・研究デザインは `null` と `author_input_needed` に保持し、統計処理は必須条件が解決するまで `blocked` とします。設定値の妥当性や数値結果を、構造検査の成功だけで保証しません。

`github-issue-collaboration` は、固定担当や厳密なロックを設けず、共有Issueから1回につき原則1件を自律的に進めます。Issueのタイトル・本文・見出し、コメントや報告は日本語を既定とし、明示的な言語指定を優先します。ラベル名や技術識別子は変更しません。作業前のpullと、変更作業後の検証・commit・pushを必須とします。候補がない回はrepo全体を読み取りで調査し、既存Issueとの重複を確認して根拠のある課題を提案・作成します。既定の新規Issue上限は1件です。manifestが許可しbudget内なら、作成した適格Issueの実装・共有まで同じcycleで進めます。独立して完了確認できる複数成果は子Issueへ分割し、元Issueを管理親として再利用します。親・子は各1件と数え、分割途中は次回へ引き継ぎます。管理親は通常実装から除外し、全子の完了後に巡回で自動closeします。子の最終確認は維持し、親には追加の`pass_check`を要求しません。

`in-progress` は作業中、`memo` は作業対象外、`manual-check` は影響の大きい変更の人間確認待ちを示します。研究の対象・方法・結論、範囲外の利用側に非互換な契約変更、原本の保全、権限・公開・共有環境、資源上限について未承認の判断が必要なら人間へ確認します。承認済みの目的に必要な実装判断・内部変更・失敗の修復はagentが進め、未調査という理由だけでは確認待ちにしません。`memo`・`manual-check` 付きIssueを作業として取得せず、agentは `manual-check` を解除しません。人間の承認コメントとラベル解除を確認してから、承認範囲内の作業を進めます。

完了後はagentが `need_final_check` を付け、ユーザーが成果を確認して `pass_check` を付けるまでopenのまま待ちます。次回巡回で最終承認済みIssueを閉じ、`need_final_check` を外して `pass_check` を記録として残します。agentは `pass_check` を付けず、確認待ち・確認済みIssueを再取得しません。ユーザーの有効な `pass_check` があれば `memo`・`manual-check` 付きでもcloseできますが、新たな作業の許可にはなりません。

対象repoでの初回自律実行前にGitHub CLI認証・必要権限、checkoutとremote、project-local rulesとtrust、Git管理外のproject内一時領域を確認します。rulesやignoreがなければ、許可範囲と残る制限を示してセットアップ全体に一度だけ承認を求め、配置・構文検証後、現在の実行環境への反映を確認して通常サイクルを開始します。[初回セットアップと認可](.agents/skills/github-issue-collaboration/references/setup-and-authorization.md) にはrules template、dirty checkoutを保護する順序、同時cycleが衝突しない一時領域とcleanupを定義しています。セットアップ後は、通常のpull・worktree作成・入力取得・作業・検証・commit・作業branchへのpush・Issue更新を一連の依頼として操作ごとの再承認なしで進めます。影響の大きい変更・最終確認、認証・trust・sandboxの制約は維持します。Skill自体の保守と明示依頼されたローカル反映は通常cycleから区別し、検証済みcommitのfast-forward反映には`prompt`による実行承認経路を残します。同じ対象・条件の会話承認は取り直さず、実行rulesの強制禁止とは区別します。

`collective-manuscript-writing` は、`collective-orchestrator` を実行基盤とする論文執筆・推敲Skillです。文献調査3件、独立レビュー3件、文体評価1件を既定とし、初稿作成・編集にはhighの思考強度を使います。モデル、思考強度、評価件数、反復上限はJSON manifestで設定します。Python標準ライブラリのヘルパーが入力版、採択票、修正範囲、再検討履歴、停止状態を検査します。モデル呼出し自体はCodexが担当し、科学的な正しさや文章品質を多数決・構造検査だけで保証しません。

`tsutawaru-slide-design` は、[伝わるデザイン](https://tsutawarudesign.com/)を参考に、スライドの配置・文字・図表・配色と実出力の検証を扱います。原文や図版を同梱せず、出典と適用上の留保を付けています。

`integrated-artifact-design`は、成果物の目的・構造・内容・根拠・表現・実装を合わせて設計・批評するSkillです。

## Skillの保守方針

[OpenAIの記事](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)を踏まえ、descriptionは能力と適用条件に絞り、入口には共通の判断・制約・完了条件を置きます。モード固有の手順やCLI例は、必要になる条件を添えて参照へ分けます。短い単機能Skillには参照層を増やしません。

安全に完了できる作業は結果確認と修復まで進め、同じ入力・条件で得た判断は再利用します。科学的判断、原本保護、外部操作の権限、予算、明示的なモデル承認は維持します。既存モデルや他の利用者にも必要な具体的契約を、Astra向けの短文化だけを理由に削除しません。自動選択の設定やSkillの統廃合は別の変更として扱います。

## 非推奨の個人Skill

2026年9月6日から、次の5件を非推奨（deprecated）とします。現行の個人作成73件のうち68件が通常利用対象、5件が互換性維持用です。

| Skill | 状態 |
| --- | --- |
| `annals-of-botany-submission-check` | 非推奨 |
| `bmc-plant-biology-submission-check` | 非推奨 |
| `mycorrhiza-submission-check` | 非推奨 |
| `new-phytologist-submission-check` | 非推奨 |
| `journal-submission-shared` | 上記4件の専用共通エンジンとして非推奨 |

各Skillの説明とUI表示に非推奨を明記し、`agents/openai.yaml` の `policy.allow_implicit_invocation: false` で自動選択を無効にします。明示的な旧Skillの呼出しと保守のため、実体、スクリプト、manifest、参照資料、パスを維持します。導入スクリプトの全件操作には引き続きこの5件も含まれ、既存のグローバルリンクを削除しません。新しい用途への個別導入は推奨しません。

後継のsubmission-check Skillは指定しません。新規の投稿確認では、その時点の公式投稿規定を直接確認します。論文の内容検討や文書編集が必要な場合だけ、それぞれの用途に合うSkillを使います。旧Skillを明示利用する場合も、同梱規則の最新性を仮定せず、公式情報との照合を維持します。

この正本へのリンクを利用する環境では再導入は不要です。新しいCodex runで、非推奨表示と明示呼出し時の利用可否、および通常の投稿確認依頼で自動選択されないことを確認してください。削除時期は未定です。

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

原子的解析Skillの導入でも、Rや解析packageの導入、データ取得、解析本体、モデル、図の再生成は実行しません。添付のPython検証スクリプトは仕様の構文・整合性だけを検査します。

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

## Astra向けの入口整理（2026-09-17）

| 用途 | 現行Skill | 選択する契約 |
| --- | --- | --- |
| UniFrac距離 | [community-phylogenetic-distance](.agents/skills/community-phylogenetic-distance/SKILL.md) | 特徴量整列またはmetadata整列 |
| 解析表比較 | [pipeline-table-comparison](.agents/skills/pipeline-table-comparison/SKILL.md) | 総数または構造・値 |
| 計算済み座標の図 | [prepared-ordination-visualization](.agents/skills/prepared-ordination-visualization/SKILL.md) | PCA・UMAP・NMDS |
| 群別記述図 | [grouped-response-visualization](.agents/skills/grouped-response-visualization/SKILL.md) | 平均±SDまたは箱ひげ+jitter |
| 研究用Rのローカル規約 | [research-r-workflow](.agents/skills/research-r-workflow/SKILL.md) | 対象プロジェクトのdocs |

旧入口からの移行は[統廃合台帳](scripts/skill-consolidation-2026-09.json)で確認する。旧グローバルリンクは自動削除せず、既存のretireモードで明示選択して退避・復元する。新入口も明示選択して導入する。個人Skill以外のlockやpluginの実体はこの最適化で変更しない。

## Geminiによる日本語改稿

[`gemini-japanese-markdown`](.agents/skills/gemini-japanese-markdown/SKILL.md) は、内蔵ブラウザのGeminiで1回改稿した後、Codexが原文との完全性を修正し、同梱の `japanese-tech-writing` で自然化します。中間ファイルは作らず、最終版だけを保存します。Geminiへのログインと、内蔵ブラウザを操作・読み取りできるツールが必要です。[3例と追加推敲のテスト結果](tests/japanese-tech-writing/gemini-three-example-test-results.md)を収録しています。

固定Skillを個別に導入する場合は、`python3 scripts/manage-locked-skills.py install --skill i-have-adhd --codex-home /absolute/path/to/.codex` のように指定します。`inspect`、`dry-run`、`validate` でも同じ選択を使い、複数指定は `--skill` を繰り返します。rollbackは選択せず記録されたtransaction全体を復元します。

## 自動選択の運用

個人Skillの自動選択は `collective-orchestrator`、`create-docx-redline-diff`、`gemini-japanese-markdown`、`github-issue-collaboration`、`japanese-tech-writing`、`persona` の6件を有効とし、その他は明示呼出しで使います。外部Skillのグローバル設定は別管理で、固定版を再インストールすると上流の設定に戻ります。
