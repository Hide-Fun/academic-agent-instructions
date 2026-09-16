---
name: grouped-response-visualization
description: 群別の観測を平均±SDとquasirandom点、または箱ひげとjitter点で描くときに使う。記述図の契約を選び、検定は追加しない。
---

# grouped-response-visualization

依頼と入力に一致するモードの契約・パラメータだけを読む。複数モードを依頼された場合も、入力と出力の対応を明示し、全モードを既定のパイプラインにしない。

| モード | 入力と成果 | 必要な資料 |
| --- | --- | --- |
| `mean-sd` | rate観測のquasirandom点とmean_sdl(mult=1)、平均 | [契約](references/modes/mean-sd/data_visualization_workflow.md)・[パラメータ](references/modes/mean-sd/data_visualization_params.json) |
| `box-jitter` | response観測の箱ひげにjitterを重ね、指定タイポグラフィを適用 | [契約](references/modes/box-jitter/data_visualization_workflow.md)・[パラメータ](references/modes/box-jitter/data_visualization_params.json) |

## 作業環境と判断

対象プロジェクトの既存環境で、原本を保護した再現可能なコードを作る。同じ入力・条件に対するユーザーの指定やプロジェクト記録を再利用し、パラメータのnullを一律の再質問と解釈しない。未解決の研究判断に依存する処理だけを保留する。

SDをSEや信頼区間へ置換しない。観測値は変えず、表示の乱数・欠測・群順序の既存判断を再利用する。

## 完了条件

選択したモードの入力役割・未確定条件を解決し、契約どおりの出力とその意味を確認できること。今回の不具合は修正し、関連検証の成功後は追加変更や未解決の懸念がない限り反復しない。取得・環境導入・外部送信はこの契約に含まれない。保存は依頼された場合に対象プロジェクトの出力契約を使う。

詳細資料は元の解析仕様を保持する。`source_provenance.json`や対象外モジュールは、出典・保守を調べる場合だけ読む。
