# Astra向け全件点検と最適化（2026-09-17）

親issue: #58。統廃合 #59、配線 #60、裁量と完了 #61、meta連動 #62、配布・リリース #63。

## 対象と点検方法

基準は`c66f7d6d5b21c392f212c219ffb993ae751c3593`。個人Skill 73件と、追跡されているMarkdown・QMD・AGENTSテンプレート計442ファイルを棚卸しし、発動条件・参照先・確認／停止／検証の条件を点検した。生成Bookと過去の受入記録も範囲を記録したが、現行のagent指示とは区別した。パスごとの区分と基準hashは[全件台帳](astra-optimization-inventory.json)。

数値処理の仕様は既存の意味を保ち、重複する入口と無関係なモジュールの読込を削減した。細かな列・順序・閾値・方法を省くことは最適化と扱わない。公式・第三者Skillのlockは検査対象、内容は管理元の責任範囲として変更していない。plugin cacheとグローバル導入先は変更していない。

## 変更結果

- 個人Skill: 73 → 69（9入口を4入口へ統合、文書配線1件を追加）。
- Skill本文とfrontmatterの合計: 288,008 → 225,526 bytes。トークン数や実行性能の測定値ではない。
- 保守・グローバル・研究用RのAGENTSを短くし、保守契約と研究用R docsを条件付き参照にした。
- 原子的Skillは実行可能なモジュールだけを案内し、対象外のworkflowへの必須リンクを検証器から除いた。契約本体と検証は保持した。
- 系統推定・協働runtime・導入の詳細を必要時の参照へ移し、汎用設計・要約・片付けの過剰な手順や反復を削った。
- PR提出を終点にする依頼と自律mergeの依頼を区別した。meta closeは明示的な親子台帳に限定した。

## 維持した境界

GLM/GLMMの研究デザインと表示モデルの承認、同位体モデル選択、正式な解析採用、原本・書式の保護、外部送信・認証・資源上限は維持した。これらは手順を進めるための形式的な確認ではなく、入力・研究判断・権限の契約である。同じ対象と条件に対する承認は再利用する。

非推奨の投稿確認5件は既存の明示呼出し互換性として維持した。未測定のAstra性能向上、全科学解析の再実行、Windows実機の成功は主張しない。

## Skill別の判断

| 基準時のSkill | 判断 | 根拠 |
| --- | --- | --- |
| `amplicon-type-feature-abundance-summary` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `annals-of-botany-submission-check` | 維持 | 非推奨・明示呼出しの互換性。現行利用への自動選択を広げない。 |
| `annotated-fungal-otu-assembly` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `bmc-plant-biology-submission-check` | 維持 | 非推奨・明示呼出しの互換性。現行利用への自動選択を広げない。 |
| `camera-event-interval-outlier-filtering` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `categorical-evidence-priority-aggregation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `collective-manuscript-writing` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `collective-orchestrator` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `community-data-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `community-gunifrac-distance-preparation` | 統合 | 発動入口をcommunity-phylogenetic-distanceへ移し、モード別の数値・入出力契約を保持。 |
| `community-gunifrac-metadata-alignment` | 統合 | 発動入口をcommunity-phylogenetic-distanceへ移し、モード別の数値・入出力契約を保持。 |
| `community-log-abundance-heatmap-visualization` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `community-pcoa-embedding-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `community-permanova-analysis` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `community-richness-extrema-audit` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `compositional-bray-distance-calculation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `compositional-clr-transformation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `compositional-simper-analysis` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `consolidate-csv-outputs` | 維持 | 単発CSV統合と生成処理変更をすでに分離。値・粒度・来歴保持の検証を維持。 |
| `count-response-reshape-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `create-docx-redline-diff` | 維持 | 元版と改訂版の区別、Word表示設定とgranular redline保持が固有契約。 |
| `create-sciname-phylogeny` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `demultiplexed-length-total-summary` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `direct-category-comparison-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `diversity-stratified-outgroup-sampling` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `edit-xlsx-preserving-format` | 維持 | 既存XLSXの書式・構造保護と対応外形式の拒否が固有契約。 |
| `embedding-coordinate-metadata-join` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `event-interval-timeline-visualization` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `fungal-eligibility-filtering` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `ggbipartite-visualization` | 維持 | 二部ネットワークの座標・編集可能性・樹との整列契約を保持。 |
| `github-issue-collaboration` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `glm-glmm-modeling` | 維持 | 研究判断の承認と実装の段階契約を保持。再開時の既存承認再利用が明記済み。 |
| `grouped-rate-mean-sd-visualization` | 統合 | 発動入口をgrouped-response-visualizationへ移し、モード別の数値・入出力契約を保持。 |
| `grouped-response-box-jitter-visualization` | 統合 | 発動入口をgrouped-response-visualizationへ移し、モード別の数値・入出力契約を保持。 |
| `integrated-artifact-design` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `isotope-data-processing` | 維持 | 基準群別のepsilon計算と集計を担い、作図・モデルと役割が異なる。 |
| `isotope-figure-workflow` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `isotope-plot-delta` | 維持 | deltaの準備済み入力と動的軸モードを保持。epsilonとは量と参照表示が異なる。 |
| `isotope-plot-epsilon` | 維持 | epsilonの準備済み入力と動的軸モードを保持。delta計算へ混同しない。 |
| `isotope-statistical-processing` | 維持 | 研究判断の承認と実装の段階契約を保持。再開時の既存承認再利用が明記済み。 |
| `japanese-tech-writing` | 維持 | 既に構成・文章の緩急・自然化をモード分離。既存の著者表現と根拠を保持。 |
| `journal-submission-shared` | 維持 | 非推奨の明示呼出しCLIを支える共有実装。互換性と未検証規則の扱いを保持。 |
| `kingdom-abundance-summary` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `manage-academic-agent-instructions` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `multiresponse-category-analysis-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `multiresponse-category-model-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `multivariate-dispersion-analysis` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `mycorrhiza-submission-check` | 維持 | 非推奨・明示呼出しの互換性。現行利用への自動選択を広げない。 |
| `new-phytologist-submission-check` | 維持 | 非推奨・明示呼出しの互換性。現行利用への自動選択を広げない。 |
| `nmds-group-hull-visualization` | 統合 | 発動入口をprepared-ordination-visualizationへ移し、モード別の数値・入出力契約を保持。 |
| `occurrence-coordinate-point-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `optimize-map-labels` | 維持 | 地図と座標表の照合・座標修正という独立した成果物契約を保持。 |
| `organize-project-artifacts` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `paper-summary` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `phylogeny-reference-record-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `pipeline-count-total-comparison` | 統合 | 発動入口をpipeline-table-comparisonへ移し、モード別の数値・入出力契約を保持。 |
| `pipeline-structural-table-comparison` | 統合 | 発動入口をpipeline-table-comparisonへ移し、モード別の数値・入出力契約を保持。 |
| `pre-experimental-isotope-subset-preparation` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `prepared-backbone-rank-subsetting` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `prepared-umap-coordinate-visualization` | 統合 | 発動入口をprepared-ordination-visualizationへ移し、モード別の数値・入出力契約を保持。 |
| `rdna-phylogeny` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `reproducible-bar-plot` | 維持 | 棒・構成比の分母と集計を扱う固有契約。群別観測の記述図とは統合しない。 |
| `reproducible-jitter-plot` | 維持 | 元値と表示変位を分離する再現性契約。特定の群別図だけに用途を狭めない。 |
| `reproducible-upset-plot` | 維持 | 集合の観測単位・membership・intersection選択という固有契約を保持。 |
| `rnaseq-pca-score-visualization` | 統合 | 発動入口をprepared-ordination-visualizationへ移し、モード別の数値・入出力契約を保持。 |
| `save-publication-figure` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `select-phylogeny-sequences` | 維持 | 配列取得と信頼性tierの判断を担い、rDNA推定やUNITEスクリーニングと区別。 |
| `transition-scenario-sensitivity-heatmap` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `tsutawaru-slide-design` | 維持 | スライド読者の読み取り負担に対する設計・実出力確認を保持。形式変換には発動しない。 |
| `two-group-welch-audit` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `two-row-tagged-plot-composition` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `unite-taxon-phylogeny` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |
| `write-audit-academic-manuscript` | 修正 | 入口・参照条件・裁量・完了条件または現行配布案内を改訂。差分と関連検査で確認。 |

新規入口: `community-phylogenetic-distance`, `grouped-response-visualization`, `pipeline-table-comparison`, `prepared-ordination-visualization`, `research-r-workflow`。

## 検証と限界

- `bash scripts/check-skills.sh`: 69 Skill構造・lock・154テスト・28原子的Skill検査が成功。一時導入先で69リンクの配置・退避・検証・rollbackを確認。追加した段階的参照の正常／異常例を含むvalidator 17テストも成功。
- 統合した参照は旧bytesと照合し、モジュール意味と未解決条件の拒否を検査。
- グローバル配線成功（生成AGENTS 2,918 bytes、詳細11文書）。変更・追加した48 Skill入口のquick_validate成功。Air確認、隔離したRテンプレートの出力経路検査、ローカルリンクとBook生成が成功。
- 配布repo全体へRテンプレートの作図checkerをかけると、既存Skill・テストの直接device呼出し6件を検出する。今回はR処理を変更しておらず、対象テンプレートを隔離して確認した。native Windows/PowerShellの実行は未検証。
- meta closeは隔離fixtureで検証。実GitHubの親closeとイベント起動はmain反映後に確認する。
- 新しいCodex runでAGENTSの読込、69件のSkill発見、Rプロジェクトのdocs選択、旧リンクの明示移行を確認する。既存の利用者環境への導入は今回の作業に含めない。

参考: [指定記事](https://note.com/npaka/n/naadacc239bc8)。Geminiはmetaと子issue原稿の改稿に使用し、件数の意味の変化と未確認の断定は投稿前に訂正した。
