---
name: pipeline-table-comparison
description: 同じ解析段階の二つの表について、総カウントまたは構造・値の差を確認するときに使う。データの統合・修正は含まない。
---

# pipeline-table-comparison

依頼と入力に一致するモードの契約・パラメータだけを読む。複数モードを依頼された場合も、入力と出力の対応を明示し、全モードを既定のパイプラインにしない。

| モード | 入力と成果 | 必要な資料 |
| --- | --- | --- |
| `count-totals` | 二つのカウント表から総数をそれぞれ計算。分母とhelper契約が必要 | [契約](references/modes/count-totals/data_preprocessing_workflow.md)・[パラメータ](references/modes/count-totals/data_preprocessing_params.json) |
| `structure` | 二つの表をwaldoで比較。比較可能な解析段階を明示 | [契約](references/modes/structure/data_preprocessing_workflow.md)・[パラメータ](references/modes/structure/data_preprocessing_params.json) |

## 作業環境と判断

対象プロジェクトの既存環境で、原本を保護した再現可能なコードを作る。同じ入力・条件に対するユーザーの指定やプロジェクト記録を再利用し、パラメータのnullを一律の再質問と解釈しない。未解決の研究判断に依存する処理だけを保留する。

総数一致をセル単位の一致と解釈しない。差を検出しても補正・重複除去・結合を自動実行しない。

## 完了条件

選択したモードの入力役割・未確定条件を解決し、契約どおりの出力とその意味を確認できること。今回の不具合は修正し、関連検証の成功後は追加変更や未解決の懸念がない限り反復しない。取得・環境導入・外部送信はこの契約に含まれない。保存は依頼された場合に対象プロジェクトの出力契約を使う。

詳細資料は元の解析仕様を保持する。`source_provenance.json`や対象外モジュールは、出典・保守を調べる場合だけ読む。
