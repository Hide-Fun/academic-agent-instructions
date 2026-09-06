# 原子的解析Skill一覧

手元の解析スクリプトを静的に調査し、再利用する処理の入力・順序・パラメータ・停止条件をSkillへまとめました。スクリプト1本につき1件ではなく、用途と処理契約が同じ範囲を一つのfamilyとして整理しています。

現行の原子的解析仕様は37件です。初回66件から同位体統計3件とGLM・GLMM関連15件を統合し、季節別同位体作図2件を削除しました。さらに同位体作図2件、PERMANOVA4件、群集前処理3件の入口を統合先のモード別参照へ移しました。個人作成Skillは計71件（通常利用対象66件・非推奨5件）です。[今回の統合と移行条件](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/docs/skill-consolidation-2026-09.md)を参照してください。この一覧は独立した固定仕様37件だけを数え、統合先の入口と内部モードは含めません。

| 構成 | Skill数 |
| --- | ---: |
| 前処理のみ | 25 |
| 可視化のみ | 9 |
| 統計のみ | 2 |
| 前処理と統計 | 1 |

現行37件の原子的処理は前処理140、可視化84、統計7。未確定事項は計400件（前処理252・可視化126・統計22）です。同じ種類の判断が複数Skillに必要な場合もあるため、独立した科学的疑問がこの数だけあるという意味ではありません。統合後の対話で確認する項目はこの集計に含めません。

## 使う前に

入力は一つの解析対象に限定します。必要なモジュールの手順MDとパラメータJSONを読み、列の役割、キー、採用する分岐、欠測方針などを実データに合わせて確定してください。未確認値は `null` と `author_input_needed` に残してあり、便宜的な既定値ではありません。

統計モジュールを持つ3件は、実験単位・反復構造・block・比較familyなどの判断が終わるまで `execution_readiness.status = blocked` です。構造検査に通っても、独立性やモデルの妥当性が確認されたことにはなりません。

例えば次のように、先に適用条件を確認できます。

```text
$two-group-welch-audit を使い、この2群データに必要な列対応と研究デザイン上の確認事項を整理してください。未確定事項を埋めるまで検定は実行しないでください。
```

`isotope-data-processing`、`isotope-plot-delta`、`isotope-plot-epsilon`は計算と単一project描画の既存契約を維持し、汎用の量・reference表示・複数panel・保存判断は`isotope-figure-workflow`へ集約しました。`isotope-statistical-processing` はLMを初期候補とするユーザー確認方式へ更新し、モデル適合・診断・emmeans比較を統合しました。旧動的軸同位体仕様は、各δ・ε作図Skill内の`dynamic-spec`モードへ移しました。named-list実装とは入力role・描画helper・layer順を分け、同じ関数へ暗黙に変換しません。季節別同位体作図Skillは配布対象から削除しました。

## 統合した同位体統計Skill

次の旧入口は廃止し、[isotope-statistical-processing](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/isotope-statistical-processing/SKILL.md) に統合しました。

- `amino-acid-isotope-direct-category-model-analysis`
- `multiresponse-isotope-mixed-model-analysis`
- `multiresponse-isotope-tukey-contrast-analysis`

[移行記録](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/isotope-statistical-processing/references/migration.md) と [実行例](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/isotope-statistical-processing/references/example.md) を参照してください。過去の出典照合結果は当時の仕様の記録であり、この統合後の実装検証とは区別します。

## 統合したGLM・GLMM Skill

固定効果GLM3件、GLMM7件、二項前処理・診断4件、多重比較1件の旧15入口は、[glm-glmm-modeling](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/glm-glmm-modeling/SKILL.md) に統合しました。旧名と出典は [移行記録](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/glm-glmm-modeling/references/migration.md) と [出典保存JSON](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/glm-glmm-modeling/references/migration-provenance.json) を参照してください。

1. Step 1: `formula`、`family`、`link` の推奨案を理由付きで示し、ユーザー確認後に基礎モデルを実行して `summary(mod)` と `DHARMa::simulateResiduals()` の結果を示す。
2. Step 2: 過分散への対応、`dispformula`、`ziformula`、priorの有無と内容を再確認し、承認された改訂モデルと診断を再表示する。ユーザーがモデルに明示的なOKを出すまで次へ進まない。
3. Step 3: 採用モデルからemmeans多重比較を行い、モデルRDS、broom／broom.mixedのtidy CSV、emmeans結果CSVを保存する。適用可能なpairwise比較ではTukeyを既定候補とし、比較family・尺度も確認する。

標準エンジンは `glmmTMB` です。旧glht・blmeの呼出契約や数値結果の互換性は保証しません。この統合は対話と実行を含むため、下記の37件用の固定仕様構造・受入hash検査とは区別します。`isotope-statistical-processing` は統合対象に含めず維持します。

## 同梱内容

以下の原子的仕様37件では、各Skillの `SKILL.md` が必要な参照資料への入口です。次のMD／JSONの3組を同梱し、該当しないモジュールは `out_of_scope` と明記しています。

| モジュール | 手順 | パラメータ |
| --- | --- | --- |
| 前処理 | `data_preprocessing_workflow.md` | `data_preprocessing_params.json` |
| 可視化 | `data_visualization_workflow.md` | `data_visualization_params.json` |
| 統計 | `statistical_analysis_workflow.md` | `statistical_analysis_params.json` |

出典は `references/source_provenance.json` に相対locatorと内容hashで記録しています。元コード・研究データ・図表はコピーしていません。`scripts/quick_validate.py` と `tests/contract_test.py` は仕様の構造検査専用です。

## Skill一覧

処理数の順序は PREP / VIZ / STAT、未確定数は全モジュールの合計です。

| Skill | 用途 | 処理数 | 未確定 |
| --- | --- | ---: | ---: |
| [amplicon-type-feature-abundance-summary](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/amplicon-type-feature-abundance-summary/SKILL.md) | Summarize abundance by type and feature | 2 / 0 / 0 | 6 |
| [annotated-fungal-otu-assembly](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/annotated-fungal-otu-assembly/SKILL.md) | Assemble counts with fungal annotations | 9 / 0 / 0 | 24 |
| [camera-event-interval-outlier-filtering](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/camera-event-interval-outlier-filtering/SKILL.md) | Remove interval-tail event candidates | 6 / 0 / 0 | 11 |
| [categorical-evidence-priority-aggregation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/categorical-evidence-priority-aggregation/SKILL.md) | Reduce evidence codes by explicit priority | 1 / 0 / 0 | 5 |
| [community-gunifrac-distance-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/community-gunifrac-distance-preparation/SKILL.md) | Align features and calculate UniFrac variants | 6 / 0 / 0 | 6 |
| [community-gunifrac-metadata-alignment](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/community-gunifrac-metadata-alignment/SKILL.md) | Align a UniFrac distance with metadata | 6 / 0 / 0 | 7 |
| [community-log-abundance-heatmap-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/community-log-abundance-heatmap-visualization/SKILL.md) | Draw a faceted log-abundance heatmap | 0 / 8 / 0 | 13 |
| [community-pcoa-embedding-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/community-pcoa-embedding-preparation/SKILL.md) | Derive corrected PCoA scores and diagnostics | 12 / 0 / 0 | 8 |
| [community-richness-extrema-audit](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/community-richness-extrema-audit/SKILL.md) | Summarize observed richness extrema | 3 / 0 / 0 | 6 |
| [compositional-bray-distance-calculation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/compositional-bray-distance-calculation/SKILL.md) | Calculate Bray dissimilarity from composition | 1 / 0 / 0 | 8 |
| [compositional-clr-transformation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/compositional-clr-transformation/SKILL.md) | Apply an all-value pseudocount CLR transform | 6 / 0 / 0 | 5 |
| [compositional-simper-analysis](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/compositional-simper-analysis/SKILL.md) | Compute SIMPER composition contributions | 0 / 0 / 2 | 8 |
| [count-response-reshape-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/count-response-reshape-preparation/SKILL.md) | Reshape and parse integer response counts | 4 / 0 / 0 | 11 |
| [demultiplexed-length-total-summary](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/demultiplexed-length-total-summary/SKILL.md) | Sum sequence lengths within each sample | 1 / 0 / 0 | 4 |
| [direct-category-comparison-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/direct-category-comparison-preparation/SKILL.md) | Filter and collapse direct-comparison groups | 3 / 0 / 0 | 14 |
| [diversity-stratified-outgroup-sampling](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/diversity-stratified-outgroup-sampling/SKILL.md) | Select diversity-stratified reference records | 11 / 0 / 0 | 12 |
| [embedding-coordinate-metadata-join](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/embedding-coordinate-metadata-join/SKILL.md) | Join normalized embedding IDs to metadata | 5 / 0 / 0 | 9 |
| [event-interval-timeline-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/event-interval-timeline-visualization/SKILL.md) | Draw prepared event intervals and time bands | 0 / 13 / 0 | 15 |
| [fungal-eligibility-filtering](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/fungal-eligibility-filtering/SKILL.md) | Filter fungal identifications by authority | 3 / 0 / 0 | 10 |
| [grouped-rate-mean-sd-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/grouped-rate-mean-sd-visualization/SKILL.md) | Draw grouped rates with mean and SD | 0 / 5 / 0 | 8 |
| [grouped-response-box-jitter-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/grouped-response-box-jitter-visualization/SKILL.md) | Draw response boxplots with jittered points | 0 / 6 / 0 | 11 |
| [kingdom-abundance-summary](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/kingdom-abundance-summary/SKILL.md) | Summarize abundance by unit and kingdom | 1 / 0 / 0 | 7 |
| [multiresponse-category-analysis-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/multiresponse-category-analysis-preparation/SKILL.md) | Prepare category-coded response-wise tables | 11 / 0 / 0 | 16 |
| [multiresponse-category-model-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/multiresponse-category-model-preparation/SKILL.md) | Prepare category-by-response input bundles | 11 / 0 / 0 | 15 |
| [multivariate-dispersion-analysis](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/multivariate-dispersion-analysis/SKILL.md) | Test dispersion of a supplied distance | 0 / 0 / 2 | 8 |
| [nmds-group-hull-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/nmds-group-hull-visualization/SKILL.md) | Draw NMDS groups with hulls and labels | 0 / 14 / 0 | 37 |
| [occurrence-coordinate-point-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/occurrence-coordinate-point-preparation/SKILL.md) | Prepare occurrence points from supplied tables | 4 / 0 / 0 | 10 |
| [phylogeny-reference-record-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/phylogeny-reference-record-preparation/SKILL.md) | Normalize supplied phylogeny references | 17 / 0 / 0 | 16 |
| [pipeline-count-total-comparison](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/pipeline-count-total-comparison/SKILL.md) | Compare supplied pipeline count totals | 4 / 0 / 0 | 11 |
| [pipeline-structural-table-comparison](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/pipeline-structural-table-comparison/SKILL.md) | Inspect structural differences between tables | 1 / 0 / 0 | 10 |
| [pre-experimental-isotope-subset-preparation](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/pre-experimental-isotope-subset-preparation/SKILL.md) | Prepare a selected-time isotope subset | 6 / 0 / 0 | 11 |
| [prepared-backbone-rank-subsetting](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/prepared-backbone-rank-subsetting/SKILL.md) | Subset a prepared taxonomy backbone by rank | 2 / 0 / 0 | 9 |
| [prepared-umap-coordinate-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/prepared-umap-coordinate-visualization/SKILL.md) | Draw one prepared UMAP view | 0 / 4 / 0 | 9 |
| [rnaseq-pca-score-visualization](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/rnaseq-pca-score-visualization/SKILL.md) | Draw supplied PCA scores and variance labels | 0 / 4 / 0 | 8 |
| [transition-scenario-sensitivity-heatmap](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/transition-scenario-sensitivity-heatmap/SKILL.md) | Draw a prepared scenario probability heatmap | 0 / 7 / 0 | 13 |
| [two-group-welch-audit](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/two-group-welch-audit/SKILL.md) | Audit a declared two-group Welch mean difference | 4 / 0 / 3 | 7 |
| [two-row-tagged-plot-composition](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/two-row-tagged-plot-composition/SKILL.md) | Compose two prepared plots with semantic tags | 0 / 23 / 0 | 12 |

## 調査と未解決範囲

一次探索では147 Git repository rootから2371候補ファイルを列挙し、1771件に解析・ワークフローのシグナルがありました。生成物、外部依存、環境、test fixtureなどを区別しており、この数はSkill化した解析数ではありません。

初回調査時の出典台帳は457 block、177 source fileです。当時の採用94 blockを66 familyへまとめ、358 blockは採用経路・境界などが未解決、5 blockは非解析として除外しました。未解決blockを完成Skillとして配布していません。

静的なソース照合、独立したoperationによる仕様レビュー、null／質問／停止条件、原子的処理の対応、既存Skillとの用途重複を検査しました。途中で検出した既定値の誤記、前処理と統計の混在、同位体ラベルのgroup継承契約の欠落は修正しています。

元の解析、モデル、描画helper、図の再生成は実行していません。科学的妥当性、数値結果、入力データへの適合性、helperの実際の挙動、ラベル重なりやclipは未検証です。出典の採用経路が確定できない分岐も、勝手に選ばず質問として保持します。

- [調査台帳の概要](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.collective/artifacts/accepted/analysis-script-inventory-summary-v2.md)
- [採用family台帳](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.collective/artifacts/accepted/analysis-family-catalog-v12.tsv)
- [出典block台帳](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.collective/artifacts/accepted/analysis-operation-provenance-v12.tsv)
- [v12独立検証](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.collective/artifacts/accepted/analysis-family-catalog-v12-verification.md)
- [パッケージ受入結果](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.collective/artifacts/accepted/atomic-analysis-acceptance-report.md)

## セットアップと検査

通常の個人Skillセットアップで、各正本からグローバル環境へリンクを作成します。既存の同名パスは退避する方式です。導入・復元は対象を確認してから行い、追加後は新しいCodex runで検出を確認してください。手順は [INSTALL.md](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/INSTALL.md#個人作成skillのリンク管理) を参照してください。

現行配布台帳 `scripts/atomic-analysis-active-index.json` に載る37パッケージをオフラインで検証できます。初回66件の受入台帳・manifestsは履歴として保持し、通常の検査やセットアップは現行台帳・正本を使用します。統合先の `glm-glmm-modeling` はこの固定仕様検査には含めず、統合Skillの動作を別途検証します。

```sh
python3 -B scripts/check-atomic-analysis-skills.py --root .
```

全Skill構造・導入スクリプト・lockを含む検査は `bash scripts/check-skills.sh` です。原子的解析Skillの検査では、内容hashと検証器の同一性を確認してから最小contract testだけを実行し、研究用解析helperを実行しません。導入もRや解析package、外部CLI、認証情報の設定を自動で追加しません。
