# Reporting and Methods Prose

- **Concise pipeline answer**: Give only the region-by-region pipeline (`SSU: MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3`, etc.).
- **English Methods draft**: Describe **only** the selected optimal/recommended pipeline and tree. Omit sensitivity-analysis aligners, alternative trimming, or non-recommended trees unless supplementary/sensitivity methods are explicitly requested.

Default Methods example:

```text
SSU and LSU sequences were aligned using MAFFT L-INS-i, whereas ITS sequences were aligned using PRANK with the -F option to account for indel-rich spacer regions. Alignments were lightly trimmed using ClipKIT in smart-gap mode. Phylogenetic trees were inferred with IQ-TREE3 using ModelFinder, 1,000 ultrafast bootstrap replicates, and 1,000 SH-aLRT replicates. For concatenated analyses, SSU, ITS, and LSU were treated as separate partitions.
```

- **Execution / reproducibility report (Japanese Markdown)**: Include only applicable sections (no empty placeholder tables):
  1. 解析概要・入力配列（領域確認状況、配列数、長さ範囲、partial配列の有無）
  2. 選択パイプラインと実行コマンド（実際に使用したソフトウェア・版・PATH/環境名のみ記載）
  3. 整列・トリミング長とIQ-TREE3設定（保持サイト数、最適モデル、partition設定）
  4. 結果要約・感度比較・批判的評価（主要クレード支持率、整列/トリミング感受性、partial/outgroupの影響、出力ファイル一覧）
