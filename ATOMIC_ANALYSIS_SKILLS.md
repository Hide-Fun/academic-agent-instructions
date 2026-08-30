# 原子的解析Skill一覧

手元の解析スクリプトを静的に調査し、再利用する処理の入力・順序・パラメータ・停止条件をSkillへまとめました。スクリプト1本につき1件ではなく、用途と処理契約が同じ範囲を一つのfamilyとして整理しています。

現行の原子的解析仕様は63件です。初回66件のうち同位体統計3件を既存の `isotope-statistical-processing` に統合し、個人作成Skillの配布対象は計90件になりました。この一覧の63件は手順仕様であり、統合先の同位体統計SkillにはR実装と使用例があります。

| 構成 | Skill数 |
| --- | ---: |
| 前処理のみ | 31 |
| 可視化のみ | 13 |
| 統計のみ | 17 |
| 前処理と統計 | 2 |

現行63件の原子的処理は前処理163、可視化119、統計82。未確定事項は計737件（前処理309・可視化239・統計189）です。同じ種類の判断が複数Skillに必要な場合もあるため、独立した科学的疑問がこの数だけあるという意味ではありません。

## 使う前に

入力は一つの解析対象に限定します。必要なモジュールの手順MDとパラメータJSONを読み、列の役割、キー、採用する分岐、欠測方針などを実データに合わせて確定してください。未確認値は `null` と `author_input_needed` に残してあり、便宜的な既定値ではありません。

統計モジュールを持つ19件は、実験単位・反復構造・block・比較familyなどの判断が終わるまで `execution_readiness.status = blocked` です。構造検査に通っても、独立性やモデルの妥当性が確認されたことにはなりません。

例えば次のように、先に適用条件を確認できます。

```text
$two-group-welch-audit を使い、この2群データに必要な列対応と研究デザイン上の確認事項を整理してください。未確定事項を埋めるまで検定は実行しないでください。
```

`isotope-data-processing`、`isotope-plot-delta`、`isotope-plot-epsilon` は変更していません。`isotope-statistical-processing` はLMを初期候補とするユーザー確認方式へ更新し、モデル適合・診断・emmeans比較を統合しました。新しい動的軸・季節別同位体Skillは、軸の決め方、入力role、描画helper、layer順などが異なる範囲です。既存Skillの単なる改名や置換ではありません。

## 統合した同位体統計Skill

次の旧入口は廃止し、[isotope-statistical-processing](.agents/skills/isotope-statistical-processing/SKILL.md) に統合しました。

- `amino-acid-isotope-direct-category-model-analysis`
- `multiresponse-isotope-mixed-model-analysis`
- `multiresponse-isotope-tukey-contrast-analysis`

[移行記録](.agents/skills/isotope-statistical-processing/references/migration.md) と [実行例](.agents/skills/isotope-statistical-processing/references/example.md) を参照してください。過去の出典照合結果は当時の仕様の記録であり、この統合後の実装検証とは区別します。

## 同梱内容

各Skillの `SKILL.md` は必要な参照資料への入口です。次のMD／JSONの3組を同梱し、該当しないモジュールは `out_of_scope` と明記しています。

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
| [amplicon-type-feature-abundance-summary](.agents/skills/amplicon-type-feature-abundance-summary/SKILL.md) | Summarize abundance by type and feature | 2 / 0 / 0 | 6 |
| [annotated-fungal-otu-assembly](.agents/skills/annotated-fungal-otu-assembly/SKILL.md) | Assemble counts with fungal annotations | 9 / 0 / 0 | 24 |
| [beta-binomial-mixed-count-model-analysis](.agents/skills/beta-binomial-mixed-count-model-analysis/SKILL.md) | Fit beta-binomial mixed counts and contrasts | 0 / 0 / 8 | 14 |
| [binomial-count-role-preparation](.agents/skills/binomial-count-role-preparation/SKILL.md) | Prepare binomial success and failure counts | 2 / 0 / 0 | 10 |
| [binomial-denominator-count-preparation](.agents/skills/binomial-denominator-count-preparation/SKILL.md) | Audit counts derived from a denominator | 4 / 0 / 0 | 10 |
| [binomial-zero-inflation-diagnostic-audit](.agents/skills/binomial-zero-inflation-diagnostic-audit/SKILL.md) | Audit zero inflation in a supplied model | 3 / 0 / 2 | 10 |
| [bray-group-permutation-analysis](.agents/skills/bray-group-permutation-analysis/SKILL.md) | Run declared Bray permutation-test branches | 0 / 0 / 6 | 9 |
| [camera-event-interval-outlier-filtering](.agents/skills/camera-event-interval-outlier-filtering/SKILL.md) | Remove interval-tail event candidates | 6 / 0 / 0 | 11 |
| [categorical-evidence-priority-aggregation](.agents/skills/categorical-evidence-priority-aggregation/SKILL.md) | Reduce evidence codes by explicit priority | 1 / 0 / 0 | 5 |
| [community-count-matrix-preparation](.agents/skills/community-count-matrix-preparation/SKILL.md) | Build aligned sample-by-feature counts | 6 / 0 / 0 | 8 |
| [community-feature-label-normalization](.agents/skills/community-feature-label-normalization/SKILL.md) | Normalize community feature labels | 4 / 0 / 0 | 10 |
| [community-gunifrac-distance-preparation](.agents/skills/community-gunifrac-distance-preparation/SKILL.md) | Align features and calculate UniFrac variants | 6 / 0 / 0 | 6 |
| [community-gunifrac-metadata-alignment](.agents/skills/community-gunifrac-metadata-alignment/SKILL.md) | Align a UniFrac distance with metadata | 6 / 0 / 0 | 7 |
| [community-log-abundance-heatmap-visualization](.agents/skills/community-log-abundance-heatmap-visualization/SKILL.md) | Draw a faceted log-abundance heatmap | 0 / 8 / 0 | 13 |
| [community-pcoa-embedding-preparation](.agents/skills/community-pcoa-embedding-preparation/SKILL.md) | Derive corrected PCoA scores and diagnostics | 12 / 0 / 0 | 8 |
| [community-presence-absence-preparation](.agents/skills/community-presence-absence-preparation/SKILL.md) | Convert feature counts to binary presence | 2 / 0 / 0 | 8 |
| [community-richness-extrema-audit](.agents/skills/community-richness-extrema-audit/SKILL.md) | Summarize observed richness extrema | 3 / 0 / 0 | 6 |
| [community-single-predictor-permanova-analysis](.agents/skills/community-single-predictor-permanova-analysis/SKILL.md) | Test separate Bray single-predictor effects | 0 / 0 / 2 | 8 |
| [community-stratified-group-permanova-analysis](.agents/skills/community-stratified-group-permanova-analysis/SKILL.md) | Test overall group effects with blocked permutations | 0 / 0 / 3 | 8 |
| [community-stratified-pairwise-permanova-analysis](.agents/skills/community-stratified-pairwise-permanova-analysis/SKILL.md) | Test pairwise groups with blocked permutations | 0 / 0 / 7 | 10 |
| [compositional-bray-distance-calculation](.agents/skills/compositional-bray-distance-calculation/SKILL.md) | Calculate Bray dissimilarity from composition | 1 / 0 / 0 | 8 |
| [compositional-clr-transformation](.agents/skills/compositional-clr-transformation/SKILL.md) | Apply an all-value pseudocount CLR transform | 6 / 0 / 0 | 5 |
| [compositional-simper-analysis](.agents/skills/compositional-simper-analysis/SKILL.md) | Compute SIMPER composition contributions | 0 / 0 / 2 | 8 |
| [count-response-reshape-preparation](.agents/skills/count-response-reshape-preparation/SKILL.md) | Reshape and parse integer response counts | 4 / 0 / 0 | 11 |
| [demultiplexed-length-total-summary](.agents/skills/demultiplexed-length-total-summary/SKILL.md) | Sum sequence lengths within each sample | 1 / 0 / 0 | 4 |
| [direct-category-comparison-preparation](.agents/skills/direct-category-comparison-preparation/SKILL.md) | Filter and collapse direct-comparison groups | 3 / 0 / 0 | 14 |
| [diversity-stratified-outgroup-sampling](.agents/skills/diversity-stratified-outgroup-sampling/SKILL.md) | Select diversity-stratified reference records | 11 / 0 / 0 | 12 |
| [dynamic-limit-isotope-delta-visualization](.agents/skills/dynamic-limit-isotope-delta-visualization/SKILL.md) | Draw dynamic-limit isotope delta values | 0 / 8 / 0 | 29 |
| [dynamic-limit-isotope-epsilon-visualization](.agents/skills/dynamic-limit-isotope-epsilon-visualization/SKILL.md) | Draw dynamic-limit isotope epsilon values | 0 / 10 / 0 | 29 |
| [embedding-coordinate-metadata-join](.agents/skills/embedding-coordinate-metadata-join/SKILL.md) | Join normalized embedding IDs to metadata | 5 / 0 / 0 | 9 |
| [event-interval-timeline-visualization](.agents/skills/event-interval-timeline-visualization/SKILL.md) | Draw prepared event intervals and time bands | 0 / 13 / 0 | 15 |
| [factorial-cell-tukey-contrast-analysis](.agents/skills/factorial-cell-tukey-contrast-analysis/SKILL.md) | Contrast all cells of a supplied factorial model | 0 / 0 / 6 | 11 |
| [fixed-effect-binomial-count-model-analysis](.agents/skills/fixed-effect-binomial-count-model-analysis/SKILL.md) | Fit binomial counts with explicit normal priors | 0 / 0 / 2 | 7 |
| [fungal-eligibility-filtering](.agents/skills/fungal-eligibility-filtering/SKILL.md) | Filter fungal identifications by authority | 3 / 0 / 0 | 10 |
| [gamma-log-fixed-effect-model-analysis](.agents/skills/gamma-log-fixed-effect-model-analysis/SKILL.md) | Fit a positive-response Gamma log model | 0 / 0 / 1 | 7 |
| [gamma-log-random-intercept-model-analysis](.agents/skills/gamma-log-random-intercept-model-analysis/SKILL.md) | Fit Gamma random intercepts and group contrasts | 0 / 0 / 8 | 14 |
| [grouped-binomial-trial-aggregation](.agents/skills/grouped-binomial-trial-aggregation/SKILL.md) | Aggregate binary trials into grouped counts | 2 / 0 / 0 | 8 |
| [grouped-rate-mean-sd-visualization](.agents/skills/grouped-rate-mean-sd-visualization/SKILL.md) | Draw grouped rates with mean and SD | 0 / 5 / 0 | 8 |
| [grouped-response-box-jitter-visualization](.agents/skills/grouped-response-box-jitter-visualization/SKILL.md) | Draw response boxplots with jittered points | 0 / 6 / 0 | 11 |
| [kingdom-abundance-summary](.agents/skills/kingdom-abundance-summary/SKILL.md) | Summarize abundance by unit and kingdom | 1 / 0 / 0 | 7 |
| [multiresponse-category-analysis-preparation](.agents/skills/multiresponse-category-analysis-preparation/SKILL.md) | Prepare category-coded response-wise tables | 11 / 0 / 0 | 16 |
| [multiresponse-category-model-preparation](.agents/skills/multiresponse-category-model-preparation/SKILL.md) | Prepare category-by-response input bundles | 11 / 0 / 0 | 15 |
| [multivariate-dispersion-analysis](.agents/skills/multivariate-dispersion-analysis/SKILL.md) | Test dispersion of a supplied distance | 0 / 0 / 2 | 8 |
| [nested-random-intercept-binomial-count-model-analysis](.agents/skills/nested-random-intercept-binomial-count-model-analysis/SKILL.md) | Fit two-intercept binomial counts and contrasts | 0 / 0 / 3 | 12 |
| [nmds-group-hull-visualization](.agents/skills/nmds-group-hull-visualization/SKILL.md) | Draw NMDS groups with hulls and labels | 0 / 14 / 0 | 37 |
| [occurrence-coordinate-point-preparation](.agents/skills/occurrence-coordinate-point-preparation/SKILL.md) | Prepare occurrence points from supplied tables | 4 / 0 / 0 | 10 |
| [penalized-binomial-mixed-model-sensitivity-analysis](.agents/skills/penalized-binomial-mixed-model-sensitivity-analysis/SKILL.md) | Fit a declared penalized binomial sensitivity model | 0 / 0 / 5 | 13 |
| [phylogeny-reference-record-preparation](.agents/skills/phylogeny-reference-record-preparation/SKILL.md) | Normalize supplied phylogeny references | 17 / 0 / 0 | 16 |
| [pipeline-count-total-comparison](.agents/skills/pipeline-count-total-comparison/SKILL.md) | Compare supplied pipeline count totals | 4 / 0 / 0 | 11 |
| [pipeline-structural-table-comparison](.agents/skills/pipeline-structural-table-comparison/SKILL.md) | Inspect structural differences between tables | 1 / 0 / 0 | 10 |
| [poisson-log-fixed-effect-model-analysis](.agents/skills/poisson-log-fixed-effect-model-analysis/SKILL.md) | Fit a fixed-effect Poisson log count model | 0 / 0 / 1 | 7 |
| [poisson-mixed-count-model-analysis](.agents/skills/poisson-mixed-count-model-analysis/SKILL.md) | Fit Poisson random intercepts and Tukey contrasts | 0 / 0 / 7 | 13 |
| [pre-experimental-isotope-subset-preparation](.agents/skills/pre-experimental-isotope-subset-preparation/SKILL.md) | Prepare a selected-time isotope subset | 6 / 0 / 0 | 11 |
| [prepared-backbone-rank-subsetting](.agents/skills/prepared-backbone-rank-subsetting/SKILL.md) | Subset a prepared taxonomy backbone by rank | 2 / 0 / 0 | 9 |
| [prepared-umap-coordinate-visualization](.agents/skills/prepared-umap-coordinate-visualization/SKILL.md) | Draw one prepared UMAP view | 0 / 4 / 0 | 9 |
| [random-intercept-binomial-count-model-analysis](.agents/skills/random-intercept-binomial-count-model-analysis/SKILL.md) | Fit binomial mixed counts with gated diagnostics | 0 / 0 / 10 | 17 |
| [rnaseq-pca-score-visualization](.agents/skills/rnaseq-pca-score-visualization/SKILL.md) | Draw supplied PCA scores and variance labels | 0 / 4 / 0 | 8 |
| [seasonal-isotope-delta-visualization](.agents/skills/seasonal-isotope-delta-visualization/SKILL.md) | Draw a selected-season isotope delta view | 0 / 9 / 0 | 28 |
| [seasonal-isotope-epsilon-visualization](.agents/skills/seasonal-isotope-epsilon-visualization/SKILL.md) | Draw a selected-season isotope epsilon view | 0 / 8 / 0 | 27 |
| [transition-scenario-sensitivity-heatmap](.agents/skills/transition-scenario-sensitivity-heatmap/SKILL.md) | Draw a prepared scenario probability heatmap | 0 / 7 / 0 | 13 |
| [two-group-welch-audit](.agents/skills/two-group-welch-audit/SKILL.md) | Audit a declared two-group Welch mean difference | 4 / 0 / 3 | 7 |
| [two-row-tagged-plot-composition](.agents/skills/two-row-tagged-plot-composition/SKILL.md) | Compose two prepared plots with semantic tags | 0 / 23 / 0 | 12 |
| [zero-inflated-binomial-mixed-model-analysis](.agents/skills/zero-inflated-binomial-mixed-model-analysis/SKILL.md) | Fit and diagnose a zero-inflated binomial model | 0 / 0 / 4 | 10 |

## 調査と未解決範囲

一次探索では147 Git repository rootから2371候補ファイルを列挙し、1771件に解析・ワークフローのシグナルがありました。生成物、外部依存、環境、test fixtureなどを区別しており、この数はSkill化した解析数ではありません。

初回調査時の出典台帳は457 block、177 source fileです。当時の採用94 blockを66 familyへまとめ、358 blockは採用経路・境界などが未解決、5 blockは非解析として除外しました。未解決blockを完成Skillとして配布していません。

静的なソース照合、独立したoperationによる仕様レビュー、null／質問／停止条件、原子的処理の対応、既存Skillとの用途重複を検査しました。途中で検出した既定値の誤記、前処理と統計の混在、同位体ラベルのgroup継承契約の欠落は修正しています。

元の解析、モデル、描画helper、図の再生成は実行していません。科学的妥当性、数値結果、入力データへの適合性、helperの実際の挙動、ラベル重なりやclipは未検証です。出典の採用経路が確定できない分岐も、勝手に選ばず質問として保持します。

- [調査台帳の概要](.collective/artifacts/accepted/analysis-script-inventory-summary-v2.md)
- [採用family台帳](.collective/artifacts/accepted/analysis-family-catalog-v12.tsv)
- [出典block台帳](.collective/artifacts/accepted/analysis-operation-provenance-v12.tsv)
- [v12独立検証](.collective/artifacts/accepted/analysis-family-catalog-v12-verification.md)
- [パッケージ受入結果](.collective/artifacts/accepted/atomic-analysis-acceptance-report.md)

## セットアップと検査

通常の個人Skillセットアップで、各正本からグローバル環境へリンクを作成します。既存の同名パスは退避する方式です。導入・復元は対象を確認してから行い、追加後は新しいCodex runで検出を確認してください。手順は [INSTALL.md](INSTALL.md#個人作成skillのリンク管理) を参照してください。

現行配布台帳 `scripts/atomic-analysis-active-index.json` に載る63パッケージをオフラインで検証できます。初回66件の受入台帳・manifestsは履歴として保持し、通常の検査やセットアップは現行台帳・正本を使用します。

```sh
python3 -B scripts/check-atomic-analysis-skills.py --root .
```

全Skill構造・導入スクリプト・lockを含む検査は `bash scripts/check-skills.sh` です。原子的解析Skillの検査では、内容hashと検証器の同一性を確認してから最小contract testだけを実行し、研究用解析helperを実行しません。導入もRや解析package、外部CLI、認証情報の設定を自動で追加しません。
