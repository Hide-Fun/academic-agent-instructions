# 図種別可視化ガイドライン

このディレクトリは、図の種類ごとの具体的な実装・確認ルールを置く場所です。

## 配置ルール

- 複数の図種にまたがる共通ルールは `docs/instruction/visualization/` に置く。
- jitter、UpSet plot など、特定の図種だけに適用する作成ルールは `docs/visualization/figures/` で図種ごとに 1 ファイルへ分ける。
- 図種別ガイドには、その図種を作ると決めた後の実装・確認事項を書く。どの図種を選ぶか、どのような場合に作るかの判断は `docs/instruction/visualization/` 側に置く。
- 特定プロジェクトや特定図だけの一回限りの点検結果は `docs/analysis_memo/` に置く。

## 既存ガイド

- `figures/bar-plot.md`: 棒グラフ、積み上げ棒グラフ、100% 積み上げ棒グラフ
- `figures/bipartite-network.md`: 二者ネットワーク
- `figures/bipartite-network-phylogeny.md`: 二者ネットワーク＋系統樹
- `figures/isotope-plot.md`: 安定同位体比の 2 軸図
- `figures/jitter.md`: jitter を使う点図
- `figures/phylogenetic-tree.md`: 系統樹
- `figures/upset.md`: UpSet plot
