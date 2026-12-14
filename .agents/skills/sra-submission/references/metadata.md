# 参考プロジェクトとメタデータ対応

2026-09-07に `~/Github/mycorrhizal_association_sciaphila` の以下を読んで抽出した構造。実標本データはskillへ複製しない。元プロジェクトがなくてもこの記述で利用できる。

- `data/sra/group1/biosample.csv`
- `data/sra/group1/sra_metadata.csv`
- `data/sra/group1/group1_submission_audit.csv`
- `scripts/group1/prepare_data_sra_from_community.R`

## ローカル中間表

BioSample列:
`sample_name,sample_title,organism,collection_date,env_broad_scale,env_local_scale,env_medium,geo_loc_name,host,lat_lon,isolation_source,source_material_id`

ライブラリ列:
`sample_name,library_ID,title,library_strategy,library_source,library_selection,library_layout,platform,instrument_model,design_description,filetype,filename`

監査表列:
`biosample_name,sample_id,specimen_id,group_code,population_code,technical_replicate_count,source_samplename_claident,filename,collection_date,geo_loc_name,host,lat_lon`

これらは参考プロジェクトの中間形式であり、NCBI SRAがそのまま受理する形式とは確認していない。現行テンプレートへの変換表（入力列、出力項目、変換規則、根拠）を登録ごとに作る。

## 継承する関係

標本につきBioSample行を作り、セミコロン区切りの元ライブラリを展開して個別ファイルに対応させていた。BioSample名と標本IDの一意性、およびライブラリ表とBioSample表のsample_name集合の一致を検証していた。登録対象から除外する標本がある場合は、その理由を明記した上で参照整合を検証する。

参考値は AMPLICON / METAGENOMIC / PCR / single / ILLUMINA / Illumina MiSeq、ファイル名は元ライブラリ名に `.forward.fastq.gz` を付加する形だった。これらも固定155ライブラリという件数条件も新規案件へ一般化しない。ファイル名からread layoutや装置を断定しない。

## NCBI SRAへの対応で確認する項目

- sample_nameはローカル識別子。BioSampleアクセッションへの対応を維持する。
- library_IDはExperiment alias候補だが、ライブラリ/Experiment/Runの粒度を先に決める。レーン分割を別標本にしない。
- filenameはRunファイル参照へ対応させ、受付側basenameと一致させる。paired-endにはmate別の列/行が必要になり得るため、単一filename列の形式を無理に使わない。
- organismとhostは別概念。環境由来群集のorganismを宿主名に置換しない。許されるtaxonomy、package、欠損表現を公式フォームで確認する。
- 緯度経度の符号からN/S/E/Wを決める。参考プロジェクトのN/E固定を流用しない。
- source_material_idの一意性は参考案件の規則。複数部位・分取を扱う案件では標本とサンプルの定義を確認する。

参考情報: [SRA登録](https://www.ncbi.nlm.nih.gov/sra/docs/submitportal/)、[BioProject/BioSample](https://www.ncbi.nlm.nih.gov/sra/docs/submitbio/)。テンプレート、必須属性、登録上限は実行時に再確認する。
