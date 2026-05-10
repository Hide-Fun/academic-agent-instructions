# 図種別可視化ガイドライン

このディレクトリは、図の種類ごとの具体的な実装・確認ルールを置く場所です。

## 使い分け

- 複数の図種にまたがる共通ルールは `docs/instruction/visualization/` に置く。
- jitter、UpSet plot など、特定の図種だけに適用するルールはこのディレクトリで図種ごとに 1 ファイルへ分ける。
- 特定プロジェクトや特定図だけの一回限りの点検結果は `docs/analysis_memo/` に置く。

## 既存ガイド

- `bar-plot.md`: 棒グラフ、積み上げ棒グラフ、100% 積み上げ棒グラフ
- `jitter.md`: jitter を使う点図
- `upset.md`: UpSet plot
