# NEWS

この文書には、利用者に影響する変更を記録します。
日々の変更は `Unreleased` に追記し、リリース時にバージョン番号と日付を付けて確定します。

## Unreleased

- `persona` に設定の配置や成果物の統合を判断する基準を集約しました。明示指定で使う `research-project-reorganization` は、構成を決める前に必ず `persona` を使います。追加の呼び出しは不要です。

- R論文図、菌類ITS系統解析、NCBI SRA登録、植物写真からのBlenderモデル作成の4件を追加し、`rdna-phylogeny` の配布を終了しました。個人Skillは全9件です。SRA登録とBlenderモデル作成は明示指定で呼び出します。

- グローバル指示に進捗共有、ディスク書き込みの抑制、データ訂正時の再適合、一時ファイルの後片付け、Git操作の手順を明記しました。astrの監査結果の読み方を補い、Excelでの表示確認と書式の微調整を既存のXLSXスキルと統一しました。

- Quarto Bookの第1章に、Web版のチャットとエージェント（Codex）の違いを、作業の往復を誰が回すか、読める範囲、実行環境、作業後に残るものの比較で説明する節と図を追加しました。「一つの研究を一つの作業場所にする」の図を、手元のPCの研究フォルダを中心に、RStudio、Codex、Air、R、Gitの役割と、必要に応じて加えるGitHub、外付けSSD、Linux計算機を示す構成へ改めました。

- 図保存用の専用ヘルパーを削除し、`ggsave()` にPDF・SVG・PNGのデバイスを指定する規則に簡素化しました。

- Rテンプレートから、作図コードの直接保存を検出する静的チェッカーを削除しました。

- ggplot2の文字描画をArialのmarqueeに統一しました。テーマの文字には `element_marquee()`、描画レイヤーの文字には `geom_marquee()` を使います。ggtreeのtip・nodeラベルには、利用可能な場合に `ggbipartite` の専用レイヤーを優先します。

- Rテンプレートの共有表ガイドで、解析表の正本は保存済みCSVとし、新規XLSXの作成ツールは必要な機能と既存環境に応じて選べることを明記しました。

- Geminiへの原稿送信を伴う `gemini-japanese-markdown` を個人Skillの配布対象から削除しました。

- DOCX差分Skillでは、入力ファイルを納品先として指定できるようにしました。入力への上書きが指定された場合は、一時出力で差分を検証してから反映します。

- 個人Skill全7件の入口を見直しました。判断に必要な条件、原本や科学的内容を守る境界、成果物の確認方法を残し、汎用手順や参照先との重複を減らしました。Excel作成にも対応した起動文を追加しました。

- `edit-xlsx-preserving-format` で新規 `.xlsx` 作成に対応しました。作成ツールは必要な機能と既存環境に応じて選べます。保存後の再読込みとデスクトップ版Excelでの目視確認を新規作成にも適用します。

- `edit-xlsx-preserving-format` の最終確認に、Computer Useで出力をデスクトップ版Excelで直接開き、破損・修復警告と更新範囲の文字表示・書式を目視する手順を追加しました。

- リポジトリ全体を現行モデルの能力に合わせて大幅にスリム化しました：
  - **グローバル指示と詳細文書の圧縮**：`global/AGENTS.md.in` の擬似論理式（`IF ... THEN ...`）と基本操作の説明を廃止して平易な原則・境界に整理し、`global/docs/` を11文書から固有性の高い4文書（索引・批判的検討と証拠・図表と配色・`astr`）へ統合しました。
  - **個人Skill 7件への集約と簡潔化**：自作ランタイム系（`collective-orchestrator`・`github-issue-collaboration`）と薄い間接Skill（`organize-project-artifacts`・`consolidate-csv-outputs`）を廃止・吸収し、`persona`・`research-project-reorganization`・`create-docx-redline-diff`・`edit-xlsx-preserving-format`・`rdna-phylogeny`・`japanese-tech-writing`・`gemini-japanese-markdown` の7件に絞って記述を簡潔化しました。
  - **配布構成の最小化と旧資産の撤去**：外部Skillの `skills.lock.json` 管理、PowerShell版スクリプト（`*.ps1`）、廃止済み原子的解析Skillの生成・検証系、過去の移行監査スクリプト・文書、削除済みSkill用のテスト群、Rテンプレート内の重複旧ガイド群を撤去し、「グローバル指示＋個人Skill 7件＋研究用Rテンプレート」のBash/Python管理へ一本化しました。
  - **Quarto Bookのスリム化**：過去のモデル比較・移行付録3章と図生成スクリプトを削除し、全6章をスリム化後の構成に合わせて更新・再生成しました。

- `persona`に最近の対話で明示されたレビュー負荷の判断を反映しました。薄いラッパー・重複確認の回避、意味のある処理だけの共通化、正本と参照・契約の整合、科学的変更と整理のcommit分離、判断材料の直接提示を既存項目へ統合し、再生成だけの分岐追加とデータ処理内の長いHTML直書きを避ける条件を明確にしています。

## v0.11.0 - 2026-10-15

- 配布用グローバルAGENTSを更新済みの判断原則・実行ルールへ同期しました。必要時の文書参照を保持し、明示されたR関連の共通実行規則をBash／PowerShellの配布検査で許容します。

- 更新されたグローバル指示に合わせ、`persona`、`research-r-workflow`、`research-project-reorganization`、`edit-xlsx-preserving-format`の判断と手順を更新しました。判断材料の早期提示、通常確認と追加検証の区別、保存結果からのレポート生成、既存R環境でのExcel更新と未指定の納品形式の確認を反映しています。

- `publish-github-release`を追加しました。前回リリースとの差分から主要変更を抽出し、日本語の箇条書きを `japanese-tech-writing` で推敲して、GitHub Releaseの公開と結果確認まで行います。

- `research-project-reorganization`に、意味を保った表の統合、固定科学条件の局所配置と共有、役割に基づく処理分割、主処理を読み返す完了確認を反映しました。列名変換の対応確認と条件付きの`persona`参照を加え、必須成果物・描画規約は維持します。

- `persona`の設定配置と統合の判断を、局所性・共有範囲と意味を保ったデータ・成果物の統合として一般化しました。図とCSVは具体例として保持します。

- 個人用の`research-coding-persona`を`persona`へ改名し、管理レポの正本へ移しました。判断内容と自動選択を維持し、通常の個人Skill導入機構から利用できます。

- `research-project-reorganization`を追加しました。grillingで指定成果と再現範囲を確定し、理解・修正・再実行できる最小構成へ整理します。解析目的別の配置、段階commit、Git/SVG差分検証、README・Quarto Book・単独HTML、Rと外部ツールを分けた環境記録を仕上げに含めます。

- `paper-summary`に新規性・先行研究と証拠・推論の2系統の批判的レビューを追加しました。対象種の知見を上位群の初報へ拡大する表現、近縁同定の確定化、間接証拠から直接的な因果実証への飛躍を、統合草稿と原資料の照合で修正します。

- `paper-summary`を同名で新規作成しました。落合フォーマットの6項目、役割別の並列調査、根拠付き統合、冗長表現の推敲と意味の再確認を組み合わせます。明示呼出し設定を維持し、旧critical-appraisal参照を廃止しました。

- 個人Skillの長いdescriptionを用途中心に短縮し、CSV生成処理、系統樹描画、同位体図の入力モード、論文改訂round、配布先探索などの条件付き手順を参照へ分離しました。論文要約と成果物整理の定型工程を整理し、確認済み判断の再利用と完了条件を明確化しました。自動選択設定、統計上の承認、解析コード・数値パラメータ、原本保護と外部操作の境界は保持します。

- 個人Skillの自動選択を指定された運用・文章支援Skillに限定し、その他は明示呼出し用に変更しました。Skill本体の機能は保持します。

- 外部Skill `i-have-adhd` をcommit・ライセンス込みの内容hashで固定しました。固定Skill管理に `--skill` による個別選択を追加し、他の導入済みSkillを変更せず配置できます。

- `gemini-japanese-markdown` は完全性照合・日本語推敲を維持し、中間ファイルを作らず最終版だけを保存する方式へ変更しました。

- `github-issue-collaboration`の自律性を、承認済みの目的に必要な実装判断・内部変更・検証失敗の修復まで明文化しました。事前確認を具体的な未承認判断に絞り、候補固有の確認待ちと巡回全体の停止を区別しました。

- `github-issue-collaboration`のcycle検索を公開agent IDで先に限定し、別agentの完了記録や旧manifestの履歴が新規cycleを不必要に停止しないようにしました。同じagentのactive cycleと帰属不明の壊れた記録は引き続き停止・照合対象にします。

- Pull Requestでグローバル配布物とSkill配布物の既存検査を自動実行し、status checkとして報告するGitHub Actions workflowを追加しました。Quarto、R、Windows、network依存の検証はローカル確認として分離しています。

- 系統樹描画で通常学名とmycobiontラベルの整形を分離し、種・亜種小名の斜体とORM表記揺れを修正しました。文字幅による既定の余白調整、枝・文字を避ける支持値配置とノード補助線、ラベル・支持値対応表を追加しました。

- 解析コードの完了条件に、研究者が主処理・中間表・科学的条件を追えることを追加。通常解析の検証と書換え時の独立検算を分け、RではCSV・SVG差分とモデルRDSの内容確認を明記しました。科学的条件・乱数列・出力契約と既存の承認境界は維持します。

- Astra向け100万／40万token設定の意図を維持し、モデル既定値との比較、実効設定と類似ファイルの確認、Skill・pluginの配置件数と実測消費量の違いをマニュアルへ追記しました。容量図は版依存の計算例として維持します。

- 同名のCodex system Skillがある場合はsystem版を優先し、standalone版の再導入を抑止します。inspect・dry-runで競合を表示し、明示したlock管理Skillだけを退避するretireと、内容照合付きのretire-rollbackを追加しました。system・plugin cacheは変更しません。

- 導入済みSkillの由来・同名重複・発動説明文字量を読取り専用で報告する監査を追加。ディスク配置・plugin有効設定と、申告された実行時候補・実測トークン消費を区別します。環境監査の管理親 #67 と子 #68–#70 を完了連動台帳へ登録しました。

- `github-issue-collaboration`の通常サイクルの範囲と、ユーザーが明示依頼したローカル反映を分離しました。`git merge`の一律禁止を実行承認へ変更し、検証済みcommitのcleanな反映先へのfast-forwardに限定した手順を追加しました。履歴改変・force等の禁止は維持します。

- `github-issue-collaboration`に、独立した複数成果を子Issueと管理用meta Issueへ分割する手順を追加しました。分割途中の再開と件数上限を維持し、子の最終確認後、全子が完了した親を巡回で自動closeします。

## v0.10.1 - 2026-09-17

- `gemini-japanese-markdown` を個人Skillの配布対象に追加しました。内蔵ブラウザでの短い指示と1回の生成を維持し、原文との完全性修正、日本語の自然化までを既定の工程にしました。
- Geminiの回答・完全性修正版・日本語推敲版を別ファイルに保存します。引用・数値・専門語・留保を照合し、否定で終わる結論も文脈ごとに見直します。
- メール・分類学・菌従属栄養性の3例と追加推敲のテスト結果を収録しました。個人Skillは計70件（通常利用対象65件、非推奨5件）です。

- HTMLマニュアルにCodexの基本操作、プロジェクトとタスク、Local／Worktree、設定画面、依頼・成果確認の入門を追加。

## v0.10.0 - 2026-09-17

- 9件の解析Skill入口をUniFrac・表比較・準備済み座標図・群別記述図の4 Skillへ統合。数値契約を保持し、原子的Skillの対象外文書への必須リンクを解消。
- 親子台帳で明示したmeta issueを全子close後に閉じるworkflowを追加。
- Astra向けに保守・グローバル・RテンプレートのAGENTSを軽量化し、研究用Rの詳細docsを必要時に読む`research-r-workflow`を追加。変更影響に応じた検証と、許可済み範囲で完了まで進む裁量を明確化。
- `japanese-tech-writing`に、反復する留保と否定で終わる結論を文脈ごとに見直す指針を追加しました。必要な制約と主張強度を保ち、知見・判断・検証点を明確にする編集例と、否定を残す例を示しました。

## v0.9.1 - 2026-09-07

- `github-issue-collaboration`のセットアップ後に再起動・新しいタスクを一律に要求する規定を廃止しました。設定検証と実行環境の許可を区別し、条件を満たせば同じタスクで作業・PR統合へ進めます。実行環境の拒否や権限未反映は回避しません。

- `tsutawaru-slide-design`を追加しました。「伝わるデザイン」を参考に、スライド設計・改善・レビューの判断と表示検証をまとめ、出典と環境依存の目安を分離しました。

- `consolidate-csv-outputs`で保存済みCSVの単発統合と生成処理改修を分け、スクリプト編集・解析再実行を依頼された範囲に限定しました。

- `github-issue-collaboration`の入口に適用条件・必須境界・工程別の参照案内を残し、セットアップ前提、保存、作業サイクル、最終確認、探索の詳細を分離しました。運用上の承認・予算・共有条件は維持しています。

- 承認済みのGitHub Issue共同作業の実行上限を、1サイクル12件・240分へ変更しました。

- `create-docx-redline-diff`の選択条件を元版・改訂版の2つのDOCXの比較に限定し、単独の引用編集との混同を避けました。引用差分や作成者名、原本保持の実行方針は維持します。

### Deprecated

- 4誌のsubmission-check Skillと専用の`journal-submission-shared`を非推奨にしました。説明とUI表示に非推奨を明記し、自動選択を無効化します。互換性のため実体と全件導入経路を残し、明示的な旧Skill利用を維持します。本リリースの個人Skillは通常利用対象68件と非推奨5件の計73件です。後継Skillは指定せず、新規の投稿確認では現在の公式規定を直接確認します。

### Added

- 成果物全体の目的・構造・内容・根拠・表現・実装を合わせて設計・批評する`integrated-artifact-design` Skillを追加しました（#43）。

- 付録Aの概要・用途別推奨・運用方針・結論を付録Cの3段階の使い分けに統一しました。元の採点は保持しています。
- 付録Aに論文紹介スライド制作のagentic評価事例を追加し、22枚の完成PDFと制作・修正記録を参照できるようにしました。
- HTMLマニュアルを現行の運用と照合し、Skillの変更影響別検証、確認済み判断の再利用、共同作業の実行環境確認・作業場所選択、旧名リンク整理、比較図と一覧の同期手順を更新しました。
- 移行ガイドの結論から、使い分けの根拠となる付録Aへ直接リンクを追加しました。
- 移行ガイドの結論を、普段使いはAstra low、研究の吟味はSol high以上、解析・ツール使用・長時間作業はAstra medium以上という3段階に整理しました。
- 移行ガイドに公開評価の比較図を追加しました。effort別の得点と用途別の2モデル比較をまとめ、数値データからSVGを再生成・照合できます。
- 移行ガイドにGPQA Diamond、LifeSciBench、MedChemBench、BrowseCompの比較値を追加し、研究の議論でSolを使う根拠を補強しました。
- マニュアル全体から不要な留保や先回りの否定を整理し、対象・手順・評価内容を直接述べる文章へ統一しました。
- 移行ガイドの科学研究ベンチマークの説明を、思考力そのものではなくツールを使った作業遂行能力の評価と明確にしました。
- Astra移行ガイドに、Artificial Analysis v4.2とOpenAIの公開評価を用いた短い補足を追加しました。低effort、科学研究ワークフロー、長文脈・画面操作の強みと評価条件を示しています。
- 移行ガイドの使い分けを、費用を意識した研究の議論にはSol、複雑な処理を継続する作業にはAstraという軸で整理しました。
- 設定と用途別の使い分けを2分以内で確認できる付録「SolからAstraへ」を追加しました。詳細は既存の設定章と評価付録へ案内します。
- HTMLマニュアルの本文と付録を推敲し、曖昧な主語、重複、細切れの説明を整理しました。ベンチマークの数値とコード例を保ち、費用対効果の評価と実測範囲の区別を明確にしました。
- Git操作図のローカルを青系、GitHubを橙系に分け、文字と枠線のコントラストを高めました。
- Git操作図にローカル環境とクラウドのGitHubの区分を加え、pushが共有先へ送信する操作であることを明示しました。
- HTMLのGit操作図を横向きの5段階に整理し、縦方向の占有を減らしました。
- HTML全体の説明を図表で補い、Git・復元・hook・評価工程の図、設定容量とベンチマークの比較図、設定トラブルと付録の案内表を追加しました。数値図は本文の表から再生成・照合できます。
- HTMLの設定解説に、low・容量100万token指定・圧縮基準40万tokenを組み合わせるプロジェクト推奨と、モデル上限を適用した版依存の計算例を追加しました。
- HTMLマニュアルに実repositoryでのAstra / Solエージェント性能の中間報告を付録Bとして追加し、自動採点・内容審査・未測定指標を区別して収録しました。
- HTMLマニュアルに`config.toml`の配置・優先順位・記法と、Astra向けの実験的context management設定の補足を追加しました。
- HTMLマニュアルに、2026年9月6日のGPT-6 Astra / GPT-5.6 Solユーザー固有ベンチマーク報告を付録として追加しました。
- GPT-6 Astra移行に向け、SkillOpt評価後の指示・個人Skill・subagent設定の静的監査、承認を最小限にする既存協働機能の引継ぎ方針、修正候補と未実行の比較シナリオを追加しました。指示本体と承認規則は変更していません。
- Microsoft SkillOptを確認済みcommitへ固定し、全個人Skillのinventory、session由来taskのreview gate、bounded Codex評価、held-out判定を再開可能に実行するscriptを追加しました。transcriptと未レビューtaskはGit管理対象へ含めません。
- `collective-orchestrator`に、agentの発見を根拠付きで共有し、次のoperationを提案・採用・統合・保留・却下する仕組みを追加しました。提案数の上限、同時更新と再送の検証、checkpointによる引継ぎ、全体目的と選択した発見を渡す契約を備えます。
- Quarto Bookに、`github-issue-collaboration` と `collective-orchestrator` の構成、実行フロー、状態管理、再開と人間確認を模式図で説明する章を追加しました。
- plot・保存系SkillのPlugin化について、対象候補、依存境界、standalone配布との比較、採用時の移行・rollback条件を整理した設計評価を追加しました。正本と呼出namespaceが未確定なため、現行のstandalone配布を維持します。
- `github-issue-collaboration`の初回セットアップで、manifestの専用worktree rootをCodexの`workspace-write`追加rootへ安全に登録するhelperを追加しました。既存configは退避し、approval policyやauto-review設定を変更しません。
- `github-issue-collaboration` に、承認済みrepo・remote・rules hash・budgetを固定するversioned manifestと、cycle stage・operation ID・完了項目を保持する再開可能な自律runtimeを追加しました。writeの成否不明時はremote effectを照合し、確認済みabsenceだけを同じmarkerで再試行します。
- 同位体図の量、reference、不確実性、動的軸、直接ラベル、複数panel、保存経路を整理し、入力契約が一致する前処理・δ・ε・保存Skillへ案内する`isotope-figure-workflow` Skillを追加しました。research-rの重複する同位体図ガイドはSkillへのルーティングへ置き換えました。
- 完成済みのR図を対象projectのhelper契約で保存し、PDF/SVGなどの実出力を検証する`save-publication-figure` Skillを追加しました。research-rの共通可視化文書と`ggbipartite-visualization`は、このSkillへ保存処理をルーティングします。
- 棒、積み上げ棒、100%積み上げ棒について、集計、分母、カテゴリ順、凡例を再現可能に管理する`reproducible-bar-plot` Skillを追加し、research-rの重複ガイドをSkillへのルーティングへ置き換えました。
- jitterを使う点図について、seed、移動方向、移動幅、表示上の歪みを再現可能に管理する`reproducible-jitter-plot` Skillを追加し、research-rの重複ガイドをSkillへのルーティングへ置き換えました。
- UpSet plotについて、集合membership、intersectionの選択・順序・省略条件、欠測方針を再現可能に管理する`reproducible-upset-plot` Skillを追加し、research-rの重複ガイドをSkillへのルーティングへ置き換えました。

### Changed

- 同位体作図、日本語執筆、PERMANOVA、群集前処理、分野別論文執筆を統合し、後期実装のある`word-tracked-editor`を削除しました。個人Skillは計71件（通常利用66件・非推奨5件）、独立した原子的仕様は37件です。入力・推論・描画契約はモード別に維持します。[移行記録](docs/skill-consolidation-2026-09.md)に旧名の移行条件と既存評価のstale状態を記録しました。

- AGENTSとSkillの優先順位、許可済み作業と報告書作成の扱いを揃え、同じ対象・操作・入力条件の承認を再利用するよう明記しました。導入説明、原稿作成のmanifest件数、rDNA・モデル設定の確認、46件の原子的Skillの停止範囲を更新し、未確定条件に依存しない作業を継続できるようにしました。
- Quarto Bookの本文の行間と段落間、見出し、図表、補足枠の余白を調整し、文字サイズを保ったまま読み進めやすい密度にしました。章ナビゲーションの現在位置と、トップページの読み始める入口も見分けやすくしました。
- Quarto Book全編を、初心者向けの導入2章と、ラボの基盤を理解する4章へ再構成しました。最初の依頼、導入後の動作確認、日常の引継ぎ、更新と復元を加え、本リポジトリのIssue画面と解析の再現確認の例を通して共同作業を説明しました。図、章間の導線、画面幅に応じた表示も整えました。
- research-rの可視化文書を、研究上の判断、project-local実装、Skillへのルーティングへ絞り、一般的なggplot2・patchwork APIと重複する実装例を公式正本への導線へ置き換えました。
- 可視化Skill移行の受入確認で、Quarto Bookに残っていたSkill配布文書3件を正本の82件構成へ同期しました。
- 系統樹Skillの保存経路をproject-local helper優先のPDF/SVGへ統一し、`unite-taxon-phylogeny`のPNGを明示指定へ変更しました。research-rの重複する系統樹ガイドは、固有規則をSkillへ移してルーターから除去しました。
- research-rの研究コード文書を、データ保全、join・欠測の検証、再現性などのローカル規範へ絞り、一般的なR・tidyverseの構文、API、実装例は公式正本への短い導線へ置き換えました。
- `github-issue-collaboration` の一律なPR merge禁止を、同一repo、base・作業branch、検証済みHEAD、CI、review、repoで有効なmerge方式を再確認するguard付き自律mergeへ置き換えました。HEAD SHA固定のないmerge、admin bypass、auto-merge設定変更、branch削除、local `git merge`、mainへの直接pushは引き続き許可しません。
- `github-issue-collaboration` は、GitHub commentの時刻とcycle IDでclaim競合を決定し、承認済みbudget内で複数Issueを継続できます。dirty checkoutのworktree計画と、探索で作成した軽微なIssueの同一cycle実行もmanifestで明示的に制御します。
- `isotope-plot-delta`と`isotope-plot-epsilon`の固定軸を既定から外し、表示データから軸範囲を決める`ggbothbar::fix_limit()`を既定にしました。research-rの同位体図ガイド、Skill索引、回帰テストも同じ既定へ揃えました。

### Fixed

- Skill統合テストの固定件数への依存と、退避・復元テストでimport時のキャッシュが一時repoをdirtyにする問題を修正しました。

- `collective-orchestrator`の作業rootを明示した対象projectまたは登録済みworktreeへ限定し、OS一時領域に調査記録・成果物を分離する運用を修正しました。worktree作成計画は`git worktree add`と実行ツールの`cwd`を分け、保存済み承認prefixと異なる`git -C`形式を生成しません。
- `collective-orchestrator`で、状態初期化や編集より先に現在のsandbox境界から作業場所を計画し、承認済みの専用worktreeへ移る手順を追加しました。書込み試行による権限確認を避け、各operatorへ実際の作業rootを渡します。
- `github-issue-collaboration`がIssue eventを読む`gh api`で既定GETを省略し、`pass_check`の付与者・時刻確認時に承認を発生させる問題を修正しました。generic APIのreadは既存rulesに一致する`gh api --method GET`の引数順へ固定します。
- `github-issue-collaboration`がcleanなsource checkoutをそのまま使い、sandboxで保護された`.agents/skills/`などの作成・編集時に承認を発生させる問題を修正しました。変更または解析出力を伴うcycleは、cycle作成前に登録済みの書込み可能なIssue専用worktreeへ移ります。
- `github-issue-collaboration` の認証・repo権限の読取り確認がsandbox内のネットワークやcredential隔離で失敗し得る場合、同じcommandをsandbox外で1回だけ自動再試行するようにしました。保存済みの限定prefixは再承認を求めず、token表示・認証変更・書込みcommandの自動再送には広げません。
- `github-issue-collaboration` のサイクル一時領域を、`.codex/` が読み取り専用に保護される環境で反復していた編集承認を避けるため、通常のworkspace書込み境界へ移しました。ignoreはGit混入防止として一度確認し、通常workspace書込みが許可された環境では新pathへの一時ファイル作成を自律実行できます。

## v0.9.0 - 2026-09-03

現行の配布構成と運用を、今後の変更履歴の基準としてリリースしました。

### Added

- 学術的な検討、安全な変更境界、必要時だけ参照する詳細文書からなるグローバル指示セット。
- R、tidyverse、Quarto、Air、ggplot2向けの研究用Rプロジェクトテンプレート。
- 個人作成Skill 77件。原子的解析Skill 46件、対話型の統計モデリング、論文作成・レビュー、作図、引用、データ処理などを含みます。
- 個人作成Skillのリンク管理と、commit・内容hashを固定した公式／第三者standalone Skillの導入機構。
- GitHub Issueを介して、承認済みの範囲で複数agentが共同作業する手順。
- 導入、ロールバック、Skill配布、研究用途でのCodex運用を説明するQuarto Book。

### Changed

- グローバル規則、研究用R規則、個別作業を実行するSkillの責務を分離しました。
- 導入処理を、既存ファイルの検査、退避、検証、失敗時の復元を前提とする構成にしました。
- 解析Skillを、明示的な入力契約、判断境界、検証可能な成果物を持つ再利用可能な単位へ整理しました。

### Notes

- このリリースを現行バージョン系列の基準点とします。既存の `v1.0` と `v1.2` タグは過去のスナップショットとして保持します。
