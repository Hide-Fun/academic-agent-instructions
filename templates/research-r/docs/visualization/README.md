# 図種別可視化ガイドライン

このディレクトリは、図の種類ごとの追加規則と、既存Skillへの導線を置く場所です。
各文書またはSkillは、該当する図種を実装するときだけ選びます。
例示される追加パッケージ、フォント、寸法、出力形式は、既存プロジェクトが採用している場合またはユーザーが明示した場合だけ適用します。
各ガイドの例より、プロジェクトのREADME、依存関係、投稿規程、共通の `docs/instruction/visualization.md` を優先します。

## 配置ルール

- 複数の図種にまたがる共通ルールは `docs/instruction/visualization.md` に置く。
- 対応するSkillがない図種固有の作成ルールは `docs/visualization/figures/` で図種ごとに1ファイルへ分ける。
- 図種別ガイドには、その図種を作ると決めた後の実装と確認事項を書く。
- 対応するSkillがある図種では、API固有の実装例を複製せず、Skill名と適用範囲だけをこの索引に残す。
- どの図種を選ぶか、どのような場合に作るかの判断は `docs/instruction/visualization.md` 側に置く。
- 特定プロジェクトや特定図だけの一回限りの点検結果は、そのプロジェクトで定めた作業メモへ置く。

## 既存Skill

- `ggbipartite-visualization`: 二者ネットワーク、および一つまたは二つの系統樹を併置する二者ネットワーク
- `isotope-figure-workflow`: 同位体図の量、reference、panel比較を確定し、入力契約が一致する前処理・δ・ε・保存Skillへ案内する
- `isotope-plot-delta`: named-list契約を満たす準備済みデータから、動的軸を使う単一projectのdelta図を描く
- `isotope-plot-epsilon`: named-list契約を満たす準備済みデータから、動的軸を使う単一projectのenrichment factor図を描く
- `reproducible-bar-plot`: 棒、積み上げ棒、100%積み上げ棒の集計、分母、順序、凡例を再現可能に管理する
- `reproducible-jitter-plot`: jitterを使う点図の再現可能なseed、移動方向、移動幅、表示上の歪みの確認
- `reproducible-upset-plot`: 集合membership、intersectionの選択・順序・省略条件を明示するUpSet plot
- `save-publication-figure`: 完成済みのR図をprojectの出力契約で保存し、実出力を検証する
- `create-sciname-phylogeny`: 推定済みtreeから学名、support、scale barを備えた系統樹図を作成し、保存Skillへ渡す
- `unite-taxon-phylogeny`: UNITEを用いるITS taxon screeningから、出典・生態区分付きのfull／focused treeまでを扱う

## 既存ガイド

対応するSkillがない図種だけを `figures/` に置きます。系統樹の具体的手順は上記2つのSkillを正本とし、このテンプレートへ複製しません。
