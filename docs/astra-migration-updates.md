# Astra監査に基づくAGENTS・Skill更新

> 現行構成への適用状態: stale。2026-09-06の[Skill統廃合](skill-consolidation-2026-09.md)前の記録です。元の評価結果と基準commitは保持し、統合後の入口に対する再評価は未実施です。

2026-09-06 / [Issue #28](https://github.com/Hide-Fun/academic-agent-instructions/issues/28)

更新前の基準commit: `266b0504de0ba852bacbd0f2f62c6385979df521`（監査PR #30統合後）。ユーザーの追加依頼「AGENTS.mdとの指示の間に不整合がないか見る」「監査に基づくSkill更新も行う」に基づき、監査のみだった前工程から変更工程へ進めた。

## 整合確認と変更

監査で確認した指摘を、グローバル正本・判断ガイド・Git規則・Rテンプレートと照合した。対象箇所では、許可の状態確認と新しい承認質問が混同される表現、依頼された報告書の作成まで禁止すると読める表現、未決事項による停止範囲の曖昧さを修正した。全Skillの依存文書に矛盾が一切ないという保証ではない。

| 対象 | 更新内容と境界 |
| --- | --- |
| `global/AGENTS.md.in`、`global/docs/decision-safety.md`、`global/docs/git-workflow.md`、`templates/research-r/AGENTS.md` | ユーザーの具体的依頼・適用中のAGENTSとSkill既定の優先関係を明記。同じ対象・操作・入力条件の許可や判断を再利用する。報告書の作成・保存が依頼に含まれる場合の実行を明示し、会話だけのレビューとは区別する。未決条件に依存する工程だけを保留し、Skillを理由に停止する場合は条項を説明する。上位制約・権限・既存差分保護は維持。 |
| F01: README、INSTALL、`manage-academic-agent-instructions` | 実行直前の確認を、既存の許可と解決済み対象の照合として統一。明示的な導入・復元依頼があれば、Skillの自動選択を理由に再承認を要求しない。helperの安全検査と退避は維持。 |
| F02: `collective-manuscript-writing` | サーベイ・review・prose-flow・追加panelの件数は凍結済みmanifestを優先。3件などの数は既定値として扱う。独立context、review最低3件、厳密過半数、助言を票にしない規則、予算を維持。 |
| F03: `rdna-phylogeny` | 同じ入力と領域・連結構成への明示済み判断を再利用。ファイル名からの推測を承認に置き換えず、変更箇所・未決事項だけを確認する。 |
| F04周辺: `glm-glmm-modeling` | 同じdata・spec・該当revisionの実際の回答を再利用。診断後は記録済み判断を確認し、新しい証拠による変更・未決事項だけを質問する。表示したrevisionへのOKと3段階契約を維持。 |
| F05: 原子的Skill 46件と生成テンプレート | roleは入力の意味上の役割と明記。既存の入力事実・同じ条件への実際の判断を再利用し、非該当moduleへの質問を避ける。未解決条件に依存する工程だけ保留する。moduleの解析契約・必須入力・科学的判断は変更せず、不足値や同意の捏造を禁止。 |

個人Skill入口の更新は計50件（原子的46件と上記4件）。全82件の一律短縮や、agentモデル・固定役割の変更は行っていない。F05の共通入口については、代表のcount-matrix契約と適用外moduleの扱いを確認したうえで、同じ入口文を46件と生成元に揃えた。Astraの過剰停止を実測した結果による変更ではなく、ユーザーの承認最小化方針と既存契約を明確にする更新である。

F04の「仕様が同じなら2回目のfitを省略する」案は採用していない。現行helperは再fitを含む意図的な契約であり、入力・乱数・診断を含む出力同等性を検証していないため、計算の省略は今回の文言調整に含めない。

## 検証と記録の扱い

- `scripts/check-global-distribution.sh`: 生成AGENTSは6,682 bytesで8 KiB以内。11文書と11参照を検証。
- `scripts/check-skills.sh`: 個人Skill 82件の構造・構文、lock、131件の回帰テスト、一時CODEX_HOMEでのリンク作成・既存ファイル/ディレクトリの退避・検証・復元、原子的Skillの内容hashと契約を検証。
- 原稿workflowの31テスト: 凍結時にサーベイ4件を設定し、元manifestを後から1件に変えてもplan・contractは4件のままになること、独立contextとreview最低件数を含めて検証。
- `scripts/astra-migration-audit.py --check`: 元の監査inventory・scenarioを当時の固定commitから再現。今回の更新後の内容を、以前のSkillOpt結果で評価済みとは扱わない。
- `git diff --check`: 差分の空白検査。

原子的Skillの現行indexは更新後の内容hashへ更新し、過去のaccepted index・出典・module契約は保持した。過去の統合テスト2件は、現行packageの内容を過去のhashへ永久固定する検査から、存続・廃止対象と出典bindingを保つ検査へ修正した。現行内容とhashの一致・閉じたファイル集合・validator同一性は既存の原子的Skill checkerで引き続き検証する。

## 適用と未実測項目

導入済みグローバル環境への配置や研究解析は実施していない。配布元を更新しても現在のrunのinstruction chainが切り替わるとは扱わない。導入後の新しいCodex runで、有効なAGENTS、既存承認の再利用、曖昧入力時の保留範囲を確認する必要がある。

[元のS01–S12](astra-migration-audit-scenarios.json)はモデルによる行動比較としては引き続き`not_run`。今回の静的確認・helperテストと、Astraでの確認回数・完了率・品質の実測は別である。GLM再fit省略やagentモデル変更の効果も未測定。
