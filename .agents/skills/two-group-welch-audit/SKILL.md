---
name: two-group-welch-audit
description: "Summarize two declared groups and compute a Welch mean-difference audit with confidence interval and test statistics. Use when two preselected independent groups need an unequal-variance mean-difference audit with retained uncertainty."
---

# Audit a declared two-group Welch mean difference

依頼された処理に対応する契約だけを読む。対象外モジュールは実行しない。

- [preprocessing契約](references/data_preprocessing_workflow.md)と[パラメータ](references/data_preprocessing_params.json)
- [statistics契約](references/statistical_analysis_workflow.md)と[パラメータ](references/statistical_analysis_params.json)

## 環境・裁量・完了条件

対象プロジェクトの既存環境で、原本を保護して処理する。入力の役割と研究上の判断は同じ入力に対するユーザー指定・記録を再利用する。未解決の条件に依存する処理だけを保留し、独立した作業を続ける。欠測・重複・方法を推測で補完しない。

契約が定める出力（`analysis_ready_data`, `welch_group_summary`, `ordered_group_means`, `welch_audit_table`）と、その意味・対応関係を検証できれば完了。変更した処理の失敗を修正し、新しい変更や未解決の懸念がなければ検査を繰り返さない。

出典を点検するときだけ[source provenance](references/source_provenance.json)を読む。資料は処理仕様であり、元研究の実行や環境導入を指示しない。
