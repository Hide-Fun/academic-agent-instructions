# Analysis family semantic preflight v9 — shard B

## Scope and method

`analysis-family-catalog-v9-candidate.tsv` を `canonical_family` でsortした22–41番目の候補について、対応する全 `create_new` provenance source blockを静的に照合した。source repositoryは読み取り専用とし、元解析、model、plot、pipeline、download、network処理は実行していない。

結論として、22–41の20候補をそのままmanifest化するのは危険である。

- 分割・統合が必要: 22/23、35/39、38
- source contractが未解決: 25、28、30、40、41
- blocked仕様として作成可能: 24、26、27、33、34
- 修正後にreview仕様として作成可能: 29、31、32、36、37
- 27は既存 `isotope-statistical-processing` のreuse候補
- 38は既存delta/epsilon Skillとのreuse/extend再判定が必要

## 22. fungal-community-composition

証拠:

- `op-bb1d0f141fba24d1` — `biogeo_monotropoideae/script/preprocess_data.R:48-58`
- `op-f07bd093696b538d` — `seed_baiting_caphylla/scripts/02_preprocess.R:43-55`
- `op-feb0b8770e3791c9` — 同 `:473-484`
- `opv5-784d546480ce25db` — `biogeo_monotropoideae/script/preprocess_data.R:66-69`

一つのfamilyではない。少なくとも次の4 intentである。

1. individual単位で数値列を合算し、OTU long形式化、0除外、sequence・taxonomy・guild・metadataを結合
2. fungiをfamily authorityまたは追加order集合で選別
3. community matrixとtree tipを共通OTUへ揃え、最低2 OTUを確認し、GUniFrac `alpha=[0,1]`
4. individual×kingdomでsequence countを合算

PREP契約はそれぞれ `count/sample tables → annotated individual×OTU table`、`taxonomy+authority → eligible taxa`、`community matrix+rooted tree → distance matrices`、`annotated counts → individual×kingdom summary`。A→Dは接続できるが、B/Cを同じcallable intentへまとめる根拠はない。VIZ/STATは非該当。

family固有のwhat/whenを定める場合、1は「count ingestion後にannotated nonzero individual×OTU long tableを作るとき」、2は「authority-backed fungal eligibilityを適用するとき」、3は「既に用意されたcommunity matrixとphylogenyからphylogenetic beta-distanceを作るとき」、4は「individual-level kingdom compositionを要約するとき」とする。taxonomy screening、distance calculation、count assemblyを単一のcatch-all triggerへまとめない。

source-confirmed normalized parametersは `aggregation=sum`、`zero_policy=exclude`、`target_kingdom=Fungi`、`GUniFrac alpha=[0,1]`、`minimum_shared_otus=2`。追加order実値はproject固有選別なので固定せず設定値とする。

implementation variantsとして扱うべきものではなく、4つの非互換なcanonical operation sequenceである。さらにmetadata assembly部分はfamily 23と重複する。

AUTHOR_INPUT_NEEDED:

- join keyと各join relationship
- 合算対象のcount列
- taxonomy/guild欠測方針
- family authorityと追加order集合
- OTU-tip正規化・衝突方針
- treeのroot/branch-length要件
- 必要なUniFrac variant
- denominatorとunassigned kingdom方針
- 各出力の一意key

判定: `unresolved_cluster`。分割必須。

## 23. fungal-community-metadata-assembly

証拠:

- `op-619ed4bd0e5d9f62` — `biogeo_monotropoideae/script/preprocess_data.R:47-58`

22の`op-bb1d0f141fba24d1`と実質同一ブロックである。canonical sequenceは、sample/count結合→individual集約→OTU long化→0除外→sequence・identification・guild・individual metadata join→ID表記正規化。

PREP入力はcount/sample/sequence/taxonomy/guild/individual metadata、出力はannotated nonzero individual×OTU table。VIZ/STATは非該当。triggerは「count ingestion後に個体別annotated community long tableが必要なとき」とし、taxonomy eligibility、distance calculation、plotには使わない。

source-confirmed parametersは `group_role=individual`、`numeric_aggregation=sum`、`zero_count_policy=exclude`、4種のjoin role。実際のjoin key/relationshipはsourceで明示されていない。

AUTHOR_INPUT_NEEDED:

- join keyと各join relationship
- count列の範囲
- 欠測annotation方針
- output unique key
- denominatorとunassigned category方針

判定: family 22側の同じ処理と重複。独立Skillとして作成せず統合する。

## 24. gamma-response-model-analysis

証拠:

- `op-08ab9af3044d7243` — `suetsugulab2025/20250908_bioassay/analysis.qmd:133-134`
- `op-380c005c13bbb86d` — `dasineura_pollination_of_smilax_insularis/scripts/01_pollinator_behavior.R:43-47`
- `op-5090e66191b79d19` — 同 `scripts/03_bioassay.R:58-62`
- `op-e564d72de60975ac` — `suetsugulab_bait2026/0224_habenaria/analysis.qmd:229-267`
- `op-e962b2f3b2f1bfb3` — 同 `:247-265`

canonical sequence:

1. 正値連続responseとdesign rolesを検査
2. 明示選択したGLMまたはrandom-intercept GLMMへGamma log-linkを適合
3. GLMM branchでoverdispersion/DHARMa診断
4. groupのTukey contrasts
5. 必要なbranchだけalpha=0.05でCLD

STAT入力は`analysis_ready_data(response, group, experimental_unit_id[, cluster_id])`。出力はmodel、diagnostics、contrast table、任意CLD。PREP/VIZは非該当。what/whenは「正値連続responseに対してstudy designで事前選択したGamma log GLM/GLMMと群contrastを実行するとき」。model branchの自動選択、0を含む連続responseの自動補正、実験単位の推測には使わない。

source-confirmed parametersは `family=Gamma`、`link=log`、`engine=glm|glmmTMB`、固定効果formula role `response ~ group`、GLMM branch `response ~ group + (1|cluster)`、`contrast=Tukey`、diagnostics `overdispersion|DHARMa`、CLD threshold 0.05。

variantsは固定効果GLMとrandom-intercept GLMM。contrast-only operationは上流modelを必要とするdownstream variant、`op-e962b2f3b2f1bfb3`は`op-e564d72de60975ac`に包含される。各response/predictorの実列名はsemantic rolesへ置換する。GLM variantsには同等のdiagnostic sequenceがないため、暗黙に補完しない。

STAT critical design fields:

- `experimental_unit`: `null`
- `replicate_structure`: `null`
- `block_role`: `null`。GLMMでは`cluster_id`候補があるが意味未確認
- `comparison_family`: `null`

AUTHOR_INPUT_NEEDED / `blocked_by`:

- `design_parameters.experimental_unit`
- `design_parameters.replicate_structure`
- `design_parameters.block_role`
- `design_parameters.comparison_family`
- zero handling
- responseごとのcomparison family
- GLM/GLMM branch
- GLMM clusterが独立clustering unitであること

判定: corrected blocked specificationとして作成可能。

## 25. heteroscedastic-test-method-comparison

証拠:

- `op-7c0203d7a5ea604d` — `dispformula_in_isotopic_data/simulate_dispformula.R:99-188`
- independent-replicate補助証拠 — 同 `:73-96,190-223`

canonical sequence:

1. 行が対応する2群simulation matrixを検査
2. replicateごとに群平均・差・sample varianceを計算
3. pooled t inference
4. Welch t inference
5. group-specific Gaussian ML SDを使うWald-z近似
6. method別推定値、SE、p、95% CI、rejectをlong結合

STAT入力は同じ行数を持つ`group_a_samples`と`group_b_samples`、alpha。出力は`simulation_replicate_id × method`のinference table。PREP/VIZは非該当。what/whenは「aligned Monte Carlo replicates上で二群推論methodのrejection/interval挙動を比較するとき」。field observationへheteroscedastic modelを適合するSkillとしては使わない。

source-confirmed parametersは差`group_b-group_a`、CI level 0.95、reject threshold=`alpha`、methods=`pooled_t|welch_t|manual_gaussian_mle_wald`。CIは`alpha`から導出されず0.975 quantileへ固定されている。

重大なsource conflict:

- `disp_hat_*`は分散でなくMLE標準偏差
- `var_hat_*`へそのSDを格納
- `var_ratio_hat`は実際にはSD比
- `sd_ratio_hat`はさらに`sqrt(SD比)`

この出力意味をsourceどおり再現するか修正するか、明示決定なしにSkill化できない。closed-form calculationであるにもかかわらず`converged=TRUE`を固定するため、これはoptimizer convergenceを意味しない。

STAT critical design fieldsはsource generatorをcontractへ含める場合:

- `experimental_unit`: one Monte Carlo replicate row、known
- `replicate_structure`: independent simulation rows; each row contains two sampled groups、known
- `block_role`: not applicable。methodsは同一`sim_id`内でpaired evaluation
- `comparison_family`: 同一scenario内の3 methods、known

AUTHOR_INPUT_NEEDED:

- generic inputでもrow independence/alignmentを保証するか
- zero/nonfinite SEの停止方針
- `var_hat`/`var_ratio_hat`/`sd_ratio_hat`を再現または修正する方針
- group A/Bのsemantic direction

判定: semantic conflict unresolved。現候補の自動manifest化不可。

## 26. isotope-factorial-cell-contrast-analysis

証拠:

- `op-54dc2acbbf63905a` — `isotope_of_two_cremastra/stat_interaction_vs_label.qmd:154-182`

canonical sequenceは、上流で選ばれたmodelごとにcombined-cell-labelまたはfactor-A×factor-B gridを明示選択→EMM→全cell pairのTukey→response keyを付与→結合。

STAT入力はselected fitted models、response ID、grid branch、upstream design metadata。出力はresponse×contrast table。PREP/VIZは非該当。what/whenは「既に選択済みのfactorial/cell-label modelからglobal all-cell Tukey EMM contrastsを作るとき」。model fit/selectionまたはconditional simple effectsには使わない。

source-confirmed parametersは `adjustment=tukey`、`observed_scope=all_cell_pairs`、grid branch=`combined_label|factor_A*factor_B`、response-wise binding。

variantsはcombined-cell-labelとfactorial-grid。sourceが実行するのはglobal all-cell comparisonsで、conditional EMMではない。`best_name`文字列からbranchを推測するlocal heuristicはportable contractへ持ち込まず、callerがbranchを明示する。

STAT critical design fields:

- `experimental_unit`: `null`、上流modelから継承
- `replicate_structure`: `null`
- `block_role`: `null`
- `comparison_family`: 各response内の全cell pair、known

AUTHOR_INPUT_NEEDED / `blocked_by`:

- upstream `experimental_unit`
- upstream `replicate_structure`
- upstream `block_role`
- EMM grid branch
- conditional EMMを別scopeで要求する場合のみsimple-effect方向とそのcomparison family

候補のblocked理由はconditional EMMだけで不十分。判定: corrected blocked specificationとして作成可能。

## 27. multiresponse-isotope-contrast-analysis

証拠:

- `op-463004fb92d2e2c7` — `isotope20250227/script/analysis.R:684-697`

canonical sequenceは、response-keyed fitted models→各modelでgroup Tukey `glht`→tidy→model object除外→responseを保って結合。

STAT入力は複数responseのfitted model bundleとdesign metadata、出力はresponse-keyed contrast table。PREP/VIZは非該当。what/whenは「既に適合済みの複数isotope response modelからresponse別Tukey group contrastsを抽出するとき」。model fittingまたはresponse間を一つのmultiplicity familyとして補正する用途には使わない。

source-confirmed parametersは `engine=multcomp::glht`、`contrast=Tukey`、`factor_role=group`、per-response tidy/bind。response間で共通の多重性補正を行わない点を保持する。

STAT critical design fields:

- `experimental_unit`: `null`
- `replicate_structure`: `null`
- `block_role`: `null`
- `comparison_family`: responseごとの全group pair、known

AUTHOR_INPUT_NEEDED / `blocked_by`:

- upstream `experimental_unit`
- upstream `replicate_structure`
- upstream `block_role`
- technical-replicate policy

既存`isotope-statistical-processing`がmultiresponse isotope model、Tukey、EMM、CLDを包含するため、新規作成より`reuse_existing`候補。

## 28. occurrence-environment-screening

証拠:

- `op-bccbcdf195718ea0` — `distribution_mycoheterotroph/script/relictithismia_kimotsukiensis.R:168-199`
- dependency context — 同 `:1-8`
- local wrapper calls — `distribution_mycoheterotroph/script/funcs.R:1-145`

canonical sequenceはAOI抽出→analysis CRS変換→複数environment layerと交差→query-environment集合をvegetationなしで評価→結合→vegetation overlay→display CRS変換。

PREP入力はprepared AOI、environment layers、query signatures、明示predicate、CRS。出力はmatching environmental geometry。VIZ/STATは非該当。what/whenは「precomputed query-environment signaturesをAOI内のenvironment layersへ適用するとき」。occurrence retrievalまたはmap renderingには使わない。source blockにはoccurrence record自体がなく、現family名も不正確。

source-confirmed observed parametersはanalysis CRS 2459、display CRS 4326、2 query sets、base inspectionでvegetationをnull、post-inspectionでvegetation overlay。ただし地点、CRS 2459、query数2はproject固有なので固定しない。

重大な未解決点:

- 中核`envsearch::inspect_env`はこのrepoに定義なし
- `envsearch`は`remotes::install_github("Hide-Fun/envsearch@dev")`として読み込まれておりmutable
- query predicate・thresholdの意味をprovenanceから確定できない
- local `inspect_env2`もこのexternal helperを呼ぶwrapperにすぎない

AUTHOR_INPUT_NEEDED:

- query predicateとthreshold contract
- layer resolution/CRS
- intersection/topology policy
- geometry validity policy
- vegetationを後段に分ける科学的意味
- AOI selection role

判定: `unresolved_cluster`。外部helper contractの固定・静的確認前に生成不可。

## 29. occurrence-spatial-data-preparation

証拠:

- `op-20225a719d1a5639` — `global_pattern_mhp/analysis.R:146-153`
- `op-44a316495a7aaf7c` — 同 `:143-153`

2 opsは包含関係なので一つへ統合する。canonical sequenceはoccurrence table list結合→座標検査→display genus label派生→EPSG:4326 point化。

PREP入力はoccurrence tables、longitude/latitude、genus、record ID。出力は`occurrence_points`とdisplay label。VIZ/STATは非該当。what/whenは「既に取得されたoccurrence tablesを結合し、座標検査後にspatial pointsへ変換するとき」。occurrence retrieval、deduplication、habitat inferenceには使わない。

source-confirmed parametersはcoordinate roles `decimalLongitude|decimalLatitude`、input CRS 4326、genus display-label italics。duplicate handlingはsourceにない。

重大なsource-to-catalog不一致として、sourceは`decimalLatitude`しか欠測検査せず、候補summaryの「coordinate-complete」は誤り。longitude欠測、有限性、範囲を保証していない。

AUTHOR_INPUT_NEEDED:

- table間duplicate policy
- longitude/latitude欠測・有限性・範囲方針
- invalid coordinateの停止/隔離
- output unique key
- genus italic表示をPREP annotationとして保持するか

判定: false completeness claimを修正後、review specificationとして作成可能。

## 30. orthogroup-umap-visualization

証拠:

- `opv4-84885e44035d102e` — `omf_genome_analysis/scripts/analysis.R:210`
- `opv5-2a7338b478285a39` — 同 `:212-218`
- `opv4-b494ffd0b37cea00` — 同 `:220-230`
- matrix construction context — 同 `:201-208`

canonical sequenceはgenome×orthogroup matrix検査→UMAP→coordinate table→accession正規化→metadata join→points/labeled/highlight views。

契約上UMAPは推測統計ではなくderived embeddingなのでPREPへ置き、module scopeは`PREP/VIZ`、STATは非該当にする。

PREP入力はnumeric genome×orthogroup matrixとmetadata。出力はaccession-keyed 2D coordinates。VIZ入力はそのplot-ready table。出力はcolored point plot、optional labeled plot、optional focal-category highlight plot。what/whenは「orthogroup profileから明示parametersで2D embeddingを作り、metadata rolesで可視化するとき」。inferential cluster testing、gene-count ingestion、automatic parameter selectionには使わない。

source-confirmed valuesは embedding method=`UMAP`、coordinate columns=`V1|V2`、accession suffix/case normalization、color role=`nutritional_mode`、three view grammars。focal category実値はproject固有なのでparameter化する。

重大な未解決点:

- `umap2`はunqualifiedで、このrepo内に定義もlibrary importもない
- distance、neighbors、min-dist、scaling、seedがすべて不明
- `left_join(metadata)`のkey/relationship不明
- highlight categoryはproject固有

STAT critical design fieldsは全てnot applicable。AUTHOR_INPUT_NEEDEDはUMAP distance、neighborhood size、minimum distance、scaling、random seed、join key/relationship、label policy、color mapping、highlight value。

判定: source implementation contract unresolved。現候補の自動manifest化不可。

## 31. phylogenetic-transition-sensitivity-heatmap

証拠:

- `opv4-977c6106c44b57f7` — `mycoheterotrophy_in_calypsoinae/scripts/07_asr_transition_model_sensitivity.R:179-204`

canonical sequenceはscenario/focal order設定→estimableなら小数2桁、不能なら`NE`→probability tile→text→0–1 fill scale→theme。

VIZ入力は`scenario_id, focal_id, probability, estimable`を持つplot-ready table。出力はsensitivity heatmap plot。PREP/STATは非該当。what/whenは「既に計算済みのtransition-scenario×focal-node probabilityを感度heatmapとして描くとき」。ASR、transition model fitting、AIC comparison自体には使わない。

source-confirmed parametersはfill limits `[0,1]`、小数2桁、non-estimable label=`NE`、missing fill=`grey85`、tile border、probability tiles→numeric labelsのlayer順。具体的focal IDs、scenario IDs、project-specific title/subtitle/axis textは除去する。

AUTHOR_INPUT_NEEDED:

- scenario order
- focal-role order
- probability semantic label
- non-estimable display policyをsource値で固定するか

判定: familyはcoherentだが候補の`ready`は強すぎ、`review_required`が妥当。

## 32. phylogeny-input-preparation

証拠:

- `op-51de283da7f6f378` — `amf_reference_phylogeny/scripts/prepare_base_tree_inputs.py:187-249`

実際には2 branchがある。

1. pipe-delimited accession header: header検査→accession抽出→metadata/fallback current name→original/current binomial比較→marker→labels→prepared record
2. semicolon taxonomy-path header: identifier/taxonomy抽出→unclassified fallback→marker/labels→prepared record

PREP入力はFASTA recordとaccession metadata、またはtaxonomy-path record。出力は`PreparedRecord(analysis_label, display_label, original_id, original_header, sequence, source_layer, genus, species, old_name, marker, inclusion flags, notes)`。VIZ/STATは非該当。what/whenは「supported header schemaを持つreference sequencesをbackbone-ready labeled recordsへ変換するとき」。sequence clustering、alignment、tree inferenceには使わない。

source-confirmed parametersはheader delimiters、accession position、fallback `unclassified|sp`、default marker、inclusion flags。EUKARYOME等のsource-layer/marker実値は一般化する。

variantsはaccession-header branchとtaxonomy-path-header branch。両者は明示schema branchとして同じoutput contractへ統合可能。

AUTHOR_INPUT_NEEDED:

- header grammar branch
- metadata authority/fallback規則
- marker assignment
- source-layer semantic role
- include flags
- label uniqueness/collision policy

候補の「marker boundaries」「clustering policy」はこのsource blockに存在せず削除する。判定: family名を`phylogeny-reference-record-preparation`程度まで狭めればreview specificationとして作成可能。

## 33. poisson-count-response-analysis

証拠:

- `op-393bc6acffd2d4b9` — `dasineura_pollination_of_smilax_insularis/scripts/01_pollinator_behavior.R:61-80`
- `op-ba7c92b5f3f91802` — 同 `scripts/02_breeding_system.R:149-163`

canonical sequenceはcount role/type検査→明示branchでPoisson log GLMまたはrandom-intercept GLMM→GLMM diagnostics→必要なbranchでTukey contrasts。

最初のlocatorはwide-to-long/type conversionも含むため、STAT-onlyにするならfit部分へlocatorを狭めるか、PREP branchを明記する。STAT入力はnonnegative integer response、group、unit、optional cluster/offset。出力はmodel、diagnostics、optional contrast table。VIZは非該当。what/whenは「count responseへstudy designで事前選択したPoisson log GLM/GLMMを適合するとき」。distribution、offset、zero-inflation、random effectを診断結果から自動選択しない。

source-confirmed parametersは `family=poisson`、`link=log`、engines=`glm|glmmTMB`、fixed branch `response ~ group`、mixed branch `response ~ group + (1|cluster)`、DHARMa/overdispersion diagnostics、Tukey contrast。

variantsはfixed GLMとrandom-intercept GLMM。GLM sourceにはcontrast/diagnostic sequenceがなく、GLMM branchだけがそれらを持つ。

STAT critical design fields:

- `experimental_unit`: `null`
- `replicate_structure`: `null`
- `block_role`: `null`。GLMMのcluster候補はあるが意味未確認
- `comparison_family`: GLMM branchの全treatment pairはknown、GLM branchはnot applicable

AUTHOR_INPUT_NEEDED / `blocked_by`:

- experimental unit
- replicate structure
- block/cluster role
- offset/exposureの必要性
- contrast branchとcomparison family
- count validity/欠測方針

判定: corrected blocked specificationとして作成可能。

## 34. pre-experimental-isotope-distribution-audit

証拠:

- `op-8022e4fb79d4f73f` — `time_course_isotope_of_sceptridium/scripts/04_pre_experimental_normality_welch_audit.R:107-130`
- `op-f523415d70b94656` — 同 `:40-105`

canonical sequenceは指定subset抽出→複数responseをlong化→response欠測除外→2群を明示level順に固定→Welch t-test→群別n/mean/SD、差、CI、t/df/pを返す。

provenance範囲にはShapiro testがない。したがって「distribution/normality audit」は過大で、`two-group-multiresponse-welch-audit`相当が正確。

PREP入力はwide analysis data、selected subset、response roles、group role。出力は`analysis_ready_long_data`。STAT入力はそのdata、2 group levels、comparison label。出力はcomparison table。VIZは非該当。what/whenは「明示されたsubsetとresponseについて独立2群Welch summaries/inferenceを作るとき」。normality assessmentまたはlongitudinal modelには使わない。

source-confirmed parametersはreshape=`long`、missing response=`exclude`、two explicit group levels、test=`Welch t-test`、default 95% CI。timepoint、site、species、reference表示名はすべてrole/parameterへ置換する。

STAT critical design fields:

- `experimental_unit`: `null`
- `replicate_structure`: `null`
- `block_role`: `null`。unpaired独立群と確認できる場合のみnot applicable
- `comparison_family`: `null`

AUTHOR_INPUT_NEEDED / `blocked_by`:

- selected subset
- intended comparison pairs
- comparison family
- experimental-unit independence
- technical repeats
- auxiliary auditを本体workflowへ含めるか

判定: family rename/contract correction後、blocked specificationとして作成可能。

## 35. red-list-source-record-normalization

証拠:

- `op-89d27b747cfc1c12` — `fungal_sp_list/clean_nihonkinokomokuroku2026_5.R:583-668`

canonical sequenceはmulti-value source-column mapping定義→scalar normalization→placeholder/name key/qualifier/mismatch派生→raw repeated columns除外→alias/literature等を1 component/rowへ分解。

PREP入力はsource-row identity付きtaxon recordsとcolumn-role mapping。出力はscalar `taxon_core`と、`source_row_id × component_type × component_source_column × component_order`のatomic component table。VIZ/STATは非該当。what/whenは「scalar taxon fieldsと繰り返しalias/reference fieldsをatomic source recordsへ正規化するとき」。accepted-nameまたはsynonym resolutionには使わない。

source-confirmed parametersはmissing marker集合、Japanese comma/newline delimiter、component types、within-cell order preservation。source release identityはworkflow parameterでなくprovenance identityとして扱う。

AUTHOR_INPUT_NEEDED:

- source column-role mapping
- multi-value field→component type mapping
- delimiter policy
- classification rank roles
- missing-marker policy

39とlines 602–668が完全重複する。判定: 両familyを別Skillにせずreconcile必須。

## 36. rnaseq-expression-pca-visualization

証拠:

- `op-364367be5e1b02da` — `coralloid_rhizome_in_opatens/transcriptome/R/script/additional_analysis.R:483-489`

canonical sequenceはprepared PC1/PC2 score mapping→color/shape roles→point layer→variance-explained axis labels→white-background theme。

VIZ入力は`PC1, PC2, color_group, shape_group`と少なくとも2成分のvariance fraction。出力はPCA scatter plot。PREP/STATは非該当。what/whenは「既に計算済みのexpression PCA scoresをsample rolesとvariance-explained labelsで描くとき」。PCA計算、count normalization、feature selectionには使わない。

source-confirmed parametersはx=`PC1`、y=`PC2`、point size 2.8、variance表示3 significant digits、theme=`theme_bw`、color/shape semantic roles。default palette/shape valuesはsourceで明示されないため固定しない。

AUTHOR_INPUT_NEEDED:

- color role mapping
- shape role mapping
- reproducible color palette
- reproducible shape mapping
- variance inputがfractionであること

判定: corrected review specificationとして作成可能。

## 37. scientific-visual-composition

証拠:

- `op-6cda8accf2abacae` — `mycorrhizal_association_epipogium/scripts/06_combined_figures.R:8-43`
- `op-cfc81fd33fbbbcfb` — `mycorrhizal_association_ephippianthus/script/06_combined_figures.R:8-44`

正確なintentは「2つのprepared plotをtag付き2-row layoutへ合成」であり、「scientific visual全般」は広すぎる。

canonical sequenceはtag grob生成→各prepared plotのmargin/wrapper調整→tag+plot row composition→2 rowsをrelative heightsでstack。VIZ入力は2 plot/grob、semantic order、tag text、layout parameters。出力はcombined plot。PREP/STATは非該当。what/whenは「exactly two prepared scientific plotsをtagged two-row layoutへ合成するとき」。arbitrary multipanel design、data plotting、scale computation、savingには使わない。

source-confirmed variants:

- grid text grob + axis-shift compensation + row heights 2.65/4.8
- marquee grob + cowplot y-shift + row heights 3.35/4.8

backend、margin、tag offset、axis shiftが異なり、単純なcopy差ではない。explicit named layout branchにするかportable generic parametersへ落とす。panel tags `(A)/(B)`、font、project-tuned offsetsは固定しない。

AUTHOR_INPUT_NEEDED:

- semantic plot order
- tag labels
- width/height ratios
- legend/shared-scale policy
- font
- axis-shift variant
- portable margin/tag offsets

判定: triggerを`two-row-tagged-plot-composition`程度へ狭め、variant conflictを明示すればreview specificationとして作成可能。

## 38. seasonal-isotope-composite-visualization

証拠:

- `op-529156b15a7f73d9` — `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:250-364`
- `op-a636e76264393cc7` — 同 `:365-478`
- actual composition outside provenance — 同 `:536-568`

provenance blockはdelta/epsilonのseason-specific panel定義のみ。実際のaxis alignmentと2×2 compositeは`:536-568`でprovenance外なので、「composite」は過大主張。

各variantのcanonical sequenceはseason subset→uncertainty bars→mean point→mean-based direct labels→manual fill→isotope axes/theme。VIZ契約上はmean/uncertaintyをplot内で再計算せず、precomputed plot-ready summariesとlabel tableを受ける。PREP/STATは非該当。

delta what/whenは「prepared delta-carbon×delta-nitrogen group summariesを一つのselected seasonについて描くとき」、epsilonは対応するenrichment coordinate。isotope calculation、aggregation、multi-panel compositionには使わない。

source-confirmed grammarはgroup error bars、mean points、direct labels、fill role=`plant_nutritional_mode`、group role=`label`、observed label offsets、two season views。季節名、群名、色値、label offsetsはproject固有なのでparameter化する。delta候補paramsは実コードにあるgroup/color/layers/offsetを十分記録していない。

重大なfamily conflict:

- deltaとepsilonは別scientific coordinate meaning
- ユーザー既存設計でも両者は別Skill
- 既存`isotope-plot-delta`/`isotope-plot-epsilon`とuser intentが近い
- provenance blockはcompositeを含まない

AUTHOR_INPUT_NEEDED:

- selected season role/value
- group ordering
- fill mapping
- uncertainty summary semantics
- direct-label source table/offset policy
- existing isotope Skillで表現できない差分

判定: 現familyは削除。delta/epsilonごとにexisting Skillの`reuse_existing`または後方互換な`extend_existing`を再判定し、season/compositeは独立intentが証明できる場合だけ別familyにする。

## 39. taxon-name-normalization

証拠:

- `op-b5e83d3d2e98b43c` — `fungal_sp_list/clean_nihonkinokomokuroku2026_5.R:602-720`

canonical sequenceはscalar normalization→scientific/classification placeholder正規化→comparison key→qualifier flags→Japanese-name mismatch flags→raw field除外→atomic components→missing/placeholder/qualifier audit。

PREP入力はcanonical source taxaとschema roles。出力はnormalized taxon core、atomic components、normalization/placeholder/qualifier audit tables。VIZ/STATは非該当。what/whenは「taxon source text、comparison keys、qualifier flags、source mismatch auditsを作るとき」。accepted-name resolution、synonym resolution、duplicate resolutionには使わない。

source-confirmed parametersはmissing markers `"", -, －, ー, NA, N/A`、scientific-name `ZZZ → sp.`、classification `ZZZ → missing`、qualifier types `cf|aff|species_placeholder|sensu|non|ss|sl`、duplicate resolution=`flag only`。

候補の`accepted-name authority`と`synonym resolution policy`はflag-only Skillを実行するためのauthor inputではなく、明示的な対象外境界とする。

AUTHOR_INPUT_NEEDED:

- placeholder conventionをこのsource protocolとして固定するか
- classification rank roles
- Japanese-name内scientific-name keyの処理
- source column mapping
- mismatch recordの保持方針

35と中核処理・source範囲が重複し、このfamilyはcomponent extractionまで含む。判定: 一つの`taxon-source-record-normalization-and-audit`へ統合するか、重複しないlocators/stepsへ切り直す。

## 40. taxonomy-backbone-snapshot-and-subset-preparation

証拠:

- `op-01995b464aa3e70a` — `gbif_backbone_taxonomy/prepare_dataset.R:61-71`
- 未収載の隣接同型variant — 同 `:75-87`のAscomycota
- snapshot/download context outside operation — 同 `:15-30`

source operationが行うcanonical sequenceはprepared backboneからtarget rank/valueをfilter→authority linkage/rank/classification列をselect、のみ。snapshot downloadはoperation外かつexternal I/O。

PREP入力はprepared taxonomy backbone、target rank/value、preserved fields。出力はrank subset。VIZ/STATは非該当。what/whenは「既に取得済みのtaxonomy backboneから指定rank/valueのlinkage-preserving subsetを作るとき」。backbone download、snapshot retrieval、pin保存には使わない。

source-confirmed observed parametersはtarget rank=`phylum`、observed value=`Basidiomycota`、preserved fields=`taxonID, acceptedNameUsageID, originalNameUsageID, taxonomicStatus, canonicalName, taxonRank, kingdom..genus`。Basidiomycota固定は不適切で、隣接する同型Ascomycota variantが候補から漏れている。`target_rank`/`target_value`へ一般化する。

AUTHOR_INPUT_NEEDED:

- source release identity
- target rank/value
- input schema mapping
- `taxonID` uniqueness policy
- accepted/original linkage referential checks

判定: familyは`taxonomy-backbone-rank-subset`へ改名し、adjacent variantをreconcileするまでreadyでなくreview/unresolved。

## 41. unfiltered-support-scientific-name-tree-visualization

証拠:

- `op-d20da573ad65da04` — `thrips_of_smilax_insularis/scripts/analysis.R:120-176`

source内canonical sequence:

1. rectangular treeを作成
2. tip/node data抽出
3. root label除外
4. supportを`SH-aLRT/UFBoot`へ分解
5. 閾値80/95で`label2`を生成
6. 最終描画では`label2`でなくraw `label`を使用
7. tree scaleとx-rangeを追加

「unfiltered support」は実出力には一致するが、同じblock内の明示的閾値処理と矛盾する。実装バグらしき挙動を仕様として固定してはいけない。

support parse/thresholdはPREP、描画はVIZとする。PREP入力はalready rooted tree、tip-label mapping、internal support strings。出力はtip/node annotation table。VIZ入力はtreeとそのannotation table。出力はrectangular tree plot。what/whenは「already inferred/rooted treeへresolved tip labelsと明示policyのsupport labelsを描くとき」。tree inference、root selection、scientific-name resolutionには使わない。

source-confirmed parametersはsupport delimiter=`/`、thresholds=`SH-aLRT 80|UFBoot 95`、raw/filtered observed branches、scale bar width 0.1、rectangular layout。font、outgroup、specific x-range/placementはproject contextとして固定しない。

AUTHOR_INPUT_NEEDED:

- raw対threshold-filtered support branch
- support field semantics/scale
- missing/malformed support policy
- root label handling
- tip markup renderer
- x range/tree-scale placement

判定: parameter conflict unresolved。明示的な採用branch決定前にmanifest化不可。

## Cross-family disposition summary

| Candidate | Disposition | Primary reason |
|---|---|---|
| 22 | unresolved/split | four independent intents; duplicate with 23 |
| 23 | merge/remove | exact overlap with 22 metadata operation |
| 24 | corrected blocked spec | unresolved STAT design and zero handling |
| 25 | unresolved | variance/SD output semantic defects |
| 26 | corrected blocked spec | inherited design and grid branch missing |
| 27 | reuse candidate | existing isotope statistical Skill encompasses intent |
| 28 | unresolved | mutable external helper contract and site-specific semantics |
| 29 | corrected review spec | false coordinate-completeness claim and duplicate locators |
| 30 | unresolved/reclassify | UMAP helper/defaults unknown; STAT misclassification |
| 31 | review spec | semantic order/label roles still required |
| 32 | corrected review spec | two header branches; generic contract currently empty |
| 33 | corrected blocked spec | experimental unit/replication/block/offset unresolved |
| 34 | rename + blocked spec | no normality operation in provenance; comparison design unresolved |
| 35 | reconcile | overlaps 39 |
| 36 | review spec | palette/shape roles need explicit mapping |
| 37 | narrow + review spec | broad trigger and incompatible layout variants |
| 38 | remove/reuse/extend | no composite in bounds; delta/epsilon merged; existing Skills overlap |
| 39 | reconcile | overlaps 35; authority resolution is out of scope |
| 40 | rename/reconcile | snapshot overclaim and missing adjacent phylum variant |
| 41 | unresolved | thresholded label computed but raw label rendered |

