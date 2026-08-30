# 同位体統計Skillの統合

2026-08-30のユーザー判断により、モデル適合と多重比較を一つのプロセスとしてisotope-statistical-processingへ統合した。

## 廃止する独立入口

- amino-acid-isotope-direct-category-model-analysis: 単一応答のLM適合を統合。適合のみで終了する独立モードは設けない。
- multiresponse-isotope-mixed-model-analysis: 複数応答のLMM、診断、EMM、固定効果とEMMを区別した集計、多重比較を統合。
- multiresponse-isotope-tukey-contrast-analysis: glhtの独立比較処理を廃止し、採用モデルからemmeansで比較を作る。

元の研究スクリプトは変更していない。[migration-provenance.json](migration-provenance.json) に旧Skillの出典を保存する。リポジトリの過去の受入台帳とmanifestsは初回生成時の記録として保持し、現在の配布一覧とは分ける。

## 意図した仕様変更

- 初期候補はLMだが、model_choice_confirmedと選択理由がなければ停止する。
- LMMの分散が小さくても、LMへ自動切替しない。
- glhtとのp値互換性は要件にせず、emmeansと応答ごとのTukey比較へ統一する。
- 一つまたは複数の数値応答を明示でき、LMではplot列を要求しない。
- 旧fit-onlyや外部モデルだけを入力するglhtワークフローとは呼出契約が異なる。準備済みデータから統合プロセスを実行する。
- 既存の呼出側も、実際に得たユーザー確認と理由をdesignへ追加する必要がある。古いdesignに確認済みflagを自動で補わない。

前処理、project分割、ε計算、作図は独立した責務として維持する。動的軸・季節別作図Skillなど、今回の3件以外は統合対象にしていない。
