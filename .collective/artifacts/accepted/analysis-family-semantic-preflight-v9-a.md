# Analysis-family semantic preflight v9 — shard A

静的preflightを完了した。原解析コードの実行・import・変更、ネットワークアクセス、source repositoryへの書込みは行っていない。対象は `analysis-family-catalog-v9-candidate.tsv` のsorted order 01–21、計50 create-new operationである。

## 先に反映すべき結論

- `binomial-count-response-analysis` は非atomicである。PREP、無関係な2種類のVIZ、固定効果GLM、複数の異なるGLMM、zero-inflation、CLD、penalized sensitivityを最低6 familyへ分割すべきである。
- `community-ordination-and-permutation` も非atomicである。matrix preparation、PCoA、NMDS、PERMANOVA、ordination plotを分割すべきである。
- `compositional-multivariate-analysis` はCLR branchとraw-composition Bray branchを混同している。sourceではCLR出力がSTATに渡されていないため、現在のPREP→STAT handoffは偽である。
- `dynamic-limit-isotope-{delta,epsilon}-visualization` は既存の `isotope-plot-{delta,epsilon}` と強く重複する。新規skillではなく、dynamic-limit variantとして既存skillを拡張するか、差異を明示して別variantにする判断が必要である。
- `camera-time-series-normalization` のlocatorにはspecies、sex、absolute-path置換が混在する。timestamp処理だけを抽出しない限り再利用不可である。
- `community-richness-extrema-audit` と `community-visualization-data-preparation` の `ready` 判定は安全ではない。前者はNA方針、後者は未知code方針が未解決である。

以下、`EU=experimental_unit`、`RS=replicate_structure`、`BR=block_role`、`CF=comparison_family` とする。

## 01. amino-acid-isotope-category-model-analysis

Sources:

- `op-7f7e2fa3abec6272` — `~/Github/mycoheterotrophic_aminoacid_n_isotope/script/analysis.R:690-767`
- `op-f316c8af70a7d224` — `~/Github/mycoheterotrophic_aminoacid_n_isotope/script/analysis.R:194-214`

Disposition: blocked、contract correction required。

これは単一sequenceではなく2 variantである。

- multi-response variant: 除外対象を除く → response×target-categoryごとにデータを作る → `response ~ category` を構築 → `fit_model_by_formula`
- direct-comparison variant: 宣言した2群へ絞る・一方を統合label化 → `lm(response ~ group)` → Tukey → Cohen’s d

STAT contract:

- input: analysis-ready row table、continuous response roles、category role、unit/replicate roles
- output: response/category別model fit。direct variantのみcontrast、adjusted inference、effect size
- handoff: PREPは含めず、category ontologyと除外済みデータを受け取る

Normalized parameters:

- response-role list
- one-factor formula `response ~ category`
- direct variant `engine=lm`, `contrast=Tukey`, `effect_size=Cohen's d`
- project固有category名・除外labelは固定しない

Conflict:

- `fit_model_by_formula` の内部model、診断、contrastはlocatorから未確定
- 2 operationを連続stepとして扱うのは誤り

Exact author input:

- `independent_experimental_unit`
- `technical_replicate_policy`
- `category_roles_and_exclusions`
- `reference_group`
- `comparison_family`
- `multi_response_model_engine_and_diagnostics`

STAT design:

- EU: `null` ← independent unit未定
- RS: `null` ← technical replicate policy未定
- BR: `null` ← blockなしと断定不可
- CF: `null` ← direct Tukey以外のmulti-response comparison未定
- `blocked_by`: 上記4設計項目

## 02. amino-acid-isotope-mixed-model-analysis

Sources:

- `op-24a21d1cdf4dadeb` — `~/Github/case_study1_amino_acids_mh/scripts/delta_lmm.R:47-118`
- `op-c6f36fd1ecc8ef71` — `~/Github/case_study1_amino_acids_mh/scripts/delta_lmm.R:119-203`

Disposition: blocked、candidate parameters incomplete。

Canonical sequence:

1. comparison groupを順序付きfactor化
2. responseごとにnonmissing long dataを作る
3. group countsを保持
4. `glmmTMB(value ~ comparison_group + (1 | plot_id), family=gaussian)`
5. marginal means
6. seeded DHARMa residual simulation
7. conditional fixed effects、marginal means＋CI、Tukey pairwise contrastsを整形

STAT contract:

- input: prepared observations、multiple continuous response roles、comparison group、cluster role
- output: model objects、diagnostics、fixed effects、marginal means、pairwise contrasts、group/row counts
- PREP handoff: response columnsとgroup/cluster rolesが検証済みのtable

Normalized parameters:

- `engine=glmmTMB`
- `family=gaussian`
- `formula=value ~ comparison_group + (1 | cluster)`
- `diagnostic=DHARMa`
- reproducibility seed
- `model_component=conditional fixed effects`
- `contrast=Tukey`
- sourceのcategory名は固定しない

Defect:

- candidate provenanceはsourceに明記されたformula、Gaussian family、`plot_id` random interceptを落としている
- locatorはline 47からmid-pipelineで始まり、入力構築定義が自己完結していない

Exact author input:

- `independent_experimental_unit`
- `cluster_role`
- `technical_replicate_policy`
- `response_roles`
- `reference_group`
- `comparison_family`
- `dharma_seed`

STAT design:

- EU: `null`
- RS: computationally `observations nested in cluster`; scientific replicate interpretationは `null`
- BR: computationally `random intercept for cluster`; blockとしての意味は `null`
- CF: per-response Tukey pairwise comparison of declared group levels; semantic reference/group setは `null`
- `blocked_by`: EU、replicate policy、cluster interpretation、reference/comparison family

## 03. amplicon-abundance-summary

Source:

- `op-6d77900685052a7e` — `~/Github/ampliconseq_temprate/temprate.qmd:170-175`

Disposition: review_required、authorable after correction。

Canonical sequence:

1. type×featureでabundanceをsum
2. 集約後にexcluded typeを除く

PREP contract:

- input: long sequence-count table、record type、feature identifier、numeric abundance
- output: type×feature aggregated abundance table
- downstream handoff: community-table等へ渡せる集約table

Normalized parameters:

- `group_roles=[record_type, feature_id]`
- `aggregation=sum(abundance)`
- `filter_stage=after_aggregation`
- source default excluded code `non_chimeras`

Important findings:

- 「before or after aggregation」は未解決ではなく、sourceは明確にafter
- 真の未解決事項は、`non_chimeras` を除く科学的意味とtype-code mapping。命名上、逆filterの可能性も確認が必要
- `sum` のNA policy未指定

Exact author input:

- `record_type_codebook`
- `excluded_type_semantics`
- `abundance_na_policy`
- `duplicate_record_policy`

STAT fields: not applicable。

## 04. amplicon-demultiplexed-length-summary

Source:

- `op-c6e235a9cafb6b8b` — `~/Github/siz008/script/01_check_claident_params.R:99-101`

Disposition: near-readyだがNA/input role確認が必要。

Canonical sequence: sample keyでgroup → per-record length totalをsum → sample total fieldを返す。

PREP contract:

- input: demultiplexed records/chunks、sample key、length-total field
- output: one row per sample with summed demultiplexed length
- handoff: sample-level QC summary

Normalized parameters:

- `aggregation=sum(length_total)`
- `group_role=sample_id`
- output role `demultiplexed_sequence_length_total`

Exact author input:

- `sample_key_role`
- `length_field_semantics`
- `missing_length_policy`

Current `ready` は、入力field mappingをmanifest contractで必須にする場合のみ妥当。STAT fields: not applicable。

## 05. beta-binomial-count-response-analysis

Sources:

- `op-a5d42891b4b7d02c` — `~/Github/suetsugulab_bait2026/0224_habenaria/analysis.qmd:270-324`
- `op-609f5b0f7db8006b` — `~/Github/suetsugulab_bait2026/0224_habenaria/analysis.qmd:306-324`

Disposition: blocked。後者は前者末尾の重複subsetなので、stepを重複させない。

Canonical sequence:

1. percentage-like valueを100 trials中のsuccess countと仮定し、failure=`100-success`
2. approximate integer check
3. beta-binomial mixed model
4. overdispersion check＋DHARMa diagnostic
5. treatment Tukey
6. adjusted p-valuesからCLD、threshold 0.05

STAT contract:

- input: success countまたは比率、known denominator、treatment、cluster/unit role
- output: count-role audit、fit、diagnostics、contrasts、CLD
- PREP handoff: integer success/failure count table。percentageを無条件にcount扱いしない

Normalized parameters:

- source assumption `denominator=100`
- `engine=glmmTMB`
- `family=betabinomial`
- `formula=cbind(success,failure) ~ treatment + (1|cluster)`
- `contrast=Tukey`
- `alpha=0.05`

Exact author input:

- `denominator_origin_and_validity`
- `noninteger_count_policy`
- `independent_experimental_unit`
- `cluster_role`
- `zero_and_boundary_count_policy`
- `treatment_reference_and_order`
- `comparison_family`
- `multiplicity_scope`

STAT design:

- EU: `null`
- RS: computationally rows clustered by declared individual role; interpretation `null`
- BR: random intercept for cluster role
- CF: treatment Tukey all-pairs within this beta-binomial branch
- `blocked_by`: denominator validity、EU/cluster、comparison scope、zero/boundary policy

## 06. binomial-count-response-analysis

Sources:

- `op-14059dccd7ee84b7` — `~/Github/ecology_of_sambuscus/script/fruit_rate.R:152-187`
- `op-216e7004f8442058` — `~/Github/dasineura_pollination_of_smilax_insularis/scripts/03_bioassay.R:22-28`
- `op-423797d6763483a8` — `~/Github/suetsugulab_bait2026/0224_habenaria/analysis.qmd:156-167`
- `op-74429f4e0b8e2333` — `~/Github/dasineura_pollination_of_smilax_insularis/scripts/02_breeding_system.R:70-94`
- `op-a7984e7503e65285` — `~/Github/kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:194-196`
- `op-d59f650506f7afe7` — `~/Github/kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:162-191`
- `op-d67ab74ee9a9b868` — `~/Github/pollination_of_Heterosmilax_japonica/results/fruit_and_seed_set.qmd:121-143`
- `op-ed283dd4ce93c522` — `~/Github/suetsugulab_bait2026/0224_habenaria/analysis.qmd:187-199`
- `op-f9dc4c0095ee5640` — `~/Github/kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:146-160`
- `op-fc9c5a9a0c2bf935` — `~/Github/dasineura_pollination_of_smilax_insularis/scripts/02_breeding_system.R:97-118`
- `opv3-c4372839e3663006` — `~/Github/pollination_of_Heterosmilax_japonica/results/fruit_and_seed_set.qmd:164-191`

Disposition: reject as one family。以下へ分割推奨。

1. `pooled-binomial-trial-summary` PREP — `op-216e7004f8442058`
2. `binomial-response-boxplot` VIZ — `op-14059dccd7ee84b7`
3. `binomial-response-mean-sd-visualization` VIZ — `op-74429f4e0b8e2333`
4. `fixed-effect-binomial-count-model` STAT — `op-423797d6763483a8`＋対応contrast/CLD
5. `binomial-mixed-count-model` STAT — `op-fc9c5a9a0c2bf935`/`op-d67ab74ee9a9b868` duplicate implementation、`op-f9dc4c0095ee5640`は別random-structure variant
6. `zero-inflated-binomial-sensitivity` STAT — `op-d59f650506f7afe7`
7. `penalized-binomial-mixed-sensitivity` STAT — `opv3-c4372839e3663006`
8. CLD-only operationは、入力contrastのprovenanceが結べるmodel familyへ統合

Source-confirmed variants:

- fixed GLM: `glmmTMB`, no random effect, explicit weak normal priors
- plant-cluster GLMM: `success/failure ~ treatment + (1|plant_cluster)`, `glmmTMB`, Tukey, overdispersion、CLD
- nested location GLMM: `glmer`, `(1|site)+(1|site_tree)`
- zero-inflated branch: `glmmTMB`, `(1|site)`, `ziformula=~1`
- penalized branch: `bglmer`, prior argument not explicitly supplied
- CLD threshold `0.05`
- VIZ grammarsはbox+jitterとquasirandom+mean±SDで非互換

High-impact conflict:

- zero-inflated branchはzero-inflationを追加するだけでなく、base branchの`site_tree` random effectを落としている。純粋なzero-inflation sensitivity comparisonではない
- family-level PREP→VIZ/STAT handoffを一意に定義できない
- numerator/denominator、unit、random structureがsourceごとに異なる

Family-level STAT designは全て `null`。個別variantでは:

- EU: `null`
- RS: variant-dependent
- BR: none / plant cluster / site+tree / site only
- CF: treatment Tukey or precomputed adjusted contrasts
- `blocked_by`: atomic split、numerator、denominator、EU、random/block structure、comparison family、overdispersion policy、penalty/prior configuration

## 07. bioinformatics-pipeline-output-comparison

Sources:

- `opv4-6b716750d3905340` — `~/Github/compare_claident_results/analysis.R:24`
- `opv5-7c1a6d9df258c393` — `~/Github/compare_claident_results/analysis.R:36-38`

Disposition: review_required。2つの独立QC probeであり、厳密なsequenceではない。

PREP contract:

- input A: 同じstageを表す2つのconverted record tables
- input B: 同じstageを表す2つのdenoised count tables＋sample key
- output: complete structural/value diff、各branchのmatrix total、concordance audit
- exclude: conversion、file reading、pipeline execution

Normalized parameters:

- full deterministic object comparison
- count table → matrix using sample key
- total aggregation per branch

Exact author input:

- `comparable_pipeline_stage_definition`
- `matching_key`
- `row_and_column_order_semantics`
- `count_denominator`
- `allowed_numeric_tolerance`
- `schema_difference_policy`

STAT fields: not applicable。

## 08. camera-event-interval-outlier-filtering

Sources:

- `op-502fed2d7abbc31e` — `~/Github/pollination_of_Smilax_nervomarginata/scripts/analysis.R:271-284`
- `opv5-b7820abddd9010ff` — `~/Github/pollination_of_Smilax_nervomarginata/scripts/analysis.R:286-290`

Disposition: review_required。anti-join keyを明示すればauthorable。

Canonical sequence:

1. 各nested interval-groupから末尾1 rowを候補化
2. acquisition group内の最大interval-group候補を除外
3. 候補をunnest
4. 元観測からexact-key anti-join

PREP contract:

- input: acquisition-group role、ordered interval-group role、nested event records、stable row identity
- output: identified outlier audit table＋cleaned event table
- handoff: normalized event table

Normalized parameters:

- `within_interval_selection=last row`
- `exclude_final_interval_group=true`
- `removal=anti_join`

Risk:

- sourceの`anti_join()`は`by`未指定で全共通列を暗黙keyにする。schema変化で削除対象が変わるため再利用skillでは禁止すべき

Exact author input:

- `interval_group_construction`
- `within_group_order`
- `final_group_exclusion_rationale`
- `stable_row_identity_keys`
- `duplicate_key_policy`

STAT fields: not applicable。

## 09. camera-time-series-normalization

Source:

- `op-8fb79ac09b967568` — `~/Github/pollination_of_Smilax_nervomarginata/scripts/analysis.R:52-79`

Disposition: candidate contract correction required。

安全に抽出できるcanonical step:

1. source timestamp roleをcanonical nameへmap
2. datetime parse
3. declared timezoneでwall-clockをreinterpret
4. year/month/day/date/hour/minute/second/timezoneをderive
5. 元datetimeを保持するか除くかを明示

PREP contract:

- input: raw timestamp、source timezone semantics
- output: timezone-qualified timestampまたはderived component table
- handoff: interval/event constructionへ渡す

Normalized parameters:

- operationは `force_tz` であり、instant変換の`with_tz`ではない
- components: year, month, day, date, hour, minute, second, timezone

Defects:

- bound内のspecies literal、sex inference、absolute path removalは全て除外必須
- candidateの`group_key=directory`はこのtimestamp操作の本質ではない
- locator内ではnestしておらず、最終行で`date_time`をdropするため「before nesting」はsource外の主張

Exact author input:

- `timestamp_source_role`
- `input_timezone_status`
- `target_timezone`
- `force_tz_vs_with_tz_semantics`
- `component_roles`
- `retain_canonical_datetime`

STAT fields: not applicable。

## 10. community-distance-environment-association

Source:

- `op-0c02d8cc3389a107` — `~/Github/biogeography_monotropastrum3/scripts/14_rus_dbrda_latlon_analysis.R:190-227`

Disposition: blocked。現在のcontract「distance based rda」はgenericすぎる。

Canonical sequence:

1. sample×feature matrixとphylogenetic treeからgeneralized UniFrac
2. metadata key順にdistanceを整列
3. distance objectをmodel formula environmentへbind
4. dbRDA fit
5. seeded overall permutation test
6. same seedでterm-wise permutation test

STAT contract:

- input: community/network matrix、phylogenetic tree、aligned metadata、dbRDA formula、seed、permutation count
- output: distance object、dbRDA fit、overall test、term tests
- PREP handoff: sample identityがmatrix/tree/metadataで検証済み
- VIZは含めない

Normalized parameters:

- generalized UniFrac `alpha=0.5`
- engine `dbrda`
- permutation modes `overall`, `by=terms`
- seed and permutation count are externally supplied

Exact author input:

- `independent_experimental_unit`
- `sample_alignment_key`
- `distance_metric_and_alpha`
- `model_formula`
- `conditioning_variables`
- `permutation_count`
- `permutation_strata`
- `comparison_family`

STAT design:

- EU: computational keyはmetadata individual role、独立性は `null`
- RS: `null`
- BR: `null`; locatorにstrataなし
- CF: overall model＋term-wise tests、具体formulaは `null`
- `blocked_by`: EU、formula/conditioning、distance applicability、permutation design

## 11. community-feature-label-normalization

Sources:

- `opv5-38d0d2f8637208dd` — `~/Github/temporal_turnover_of_sceptridium/script/01_preprocess_data.R:63-66`
- `opv5-d94cafa8f0556f4d` — `~/Github/temporal_turnover_of_sceptridium/script/01_preprocess_data.R:68-70`

Disposition: review_required、coherent。

Canonical sequence:

1. raw query identifiersをnormalize
2. feature-id patternをextract
3. normalized id → display label mappingを構築
4. feature columnsへmappingを適用
5. unmapped/collision auditを返す

PREP contract:

- input: identifier-label table、feature-column table
- output: renamed table＋mapping audit
- handoff: VIZ/analysis-ready labels

Normalized parameters:

- hyphen→underscore normalization
- source pattern equivalent to `feature_prefix + digits`
- feature-column selector by declared prefix

Exact author input:

- `identifier_normalization_rule`
- `feature_id_pattern`
- `feature_column_selector`
- `mapping_uniqueness`
- `duplicate_source_id_policy`
- `duplicate_target_label_policy`
- `unmapped_feature_policy`
- `literal_vs_regex_replacement`

STAT fields: not applicable。

## 12. community-heatmap-visualization

Source:

- `op-fa6e1174fcc56e49` — `~/Github/temporal_turnover_of_sceptridium/script/02_fungal_community.R:173-198`

Disposition: review_required。

Canonical sequence:

1. optional facet-label abbreviation
2. natural-log transform of abundance
3. feature×stage tiles
4. row/column facets with free scales/space
5. rotate feature labels
6. fixed coordinates

VIZ contract:

- input: long table with feature、ordered stage、nonnegative abundance、row/column facet roles
- output: faceted heatmap object
- PREP handoff: aggregation grainとorderingが検証済み
- exclude: source-specific taxon abbreviations/caption

Normalized parameters:

- `fill=ln(abundance)`
- `geom=tile`
- `facet_grid`, free scales/space
- fixed coordinate
- x-label rotation 90°

Risk:

- zero produces `-Inf`; negative/NA policyも未定
- source-specific abbreviationは再利用contractへ固定不可

Exact author input:

- `feature_order`
- `stage_order`
- `zero_nonpositive_policy`
- `missing_value_policy`
- `abundance_denominator_and_grain`
- `facet_roles_and_order`
- `label_abbreviation_policy`

STAT fields: not applicable。

## 13. community-ordination-and-permutation

Sources:

- `op-04c391e6d9a181ce-a` — `~/Github/japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:583-589`
- `op-04c391e6d9a181ce-b` — `~/Github/japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:597-608`
- `op-2152d9b8fd3f3d20` — `~/Github/mycorrhizal_association_sceptridium/scripts/community_analysis_helpers.R:1980-2098`
- `op-647e87db3cfc63b2` — `~/Github/temporal_turnover_of_sceptridium/script/02_fungal_community.R:594-602`
- `op-9b06a0e8a5dfd0ca` — `~/Github/mycorrhizal_association_sciaphila/scripts/06_diversity_ordination.R:1354-1416`
- `op-b28ba1f5544a101b` — `~/Github/japanese_arisaema/scripts/create_nmds_leader_lines_figure.R:229-331`
- `opv3-712a1527795da6d6` — `~/Github/japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:838-893`
- `opv3-85a0205415605dd8` — `~/Github/japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:703-820`
- `opv3-d8c9047949cd7312` — `~/Github/japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:613-684`

Disposition: reject as one family。推奨分割:

1. `community-count-matrix-preparation` PREP
2. `community-pcoa-eigenvalue-analysis` STAT
3. `community-bray-nmds-analysis` STAT
4. `community-permanova-analysis` STAT、design variantを明示
5. `community-ordination-visualization` VIZ

Normalized atom contracts:

- Matrix PREP: long counts → sample×taxon matrix、missing=0、metadata分離、zero-sum feature drop、sample key
- PCoA: declared distancesごとにcorrection付きcoordinates、uncorrected/corrected eigenvalue diagnostics。source uses corrected `vectors.cor`
- NMDS: Bray、k=2、autotransform=false、seed=1、minimum 3 rows/2 cols、trymax parameter、stress/warnings
- PERMANOVA variants:
  - two separate 9999-permutation one-predictor tests、strataなし
  - plant-clade overall＋pairwise、within-site strata、9999、BH within distance
  - marginal `plant_taxon + study_year`、Bray、site strata、seed=1、source guards
- VIZ: NMDS points、group hulls、direct labels、site color/group shape。leader-line有無の2 variants

Conflict:

- PCoA、NMDS、PERMANOVA、plotは同一atomic methodではない
- 3 PERMANOVAはEU、formula、strata、multiplicity scopeが異なる
- PCoA outputとNMDS plotのhandoffを結ぶのは誤り
- catalogの単一question setでは各designを表せない

STAT design per variant:

- PCoA: EU `null`; RS `null`; BR not applicable computationally; CF not applicable
- simple PERMANOVA: EU `null`; BR `null/no strata shown`; CF each predictor separately
- within-site pairwise: EU computationally individual、independence要確認; BR site permutation strata; CF plant-group all-pairs within distance; BH scope known
- marginal PERMANOVA: EU sample_unit key、独立性要確認; BR site strata; CF marginal taxon and time terms
- NMDS: inferential CF not applicable、EU/sample grain must still be declared

`blocked_by`: split、sample unit、transformation、distance、strata、comparison family、seed/trymax、environmental roles。

## 14. community-presence-absence-preparation

Source:

- `op-59f4afb4c9e35d5b` — `~/Github/temporal_turnover_of_sceptridium/script/01_preprocess_data.R:48-56`

Disposition: review_required、coherent。

Canonical sequence: feature columnsをlong化 → count > 0を1、それ以外を0。

PREP contract:

- input: wide community count table、unit metadata、feature selector
- output: long unit×feature binary table
- handoff: richness/occupancy analyses

Normalized parameters:

- `presence_rule=count > 0`
- reshape wide→long

Exact author input:

- `experimental_unit_key`
- `feature_column_selector`
- `count_semantics`
- `zero_and_negative_policy`
- `missing_count_policy`
- `duplicate_unit_feature_policy`
- `presence_absence_branch_applicability`

STAT fields: not applicable。

## 15. community-richness-extrema-audit

Source:

- `opv5-ca73ca6d914ba4a1` — `~/Github/temporal_turnover_of_sceptridium/script/01_preprocess_data.R:58-59`

Disposition: current `ready` is unsafe。

Canonical sequence:

1. unitごとにbinary presenceをsum
2. 一度だけunit-richness tableを作る
3. minimum/maximumを返す

PREP contract:

- input: long unit×feature nonmissing binary table
- output: unit-level observed richness＋global min/max
- handoff: QC auditのみ。inferential diversity metricと混同しない

Normalized parameters:

- `aggregation=sum(presence)`
- `summaries=[min,max]`

Risk:

- sourceは`sum`, `min`, `max`に`na.rm`なし
- current operationは同じaggregationを二度計算
- unit role、empty table behaviorが未指定

Exact author input:

- `unit_key_role`
- `presence_value_role`
- `binary_value_validation`
- `missing_value_policy`
- `empty_input_policy`

STAT fields: not applicable。

## 16. community-visualization-data-preparation

Source:

- `op-4945ee91687f81e8` — `~/Github/vtx_from_amf/scripts/visualize_long_table.py:167-176`

Disposition: rename＋review required。現名称はgenericすぎ、`categorical-evidence-code-priority-aggregation` が実態に近い。

Canonical sequence: observed code setから固定precedenceで最初のcodeを選択 → empty fallback。

PREP contract:

- input: one cell/groupのobserved categorical code set
- output: one aggregate evidence code
- handoff: categorical visualization table

Normalized parameters:

- precedence `D > ? > 1 > M`
- empty fallback `1`

High-impact risk:

- empty setだけでなく、未知codeのみのnonempty setも暗黙に`1`へ落ちる
- code意味を知らずに`ready`とするのは不可

Exact author input:

- `code_dictionary`
- `precedence_semantics`
- `empty_set_fallback`
- `unknown_code_policy`
- `mixed_known_unknown_policy`

STAT fields: not applicable。

## 17. compositional-multivariate-analysis

Sources:

- `op-065c04bc9aac7fc4` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:267-273`
- `op-f7fa834f03872568` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:267-273` の完全重複
- `op-ec94ee68b286f0f5` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:555`
- `op-d9b8d568df08e96b` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:557-585`
- `op-c67c6e3daea67ef6` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:584-585` のsubset重複
- `op-c116e953156b7eb7` — `~/Github/fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:619-621`

Disposition: reject as one family。最低3分割:

1. `compositional-clr-transformation` PREP
2. `bray-permutation-and-dispersion-analysis` STAT
3. `simper-contribution-analysis` STAT

CLR canonical step:

- matrix化 → dataset-global minimum positive / 2をpseudocount → 全要素へ加算 → log → row meanを引く
- 説明の「zero replacement」は不正確。zeroだけを置換せず全値へ加算する
- all-zero/no-positive、negative、NAで破綻し得る

Bray STAT canonical step:

- raw `fa_data`からBray distance
- global PERMANOVA
- pairwise permutation MANOVA/Adonis、Bonferroni/FDR variants
- betadisper＋ANOVA

SIMPER canonical step:

- raw `fa_data`とgroup、999 permutations

Critical conflict:

- source STATは`clr_matrix`ではなくraw `fa_data`を使う。CLR→Brayというhandoffを作ってはならない
- duplicate operationはstepとして重ねない
- pairwise enginesとmultiplicity methodsはalternative implementations

Normalized parameters:

- CLR: pseudocount=half global minimum positive、natural log
- Bray/PERMANOVA: method=Bray、9999 permutations、seed 123
- pairwise adjustments FDR/Bonferroni
- dispersion betadisper ANOVA
- SIMPER 999 permutations、seed 123

Exact author input:

- CLR: `composition_validation`, `zero_replacement_applicability`, `nonpositive_policy`, `all_zero_row_policy`
- STAT: `independent_experimental_unit`, `grouping_role`, `distance_geometry`, `permutation_strata`, `comparison_family`, `multiplicity_policy`
- SIMPER: `comparison_scope_and_interpretation`

STAT design:

- EU: `null`
- RS: `null`
- BR: `null`; strataなしと見えるがdesign上確認必須
- CF: global group test＋pairwise group comparisons; semantic group setは `null`
- `blocked_by`: split、EU、distance/transform branch、strata、CF、multiplicity

## 18. diversity-stratified-outgroup-sampling

Source:

- `op-9115e5f21bb646d3` — `~/Github/amf_reference_phylogeny/scripts/prepare_base_tree_inputs.py:251-350`

Disposition: review_required、source detailをcandidate parametersへ追加すべき。

Canonical sequence:

1. taxonomy pathをparse
2. declared outgroup clade/class eligibility
3. classified genusとlength rangeでfilter
4. class→genusでgroup
5. genus内をclassified species優先、taxonomy、target length距離、identifierでstable sort
6. genus round-robinでclass quotaまで選択
7. selected records＋全candidate audit table

PREP contract:

- input: sequence records、taxonomy-bearing headers、unique IDs、declared eligible clade/classes
- output: deterministic selected sequence list＋selection audit
- exclude: download、alignment、tree inference

Normalized parameters:

- provenance default length range `[1500,8000]`
- provenance default quota `8/class`
- source literal target length `4200`
- sampling `genus round-robin`
- unclassified genus excluded、unique species first
- taxonomy/order/family/species/length/ID tie-break order

Exact author input:

- `taxonomy_header_schema`
- `eligible_outgroup_clade`
- `eligible_strata`
- `minimum_and_maximum_length`
- `per_stratum_quota`
- `target_length`
- `unclassified_taxon_policy`
- `identifier_uniqueness`
- `insufficient_candidates_policy`
- `source_fixed_limits_applicability`

Sourceの特定clade/classを普遍的規則として固定しない。STAT fields: not applicable。

## 19. dynamic-limit-isotope-delta-visualization

Source:

- `op-67d18197119279bb` — `~/Github/isotope20250227/script/analysis.R:375-427`

Disposition: existing-skill overlap。`isotope-plot-delta` のdynamic-limit variant候補。

Canonical sequence:

1. group label counts
2. singletonとmulti-observation groupsを分離
3. multi groupsへ2D error bars＋mean points
4. singletonはraw point
5. prepared label positionsからdirect labels
6. data-derived limits/aspect helper

VIZ contract:

- input: prepared point-level δx/δy、group label、prepared label coordinates
- output: unsaved ggplot
- exclude: isotope calculation、group aggregation、label-position calculation、saving

Normalized parameters:

- singleton threshold `n==1`
- errorbar tip 2、linewidth 0.6
- point size 3.7
- label size 18 pt、nudges 0.5/0.5
- dynamic limit helper ratio 0.65

Unresolved:

- `geom_errorbarb`, `stat_mean_point`, `fix_limit`, axis-label helperのcontractはlocator外
- existing skillはfixed limits、ratio 0.6。candidateはdynamic limit、0.65で非同一
- 既存skillへvariant追加するなら、fixed/dynamicを明示選択し、黙って置換しない

Exact author input:

- `x_and_y_roles`
- `group_role`
- `error_summary_definition`
- `label_position_contract`
- `dynamic_limit_policy`
- `fixed_vs_dynamic_variant`
- `annotation_overlap_policy`

STAT fields: not applicable。

## 20. dynamic-limit-isotope-epsilon-visualization

Source:

- `op-4091823d5aa1d5d5` — `~/Github/isotope20250227/script/analysis.R:440-542`

Disposition: existing-skill overlap。`isotope-plot-epsilon` のdynamic-limit variant候補。

Canonical sequence:

1. singleton labelsを検出
2. reference roleとtarget roleを分ける
3. referenceへ2D error boxes
4. non-singleton targetへerror bars＋mean points
5. singletonはraw points
6. prepared label positionsからreference以外を直接label
7. shared plot metadata＋dynamic limit

VIZ contract:

- input: prepared εx/εy、label、semantic type `{target,reference}`、label positions
- output: unsaved ggplot
- exclude: epsilon calculation、reference normalization、group summaries、saving

Normalized parameters:

- singleton `n==1`
- reference color `#028760`
- target errorbar tip 2、linewidth 0.6
- mean point white fill、size 3.7、stroke 1
- labels 18 pt、nudge 0.5/0.5
- dynamic ratio 0.65

Conflicts/unresolved:

- excluded direct-label literalはproject-specificなのでsemantic `reference_label_excluded` に置換
- helper contractsと`plot_meta` layersはlocator外
- existing skillはfixed limits、ratio 0.6、zero lines明示。candidate source blockだけではzero linesを確認不能
- fixed/dynamic variantを統合する場合は差異を保持

Exact author input:

- `epsilon_axis_roles`
- `target_and_reference_roles`
- `reference_summary_box_definition`
- `target_error_summary_definition`
- `label_position_contract`
- `dynamic_limit_policy`
- `fixed_vs_dynamic_variant`
- `annotation_policy`

STAT fields: not applicable。

## 21. event-timeline-visualization

Source:

- `op-c73c163b341e43de` — `~/Github/suetsugulab_bait2026/0517_smilax/plot_strata1_insect_timeline.R:34-108`

Disposition: review_required、coherent after generalization。

Canonical sequence:

1. contextual time-band rectangles
2. multi-observation eventsのみstart→end segment
3. all eventsにstart point、countをsize、event classをfill
4. acquisition/group roleでvertical facets
5. datetime scale、count scales、legends、theme

VIZ contract:

- input events: start、end、category、event count、event class、facet group
- input context: band start/end
- output: faceted unsaved timeline plot
- exclude: event construction、night calculation、project title/subtitle、saving

Normalized parameters:

- segment predicate `event_count > 1`
- facet one column、free scales
- datetime break source default 4 hours
- point/line size encode event count
- source size breaks `[1,2,5,10,20]`
- contextual full-y bands

Exact author input:

- `time_origin_and_timezone`
- `start_end_interval_semantics`
- `event_grouping_roles`
- `event_count_semantics`
- `single_vs_consecutive_classification`
- `context_band_definition`
- `facet_role_and_order`
- `datetime_break_policy`
- `annotation_and_legend_grammar`

STAT fields: not applicable。

## Overall disposition

- 小修正後にauthorable: 03, 04, 05, 07, 08, 11, 12, 14, 18, 21
- blocked contractとしてauthorable: 01, 02, 10
- 再分割必須: 06, 13, 17
- readiness修正必須: 09, 15, 16
- 既存skillとのreuse/extend判定が必要: 19, 20
- 現状のままmanifest authoringへ進めてよいfamily: なし
