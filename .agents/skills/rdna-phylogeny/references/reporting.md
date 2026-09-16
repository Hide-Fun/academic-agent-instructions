## Output Patterns

For a concise answer, give the pipeline only:

```text
SSU: MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3
ITS: PRANK -F -> ClipKIT smart-gap -> IQ-TREE3
LSU: MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3
```

For a command request, provide executable command blocks and adapt file names to the user's input when possible.

For a Methods request, write concise English prose based only on the selected optimal/recommended analysis and tree. If sensitivity analyses were run, do not include alternative aligners, trimming methods, or non-recommended trees in the Methods draft unless the user explicitly asks for sensitivity-analysis methods or full supplementary methods. Sensitivity analyses should be described separately in results, caveats, or a sensitivity-analysis section.

For the default optimal workflow, provide prose similar to:

```text
SSU and LSU sequences were aligned using MAFFT L-INS-i, whereas ITS sequences were aligned using PRANK with the -F option to account for indel-rich spacer regions. Alignments were lightly trimmed using ClipKIT in smart-gap mode. Phylogenetic trees were inferred with IQ-TREE3 using ModelFinder, 1,000 ultrafast bootstrap replicates, and 1,000 SH-aLRT replicates. For concatenated analyses, SSU, ITS, and LSU were treated as separate partitions.
```

For an execution report, reproducibility report, analysis log, or result summary request, output a Japanese Markdown report. Use only relevant sections of the optional template below; identify material unknowns without filling irrelevant empty fields. Keep command lines, model names, file paths, software names, and formal Methods prose in their original language when needed, but write section headings, interpretation, caveats, and conclusions in Japanese.

````markdown
# rDNA 系統推定 実行レポート

## 1. 解析概要

- プロジェクト:
- 実行日:
- 目的:
- データセット種別: SSU / ITS / LSU / rDNA 連結
- 領域確認: ユーザー確認済み / 確認待ち / 未確認で実行不可
- 領域推定根拠:
- 解析レベル: 予備解析 / 論文用
- 主な問い:

## 2. 入力データ

| 領域 | 入力ファイル | 配列数 | 長さ範囲 | partial 配列 | 備考 |
|---|---:|---:|---:|---:|---|
| SSU |  |  |  | yes/no |  |
| ITS |  |  |  | yes/no |  |
| LSU |  |  |  | yes/no |  |

## 3. パイプライン選択

| 領域 | アライメント法 | トリミング | 選択理由 |
|---|---|---|---|
| SSU | MAFFT L-INS-i / E-INS-i | ClipKIT smart-gap |  |
| ITS | PRANK -F / MAFFT E-INS-i | ClipKIT smart-gap |  |
| LSU | MAFFT L-INS-i / E-INS-i | ClipKIT smart-gap |  |

判断メモ:

- SSU、ITS、LSU は保存性、indel 頻度、長さ変異が異なるため、領域別にアライメントした。
- 連結解析を行った場合は、SSU、ITS、LSU を別 partition として扱った。

## 4. 実行コマンド

```bash
# アライメント

# トリミング

# 系統樹推定
```

## 5. アライメントとトリミングの要約

| 領域 | raw alignment 長 | trimming 後の長さ | 保持 sites | 主な懸念 |
|---|---:|---:|---:|---|
| SSU |  |  |  |  |
| ITS |  |  |  |  |
| LSU |  |  |  |  |

## 6. IQ-TREE3 設定

- 解析タイプ: 単一領域 / partition 付き連結解析
- モデル設定: MFP / MFP+MERGE
- support 指標: UFBoot 1000, SH-aLRT 1000
- partition file:
- prefix:
- ソフトウェアバージョン:
- ソフトウェア探索: PATH / conda / mamba（使用したソフトウェアと検出場所のみ。確認した環境一覧は不要）

## 7. 結果要約

- 主な tree file:
- 最適モデル:
- 強く支持された主要 clade:
- support が弱い、または不安定な node:
- outgroup の挙動:

## 8. 感度分析

| 比較 | topology は変化したか | support は変化したか | 解釈 |
|---|---|---|---|
| PRANK raw vs PRANK + ClipKIT |  |  |  |
| PRANK vs MAFFT E-INS-i |  |  |  |
| L-INS-i vs E-INS-i |  |  |  |

## 9. 批判的評価

- alignment strategy への感受性:
- trimming への感受性:
- taxon sampling の限界:
- partial sequence の影響:
- outgroup に関する懸念:
- 高い support が頑健な signal を反映しているのか、alignment/trimming 由来の artifact である可能性:

## 10. 再現性に必要なファイル

| ファイル種別 | パス |
|---|---|
| Input FASTA |  |
| Aligned FASTA |  |
| Trimmed FASTA |  |
| Partition file |  |
| IQ-TREE log |  |
| Tree file |  |

## 11. Methods 草稿（最適解析のみ）

推奨 tree / 最適解析に使った alignment、trimming、IQ-TREE 設定のみを記述する。感度分析で実行した代替 aligner、代替 trimming、非推奨 tree はここには含めない。

SSU and LSU sequences were aligned using MAFFT L-INS-i, whereas ITS sequences were aligned using PRANK with the -F option to account for indel-rich spacer regions. Alignments were lightly trimmed using ClipKIT in smart-gap mode. Phylogenetic trees were inferred with IQ-TREE3 using ModelFinder, 1,000 ultrafast bootstrap replicates, and 1,000 SH-aLRT replicates. For concatenated analyses, SSU, ITS, and LSU were treated as separate partitions.

## 12. 結論

- 推奨 tree:
- 信頼度: 高 / 中 / 低
- 信頼度判断の主な理由:
- 残る caveat:
````

For a critical review or interpretation request, explicitly discuss:

- Whether the alignment method is appropriate for the region and taxon depth.
- Whether trimming may remove true indel signal or retain non-homologous noise.
- Whether high support values may be an artifact of over-trimming, model choice, or alignment-sensitive sites.
- Whether topology changes across aligners or trimming strategies make the conclusion alignment-sensitive.

