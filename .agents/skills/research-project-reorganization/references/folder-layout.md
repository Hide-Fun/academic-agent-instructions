# フォルダ構造の見本

入力、解析結果、配布物、履歴を分けた研究プロジェクトの例。
この構造を一括生成するのではなく、実在する資料と依頼範囲に合わせて選ぶ。
既存規約があれば優先し、移行による利点がない名前変更や階層追加は行わない。

```text
project/
├── README.md                         # 目的、正本、通常実行入口、既知の制約
├── data/
│   ├── raw/
│   │   ├── measurements/             # 測定原本
│   │   ├── specimens/                # 受領標本情報
│   │   └── manuscript_received/      # 受領原稿、proof、手動補足表
│   ├── imported/
│   │   └── community_snapshot/       # 外部解析から取り込んだ版固定の入力
│   ├── processed/
│   │   ├── community_inputs.csv
│   │   └── isotope_inputs.rds
│   └── references/
│       ├── community/YYYY-MM-DD/     # 取得版ごとに保持
│       │   ├── reference.xlsx         # 記載URLから取得した全sheet入り原本
│       │   ├── reference.csv         # 実際に解析へ使う抽出表が必要な場合
│       │   └── sources.csv           # URL、取得日、sheet、版、ハッシュ
│       ├── sequences/
│       └── maps/
├── results/
│   ├── community/
│   │   ├── summary.csv
│   │   ├── plot_data.rds
│   │   ├── fig_03.svg
│   │   └── fig_03.pdf
│   ├── isotope/
│   │   ├── analysis.rds              # 採用モデルと診断オブジェクト
│   │   ├── comparisons.csv
│   │   ├── diagnostics.pdf
│   │   └── sensitivity/              # 出版用の採用結果と区別
│   └── phylogeny/
│       └── taxon_a/
│           ├── alignment.fasta
│           ├── inference.treefile
│           ├── inference.log
│           ├── fig_04.svg
│           └── fig_04.pdf
├── outputs/
│   ├── manuscript/
│   │   └── manuscript_current.docx   # 指定された最新原稿。自動上書きしない
│   ├── supplementary/
│   │   └── table_s1.xlsx
│   ├── review/
│   │   └── model_review.xlsx         # 内部確認用。配布範囲は別途判断
│   ├── sra/
│   │   ├── preparation/              # 提出準備用の生成XLSX
│   │   └── PRJNAxxxxxx/
│   │       ├── metadata.tsv          # 登録後に公式から取得した確定資料
│   │       └── provenance.json
│   └── report/                       # Bookがある場合の生成HTML
├── reports/
│   └── book/                         # Bookがある場合の原稿と設定
├── scripts/
│   ├── community_01_prepare.R
│   ├── community_02_analyze.R
│   ├── community_03_plot.R
│   ├── community_04_export.R
│   ├── community_functions.R         # 関数定義のみ
│   ├── isotope_01_prepare.R
│   ├── isotope_02_analyze.R
│   ├── isotope_03_plot.R
│   ├── isotope_04_export.R
│   ├── references_fetch.R            # 明示実行のみ
│   ├── phylogeny_infer.py             # 明示実行のみ
│   └── run_final_outputs.sh           # 必要な場合だけ設ける通常入口
├── config/
│   ├── analysis.json
│   └── publication_artifacts.csv     # 原稿図表と採用ファイル、生成元の対応
├── docs/
│   ├── script_entrypoints.md
│   ├── decisions.md
│   ├── reorganization_validation.md
│   ├── relocation_map.csv            # 旧新path、役割、移行時のハッシュ
│   └── session-info/
├── archive/
│   ├── manuscript/                   # 旧原稿と比較資料
│   └── superseded_outputs/           # 採用終了した結果
└── tmp/                              # 比較fixture等。Git管理対象外
```

## 採用時の判断

- `community`、`isotope`、`taxon_a` は例示名。実際の解析系列に置き換える。R以外の案件にRやRDSを導入しない。
- `results/<系列>/` とせず、既存の `results/models/` や図の直下管理を維持してもよい。対応表から採用版と生成元を追跡できることを優先する。
- 受領原稿と最新原稿が同一ファイルなら、保全と運用に必要な正本を一つ決める。上の二つの配置例を理由に同一内容のコピーを増やさない。
- SVGとPDF、元XLSXと解析対象CSVは用途の異なる形式。必要な形式だけ残し、形式違いを無条件に重複削除しない。配布用CSVと解析CSVが同一なら正本を一つにし、生成物を参照または必要時にexportする。
- SRA準備用の受領入力は `data/raw/`、生成した提出表と公式登録結果は `outputs/sra/` に分ける。公式TSVを準備表から再生成しない。
- 過去の推定結果、参照版、感度解析は条件を記録して保持する。通常再生成がarchiveの旧コードや移設対応表を必要とする状態は解消する。
- Bookのない案件に `reports/book/` や `outputs/report/` を作らない。一括入口には実行する工程を明記し、外部取得や系統推定を暗黙に含めない。
- `tmp/` や `.collective/`、GitHub cycleの配置は各Skillと既存ignoreの契約に従う。この見本は権限やignore設定の変更を許可しない。

フォルダ配置は公開許可を意味しない。生データ、標本情報、原稿、参照表をGitやreleaseに含めるかは、権利と依頼された公開範囲を別に確認する。
