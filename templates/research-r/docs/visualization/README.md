# 図種別可視化ガイドライン

このディレクトリは、図の種類ごとの追加規則と、既存Skillへの導線を置く場所です。
各文書またはSkillは、該当する図種を実装するときだけ選びます。
例示される追加パッケージ、フォント、寸法、出力形式は、既存プロジェクトが採用している場合またはユーザーが明示した場合だけ適用します。
各ガイドの例より、プロジェクトのREADME、依存関係、投稿規程、共通の `docs/instruction/visualization.md` を優先します。

## 配置ルール

- 複数の図種にまたがる共通ルールは `docs/instruction/visualization.md` に置く。
- jitter、UpSet plot など、特定の図種だけに適用する作成ルールは `docs/visualization/figures/` で図種ごとに 1 ファイルへ分ける。
- 図種別ガイドには、その図種を作ると決めた後の実装と確認事項を書く。
- 対応するSkillがある図種では、API固有の実装例を複製せず、Skill名と適用範囲だけをこの索引に残す。
- どの図種を選ぶか、どのような場合に作るかの判断は `docs/instruction/visualization.md` 側に置く。
- 特定プロジェクトや特定図だけの一回限りの点検結果は、そのプロジェクトで定めた作業メモへ置く。

## 既存Skill

- `ggbipartite-visualization`: 二者ネットワーク、および一つまたは二つの系統樹を併置する二者ネットワーク
- `isotope-plot-delta`: 調製済みデータから、動的軸を使う単一projectのdelta同位体図を描く
- `isotope-plot-epsilon`: 調製済みデータから、動的軸を使う単一projectのenrichment factor同位体図を描く

## 既存ガイド

- `figures/bar-plot.md`: 棒グラフ、積み上げ棒グラフ、100% 積み上げ棒グラフ
- `figures/isotope-plot.md`: 安定同位体比の 2 軸図
- `figures/jitter.md`: jitter を使う点図
- `figures/phylogenetic-tree.md`: 系統樹
- `figures/upset.md`: UpSet plot
