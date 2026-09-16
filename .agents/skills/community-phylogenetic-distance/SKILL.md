---
name: community-phylogenetic-distance
description: 準備した群集表と系統樹からUniFrac距離を計算するときに使う。alpha 0/1の特徴量整列と、alpha 0.5のmetadata整列を別の契約として選ぶ。
---

# community-phylogenetic-distance

依頼と入力に一致するモードの契約・パラメータだけを読む。複数モードを依頼された場合も、入力と出力の対応を明示し、全モードを既定のパイプラインにしない。

| モード | 入力と成果 | 必要な資料 |
| --- | --- | --- |
| `feature-alignment` | サンプル×特徴量と樹。共通特徴量が2以上、alpha 0/1の距離配列とvariant名 | [契約](references/modes/feature-alignment/data_preprocessing_workflow.md)・[パラメータ](references/modes/feature-alignment/data_preprocessing_params.json) |
| `metadata-alignment` | 特徴量×サンプルを転置しalpha 0.5で計算。最初の距離sliceをmetadata順へ整列 | [契約](references/modes/metadata-alignment/data_preprocessing_workflow.md)・[パラメータ](references/modes/metadata-alignment/data_preprocessing_params.json) |

## 作業環境と判断

対象プロジェクトの既存環境で、原本を保護した再現可能なコードを作る。同じ入力・条件に対するユーザーの指定やプロジェクト記録を再利用し、パラメータのnullを一律の再質問と解釈しない。未解決の研究判断に依存する処理だけを保留する。

alpha、行列方向、距離sliceの選択をモード間で置換しない。metadataモードに特徴量除外を暗黙に追加しない。

## 完了条件

選択したモードの入力役割・未確定条件を解決し、契約どおりの出力とその意味を確認できること。今回の不具合は修正し、関連検証の成功後は追加変更や未解決の懸念がない限り反復しない。取得・環境導入・外部送信はこの契約に含まれない。保存は依頼された場合に対象プロジェクトの出力契約を使う。

詳細資料は元の解析仕様を保持する。`source_provenance.json`や対象外モジュールは、出典・保守を調べる場合だけ読む。
