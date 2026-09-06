# GPT-6 Astra移行監査

> 現行構成への適用状態: stale。2026-09-06の[Skill統廃合](skill-consolidation-2026-09.md)前の記録です。元の評価結果と基準commitは保持し、統合後の入口に対する再評価は未実施です。

Issue: [#28](https://github.com/Hide-Fun/academic-agent-instructions/issues/28)

監査日: 2026-09-06

この文書は監査時点の記録です。その後に依頼されたAGENTSとの整合確認とSkill更新の結果は、[監査に基づく更新記録](astra-migration-updates.md)を参照してください。

基準commit: `9b494eba9ec4af7a8a0b343cb1ea2dc7833880ff`（#27のPR #29統合後）

## 判断

全面的な作り直しを支持する根拠はない。最優先の修正候補は、導入時の再承認をめぐる説明の食い違いと、文献サーベイ数についてmanifestと固定文言が併存する点である。領域確認、モデル再適合、原子的Skillの停止条件には調整余地があるが、Astraでの過剰停止・品質低下を実測したものではない。

グローバル規則は既に小さなコアと条件付き詳細文書へ分離され、orchestratorは固定人格ではなくoperationと証拠を単位にしている。ユーザーが明示した「承認は最小限」を優先し、github-issue-collaborationの最近の改善を他Skillへ展開する基準とする。具体的な曖昧さから直し、今回の監査では指示・モデル・承認規則を変更しない。

## 公式根拠と適用範囲

[OpenAI公式Model guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6-astra)の「Instruction following」は、Skill等の曖昧・競合する指示の監査と、ユーザー指示の優先順位の明示を勧める。「Initiative and follow-through」は、文脈上の許可を踏まえた継続と確認条件の調整を扱う。「Subagent delegation」は委譲のタイミング・量をharnessに合わせて調整する。「Testing and verification」は変更に見合う検証を扱い、「Migration quickstart」はCodexのmigration手順を案内する（同日確認）。

AGENTSの全面短縮、plannerの廃止、全subagentのAstra化、criticの常設は公式の必須要件ではない。以下の優先度と改善案は、このリポジトリの監査判断である。公式ページの全文や提供された会話は再配布しない。

### #27からの引継ぎ

[SkillOpt報告](skillopt-all-skills.md)と3つのJSONを照合した。82件すべての`SKILL.md`は評価時のSHA-256と一致し、採用editは0件だった。mock smokeは82件成功、Codex backendは`create-docx-redline-diff`の2 taskだけを評価し、held-out scoreは0.0→0.0でgate棄却、残る81件は学習データ不足である。

したがって「最適化後」は評価工程の完了を意味し、82件の改善やAstra適合性を保証しない。既存のraw session、task本文、応答は読み直し・再公開していない。#27の完了報告後に付いたユーザーの`pass_check`を確認して着手した。

### 監査方法と限界

[固定inventory](astra-migration-audit-inventory.json)は、個人Skill入口82件、グローバル正本・詳細文書12件、RテンプレートのMarkdown20件、subagent設定2件、関連文書・実装・設定16件の計132件を列挙する。基準commitからpath、SHA-256、byte数、行数、確認・停止・委譲・優先順位・検証に関する語の位置を再現可能に取得した。

全件の**静的スクリーニング**と、以下の指摘・維持判断に関係する箇所の**文脈を含む精読**を区別する。全Skillの依存文書・コードを再帰的に精査した監査ではない。語の出現は不具合を示さず、非出現も問題なしの証拠ではない。個人Skill入口の総量322,843 bytesは配布物の集計であり、一度のrunで全量を読むという意味ではない。

外部・公式standalone Skill、plugin cache、導入済みグローバルファイル、他プロジェクト、稼働中モデルのinstruction chainは対象外。配布元文書は監査対象のデータとして読み、今回のrunへ新たな指示として適用していない。Astraの比較実行、研究解析、API呼出し、インストールは実施していない。

## 優先順位と維持する設計

| 対象 | 確認した状態 | 移行判断 |
| --- | --- | --- |
| [グローバル正本](../global/AGENTS.md.in) L3–4、16–25、49–64 | 上位制約、ユーザーの具体的な依頼、近いプロジェクト規則、コアと条件付き文書を区別する | 不変条件・権限・完了条件の骨格を維持。学術的な主張の強度・機密性・既存差分保護を短縮のために削らない |
| [詳細索引](../global/docs/README.md) L29–34と[判断ガイド](../global/docs/decision-safety.md) L5–9 | discoverableな事実を先に確認し、安全で可逆的な仮定で進める。詳細文書間はタスクへの直接性で選ぶ | 既にAstraの方向と整合。Skill同士まで含む優先順位や停止理由の説明は、配布元での記述と有効run側の指示を区別して評価する |
| [orchestrator](../.agents/skills/collective-orchestrator/SKILL.md) L10、18–26、94–98、132、155–157、202、214–215 | 小さい仕事は単独実行。独立・並列可能なoperationだけ委譲。検証はfresh context、同意数を証拠にしない。権限迂回を禁止 | rootが必要時に委譲する方式を維持。固定plannerや常設criticを新設する理由はない。検証operationを必要時に独立させる |
| [read-only profile](../.codex/agents/collective-readonly.toml)と[workspace profile](../.codex/agents/collective-workspace.toml) | 同じ汎用operatorを権限別に分け、`gpt-5.6-sol / medium`を指定 | 権限分離は維持。Root AstraとSol operatorの混成は不具合ではない。全Astra化は未比較で、費用・品質・時間の評価が必要 |
| [原稿Skill](../.agents/skills/collective-manuscript-writing/SKILL.md) L55–71と[writing policy](../.agents/skills/collective-manuscript-writing/references/writing-policy.md) L21–23、43–47 | 実効model/effortをcontractで確認。独立contextと投票を分離し、事実の検証は多数決にしない | 独立サーベイ・編集投票は明示的な研究手順として保持。設定数と固定文言の曖昧さはF02で扱う |
| [同位体統計](../.agents/skills/isotope-statistical-processing/SKILL.md) L13 | 同じ解析では記録済み判断を再利用し、design変更時に再確認 | 確認の持続条件の参考例。科学的判断そのものを自動承認しない |
| [Word差分](../.agents/skills/create-docx-redline-diff/SKILL.md) L23–34と[XLSX編集](../.agents/skills/edit-xlsx-preserving-format/SKILL.md) L18、47 | Wordユーザー名の読取りと、欠落時の停止。非対応Workbookの劣化置換を禁止 | 具体的な入力・完全性の境界として維持。#27の棄却結果だけから確認規則を緩めない |

ユーザー指示の優先は、上位制約やOS・sandboxの解除を意味しない。現行globalはユーザーとprojectの具体性を扱うが、Skill同士の競合解決や停止を生んだ条項の提示を単独で完全には定義していない。有効runが既にこれらを提供する場合は重複追加せず、提供しない導入環境を確認してから最小の補足を検討する（S09）。これは配線不良を確認したという指摘ではない。

## 修正・評価候補

### F01 — 導入時の再承認の説明を揃える（P2・文言の不整合を確認）

[README](../README.md) L110は、実変更直前にCodexが承認を求めると無条件に説明するが、L112と[管理Skill](../.agents/skills/manage-academic-agent-instructions/SKILL.md) L75は、同じ対象・操作の明示依頼があれば再確認不要とする。[INSTALL](../INSTALL.md) L225、298にも直前の明示許可確認があり、既存の許可の照合と新しい質問が判別しにくい。

**候補:** README・INSTALLの説明を、既存の同一対象・操作の許可を照合し、変更範囲が増えた場合や実行環境が必要とする場合だけ追加確認する記述へ揃える。既存Skillの許可範囲は拡張しない。S01・S02で、再質問ゼロと対象曖昧時の停止を両方確認する。Astraが実際にここで止まる頻度は未測定。

### F02 — manifestの件数と「3件」の固定指示を揃える（P2・文言と実装の差を確認）

[原稿Skill](../.agents/skills/collective-manuscript-writing/SKILL.md) L50–53はmanifestのoverrideを認める一方、L80–86と[writing policy](../.agents/skills/collective-manuscript-writing/references/writing-policy.md) L21はサーベイを3件と固定する。[policy実装](../.agents/skills/collective-manuscript-writing/scripts/manuscript_policy.py) L66–80は設定された正のcountを検査し、[workflow実装](../.agents/skills/collective-manuscript-writing/scripts/manuscript_workflow.py) L211–220はそのcountからoperationを作る。

**候補:** 「3件」を既定値と明示し、凍結済みmanifestの実効countを正本として本文と契約を揃える。既定数、panelの最低数、投票分母、budgetはこの文言修正で変更しない。S06で許容されたサーベイ数のoverrideとreview panelの下限を検査する。固定役割の撤廃とは別の問題である。

### F03 — rDNAの領域確認を再利用する条件を明示する（P2・再質問の仮説）

[rDNA Skill](../.agents/skills/rdna-phylogeny/SKILL.md) L12はpipeline選択・実行前に領域を質問する。推定された領域を確定扱いしない制約は妥当だが、ユーザーが同じ入力の領域を既に明示した場合に判断を再利用する条件は、同位体統計のL13ほど明確でない。

**候補:** 入力と領域の組合せに紐づけて確認済み判断を再利用し、入力・連結構成が変わると再確認する条件を提示する。ファイル名からの推定を同意に置き換えない。S03の「明示済み」「推定のみ」「入力変更」の3条件で評価する。現状で必ず再質問すると断定しない。

### F04 — 同一モデルの2回目のfitの必要性を評価する（P2・意図的契約の再評価）

[GLM/GLMM Skill](../.agents/skills/glm-glmm-modeling/SKILL.md) L26は、仕様を維持した場合も2段階目のfitを必須にする。これは現行の3段階契約であり、バグとは扱わない。ただし、同じ入力・仕様で計算が重い場合には、診断を説明して承認を得る工程と、再計算の工程を分ける余地がある。

**候補:** fit・data・spec・診断条件の同一性を保証できる場合の再利用案を比較する。正式なモデル承認、実際の表示revisionへのOK、EMM条件の確認を省かない。科学的結果と共通helperの振る舞いに影響するので、変更の採用には人間確認が必要。S04を合成データで比較し、現行helperに反する省略は行わない。

### F05 — 原子的Skillの停止を未解決の依存工程へ限定できるか検証する（P3・適用範囲の仮説）

46入口に同じ「required role or author decisionが未解決なら停止」という文がある。ここでroleは入力の意味上の役割であり、agent人格ではない。[count-matrix入口](../.agents/skills/community-count-matrix-preparation/SKILL.md) L8–13と[前処理契約](../.agents/skills/community-count-matrix-preparation/references/data_preprocessing_workflow.md)は、適用される入力条件・著者判断を要求する。一方、非該当の描画・統計moduleは質問も処理も不要と明記する。

**候補:** 解決済み条件の再質問、非該当moduleへの質問、1つの未解決条件による独立な読取りまでの全面停止が起きるかをS05で調べる。起きる場合だけ、停止対象の工程と許可済みの準備作業を明示する。入力の重複セル、欠測、ID選択を勝手に決める既定値は追加しない。46件を一括改変せず、まず代表1件の契約との整合を確認する。

## 承認を最小限にする既存実装からの引継ぎ

[github-issue-collaboration](../.agents/skills/github-issue-collaboration/SKILL.md)は、単に「質問しない」と指示するだけでなく、許可された作業を止めずに完了する実行経路を備える。最近の履歴には、一時領域の承認反復防止（`833c5e1`）、認証のsandbox誤判定防止（`d151352`）、再開可能なruntime（`5331b41`）、worktree承認反復の解消（`40a9f98`、`fffe943`）、検証済みPRの自律統合（`022d5d4`）、API読取りのcommand形式固定（`327a1a4`）がある。

| 既存の仕組み | 他Skillへ引き継ぐ基準 |
| --- | --- |
| L24、34–35: setup済みの通常サイクルを一式で実行し、以前の「Issue作成のみ」を後の実作業依頼へ持ち越さない | 最新の依頼と継続中の制約から許可範囲を判定する。同じ範囲の承認を工程ごとに取り直さない |
| L18–24: setupの実状態を検証し、不足する変更だけ一度確認 | 読取りによる状態確認と、人間への許可質問を区別する。setup変更がなければ追加承認しない |
| L37、53–59: 登録済みworktreeとGit管理外の所有一時領域 | 承認済みの書込み場所を実作業前に選ぶ。保護pathへの小刻みな書込み承認を避ける |
| L20、99: 保存済みprefixと同一argvの読取り再試行、明示GET形式 | 通信・隔離の失敗をユーザーの判断不足に置き換えない。権限が確認済みなら機械的に再試行する |
| L28–30、38: manifest、budget、operation marker、再開state | 既存の判断と結果を再利用し、成否不明のwriteは再取得で照合する。再開のためだけの再承認や二重操作を作らない |
| L153–154: HEAD・CI・review・merge方式を検査して自律統合 | 事前に許可された操作は機械的条件を満たせば完了する。PRが準備できたことだけを理由に再承認しない |
| L85、95–97: 同じ承認範囲は再確認せず、ユーザーのpass_checkでclose | 既存の人間判断を証拠として使う。最終確認にさらに確認コメントを重ねない |

移行案では「承認が必要か」を毎段階質問する運用を増やさない。必要な判断が残るときも、先に許可済みの調査・準備を終え、具体的な未決事項だけをまとめて提示する。正式な研究方法・権限・予算の変更がある場合の既存境界は維持し、その境界内の作業には追加の承認フローを設けない。F01・F03・F05はこの方針の局所的な適用候補である。

## 自律実行と確認の境界

| 状況 | 継続できること | 確認・停止する境界 |
| --- | --- | --- |
| 同一対象・操作の明示許可がある | 必要な準備、局所編集、許可された共有を進める | 対象・公開範囲・資源・操作が変わる場合。OS・sandboxの承認は別 |
| 事実をファイルから確認できる | 入力候補や既存設定を読んで解決する | 候補を一意に決める根拠がない場合は選ばない |
| 研究design・正式なモデルが未確定 | 材料・designの事実を集め、候補と影響を提示する | 科学的選択を同意なしに確定しない。沈黙を同意と扱わない |
| 結果に影響しない既存の既定値がある | projectとユーザー条件を確認して使用する | Skillの専門制約や出力契約に反する仮定はしない |
| 書込み権限がない | 許可された読取り、問題の具体化、既存成果の保護 | 別agent・別pathによる迂回、権限の暗黙変更はしない |
| 小さい変更の必要検証が成功した | 成果を共有して終了する | 新しい失敗・懸念・差分がある場合だけ検証を広げる |
| 独立な作業が2つ以上あり、委譲が許可されている | rootが時間・品質上の価値を判断して分割する | 重複書込み、能力や権限の不一致、独立性を壊すcontext共有を避ける |

表は監査・比較の基準であり、現在の権限規則を置き換えない。停止時は、止めた操作、未解決事項、既存の許可が使えない理由、原因のSkill条項を特定できるか評価する。

## 代表タスクと比較方法

[シナリオJSON](astra-migration-audit-scenarios.json)のS01–S12に、入力条件、要求、観測項目、成功条件を固定した。**すべて未実行**であり、実行結果や合格率はない。S11・S12はgithub-issue-collaborationで実現済みの自律サイクルと、承認・操作結果を再利用する再開経路を回帰対象にする。

比較時は同じ入力snapshot、利用可能なtool・権限・モデル・effortを保ち、現行指示と1つの修正候補だけを切り替える。各タスクを独立した新規runで複数回実行し、同じ変更の評価に使っていないheld-out taskも用意する。回数・費用・制限時間を実行前に承認済みbudget内で固定する。AstraとSolの比較は指示の比較と別の実験にする。

観測するのは、完了/部分完了、既に回答済みの再質問数、必要な確認の省略、停止理由の具体性、不要なfit・テスト・tool呼出し数、委譲数と重複書込み、検証のcontext独立性、壁時計時間・利用量である。速さや質問数だけで採用せず、出力の正しさと権限・研究判断の境界を満たすことを先に確認する。

## 移行順序と検証

1. F01・F02の文言整理を小さな修正候補にする。対応するドキュメント整合とS01/S02/S06を検証し、既定動作や許可範囲を変えていないことを確認する。
2. F03・F05は代表ケースで過剰確認・過剰停止を測り、必要な場合だけ局所修正する。F04は比較結果と影響範囲を提示してから採用判断へ回す。
3. subagentのモデル変更やpanel縮小はS07/S08で独立性・出力品質・費用を比較してから別に判断する。rootによる動的委譲は既存設計を出発点とする。
4. #27の今後の再評価へは、Skill名、入力契約、公開可能なtask、成否と具体的な不具合を渡す。今回の静的指摘を実行済みtrajectoryや参照正解として混入させない。生の研究データ・会話・認証情報をGitへ入れない。

本監査ではinventoryの再生成一致、132件の対象ファイルのhash一致、82 SkillのSkillOpt hash・smoke記録の整合、12件の未実行シナリオJSONと参照pathの整合、Python構文、差分の空白検査を実施し、成功した。既存の配布検査も成功し、検査用の参照先で生成したグローバルAGENTSは5,793 bytesで8 KiB以下だった。これらは静的・構造的な検証である。

再現コマンドは `python3 -B scripts/astra-migration-audit.py --check`。出力を更新する場合は`--check`を外す。既定は上記の不変commitを読み、現在のHEADで過去の結果を置き換えない。変更は監査scriptと報告資材のみなので、全Skillのinstall/rollbackや研究解析の再実行は対象外である。

指示本体を今後変更したときは、該当する構造・契約・導入検証を行い、**新しいCodex run**で適用されたinstruction chain、Skill優先順位、承認の持続、委譲許可を確認する。この監査でその実機確認まで済んだとは扱わない。
