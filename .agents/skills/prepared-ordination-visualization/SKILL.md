---
name: prepared-ordination-visualization
description: 計算済みPCA・UMAP・NMDS座標の図を作るときに使う。座標計算、hull計算、統計推論は含まない。
---

# prepared-ordination-visualization

依頼と入力に一致するモードの契約・パラメータだけを読む。複数モードを依頼された場合も、入力と出力の対応を明示し、全モードを既定のパイプラインにしない。

| モード | 入力と成果 | 必要な資料 |
| --- | --- | --- |
| `pca` | 準備済みPC1/PC2、色・形と説明率を含む軸名 | [契約](references/modes/pca/data_visualization_workflow.md)・[パラメータ](references/modes/pca/data_visualization_params.json) |
| `umap` | 準備済みUMAP座標。色点・ラベル・強調のいずれかを選ぶ | [契約](references/modes/umap/data_visualization_workflow.md)・[パラメータ](references/modes/umap/data_visualization_params.json) |
| `nmds` | 準備済みNMDS座標、hull、ラベル。leader有無を選ぶ | [契約](references/modes/nmds/data_visualization_workflow.md)・[パラメータ](references/modes/nmds/data_visualization_params.json) |

## 作業環境と判断

対象プロジェクトの既存環境で、原本を保護した再現可能なコードを作る。同じ入力・条件に対するユーザーの指定やプロジェクト記録を再利用し、パラメータのnullを一律の再質問と解釈しない。未解決の研究判断に依存する処理だけを保留する。

PCAの説明率、UMAP表示分岐、NMDSの等尺座標とhull入力を保持する。別の座標計算や推論を開始しない。

## 完了条件

選択したモードの入力役割・未確定条件を解決し、契約どおりの出力とその意味を確認できること。今回の不具合は修正し、関連検証の成功後は追加変更や未解決の懸念がない限り反復しない。取得・環境導入・外部送信はこの契約に含まれない。保存は依頼された場合に対象プロジェクトの出力契約を使う。

詳細資料は元の解析仕様を保持する。`source_provenance.json`や対象外モジュールは、出典・保守を調べる場合だけ読む。
