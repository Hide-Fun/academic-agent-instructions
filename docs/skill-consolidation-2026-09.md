# Skill統廃合の移行記録

2026-09-06。ユーザーが承認した5組の統合と、後期実装がある`word-tracked-editor`の削除を実施しました。82件から13入口を除き、PERMANOVAと群集前処理の2入口を追加して、計71件（通常利用対象66件・非推奨5件）にします。

## 旧名と統合先

| 旧入口 | 統合先・後継 |
| --- | --- |
| `dynamic-limit-isotope-delta-visualization` | [isotope-plot-delta](../.agents/skills/isotope-plot-delta/SKILL.md) |
| `dynamic-limit-isotope-epsilon-visualization` | [isotope-plot-epsilon](../.agents/skills/isotope-plot-epsilon/SKILL.md) |
| `community-single-predictor-permanova-analysis` | [community-permanova-analysis](../.agents/skills/community-permanova-analysis/SKILL.md) |
| `community-stratified-group-permanova-analysis` | [community-permanova-analysis](../.agents/skills/community-permanova-analysis/SKILL.md) |
| `community-stratified-pairwise-permanova-analysis` | [community-permanova-analysis](../.agents/skills/community-permanova-analysis/SKILL.md) |
| `bray-group-permutation-analysis` | [community-permanova-analysis](../.agents/skills/community-permanova-analysis/SKILL.md) |
| `community-count-matrix-preparation` | [community-data-preparation](../.agents/skills/community-data-preparation/SKILL.md) |
| `community-presence-absence-preparation` | [community-data-preparation](../.agents/skills/community-data-preparation/SKILL.md) |
| `community-feature-label-normalization` | [community-data-preparation](../.agents/skills/community-data-preparation/SKILL.md) |
| `cognitive-rhythm-writing` | [japanese-tech-writing](../.agents/skills/japanese-tech-writing/SKILL.md) |
| `naturalize-japanese-prose` | [japanese-tech-writing](../.agents/skills/japanese-tech-writing/SKILL.md) |
| `mycoheterotrophy-manuscript-writer` | [write-audit-academic-manuscript](../.agents/skills/write-audit-academic-manuscript/SKILL.md) |
| `word-tracked-editor` | [create-docx-redline-diff](../.agents/skills/create-docx-redline-diff/SKILL.md) |

## 維持する違い

- 同位体作図は各δ・εSkill内の`dynamic-spec`モードへ旧仕様を移し、named-list R関数を維持します。入力role、外部plot component、ラベル条件、singletonの描画順が異なるため、暗黙のadapterは追加しません。
- 日本語執筆は技術文書、緩急、自然化を目的別に選びます。局所推敲へ技術書全体の整形規範を持ち込みません。
- PERMANOVAは単独説明変数、ブロック内全体検定、ブロック内ペア比較、raw Brayの4モードです。検定エンジン、交換可能性、seed、比較family、補正法を統一しません。
- 群集前処理はcount matrix、long presence、feature labelsの3モードです。入出力形状が異なるため、自動的な直列pipelineにはしません。
- 菌従属栄養の執筆資料は一般の論文執筆Skill内の分野別参照へ移し、該当分野の作業時だけ読みます。
- `word-tracked-editor`は削除します。ユーザーが意図した後期実装である`create-docx-redline-diff`のコード・引用処理・既定値は変更しません。旧Skillの引用保護必須規則や広い操作仕様を後継へ追加しません。

## 検証と記録

移動した原子的仕様9件は全参照ファイルのbyte hashと出典を[移行台帳](../scripts/skill-consolidation-2026-09.json)で追跡します。旧受入台帳は書き換えず、現行原子的台帳から9入口を除きます。移行後の仕様は中央検証器のモジュール検査で、null・停止条件・手順対応を引き続き確認します。検証は仕様と配布構造を対象とし、解析や描画の数値的な互換性を証明するものではありません。

SkillOptとAstraの既存評価JSONは旧構成のスナップショットとして保持します。統合後の71件に対してはstaleであり、以前の評価を新入口の品質保証に使いません。今回、それらの高コスト評価は再実行しません。

`_book/SKILLS.md`と`_book/ATOMIC_ANALYSIS_SKILLS.md`は `scripts/sync-book-skill-indexes.py` で現行正本へ同期します。相対リンクはGitHub上の正本へ変換し、Book内の古いSkillコピーへ誘導しません。Book本体の全再生成とは分けて検証します。

## 導入先への影響

この変更はリポジトリの配布正本が対象です。旧名へのグローバルリンクがある場合は参照先がなくなります。導入先の実体・コピー・リンクを一律に削除せず、`manage-personal-skills`の`inspect`で後継の状態を確認し、必要な後継名を`--skill`または`-Skill`で指定して導入します。旧名の残存pathは、同helperの `retire-inspect` / `retire-dry-run` で明示した名前だけを調べ、承認後に `retire` で復元可能な退避を行います。登録済みの削除された正本への絶対リンクだけが対象です。`retire-rollback` は記録済みbackupを復元し、新しく作られた同名パスを保護します。

新しいCodex runで、71件構成、新入口の選択、旧名の解消、submission-check系5件の非推奨・自動選択抑止を確認してください。既存のsubmission-check導入経路は維持します。

## 2026-09-17: Astra向けの追加統合

解析仕様を変更せず、9入口を4つのモード選択入口へ統合した。

| 旧Skill | 移行先 / モード |
| --- | --- |
| community-gunifrac-distance-preparation | community-phylogenetic-distance / feature-alignment |
| community-gunifrac-metadata-alignment | community-phylogenetic-distance / metadata-alignment |
| pipeline-count-total-comparison | pipeline-table-comparison / count-totals |
| pipeline-structural-table-comparison | pipeline-table-comparison / structure |
| rnaseq-pca-score-visualization | prepared-ordination-visualization / pca |
| prepared-umap-coordinate-visualization | prepared-ordination-visualization / umap |
| nmds-group-hull-visualization | prepared-ordination-visualization / nmds |
| grouped-rate-mean-sd-visualization | grouped-response-visualization / mean-sd |
| grouped-response-box-jitter-visualization | grouped-response-visualization / box-jitter |

各モードのworkflow・parameters・provenanceは移行前と同じbytesを保持し、既存の移行検査で照合する。元のhelper契約・欠測・科学的判断を新しい既定値で補わない。統合Skillの全モードを順番に実行する必要はない。

Rテンプレートの文書配線には `research-r-workflow` を追加した。現行は個人Skill 69件（通常64、非推奨5）、独立した原子的Skillは28件。過去の受入台帳や評価結果は履歴として保持し、現行の性能評価と混同しない。
