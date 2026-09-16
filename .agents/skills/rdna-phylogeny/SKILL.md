---
name: rdna-phylogeny
description: SSU・ITS・LSUのアライメント、トリミング、連結と系統推定を選択・実行するときに使う。既存樹の作図だけには使わない。
---

# rDNA Phylogeny

## Core Rule

Treat SSU, ITS, and LSU as biologically different regions. Do not recommend aligning concatenated SSU+ITS+LSU in one pass. Align and trim each region separately, then concatenate if needed and infer trees with IQ-TREE3 using partitions.

Before choosing or running a pipeline, check whether the user has already identified the rDNA region for the same input. Reuse that explicit statement or recorded confirmation; do not ask again for an unchanged input and region. Bind the decision to the input identity and region/concatenation structure. If either changes, resolve only the changed or uncertain parts before region-specific execution.

If the region is still unresolved, ask whether the data are SSU, ITS, ITS1, 5.8S, ITS2, LSU, D1/D2, concatenated SSU+ITS+LSU, or unknown. File contents, filenames, or metadata can support a tentative inference but do not substitute for the user's explicit region decision. Continue authorized input inspection and tool discovery while the dependent region-specific steps are on hold.

Before concluding that required tools are unavailable, check both the active PATH and conda/mamba environments. Software such as MAFFT, PRANK, ClipKIT, trimAl, and IQ-TREE3 may be installed inside named environments even when it is not visible in the current shell.

When writing execution reports, do not include a full list of conda/mamba environments that were checked. Report only the software actually used, its version when available, and whether it came from PATH or a specific conda/mamba environment.

Default combined workflow:

```text
SSU: MAFFT L-INS-i -> ClipKIT smart-gap
ITS: PRANK -F -> ClipKIT smart-gap
LSU: MAFFT L-INS-i -> ClipKIT smart-gap
then concatenate -> IQ-TREE3 partition model
```

Use `-m MFP` for single-region analyses. Use `-m MFP+MERGE` with a partition file for concatenated analyses.

## Decision Table

| Input or condition | Recommended pipeline |
| --- | --- |
| SSU, ordinary conserved dataset | MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| SSU with distant taxa, long variable regions, partial sequences, or distant outgroup | MAFFT E-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS, ordinary indel-rich spacer dataset | PRANK -F -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS when PRANK is avoided, unstable, too slow, or reproducibility/speed is prioritized | MAFFT E-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS among very close taxa with small length differences and few indels | Compare MAFFT L-INS-i as a sensitivity analysis |
| LSU, conserved or ordinary LSU dataset | MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| LSU containing D1/D2, expansion segments, many variable regions, large length differences, partials, or distant taxa | MAFFT E-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| SSU+ITS+LSU | Region-wise alignment and trimming -> concatenate -> IQ-TREE3 partition model |

## Aligner Choice

Prefer MAFFT L-INS-i for conserved regions with similar sequence lengths: SSU, 5.8S, conserved LSU, and close-taxon datasets with few large indels.

Prefer MAFFT E-INS-i for regions with long gaps, large unalignable blocks, partial/full-length mixtures, distant taxa, D1/D2, LSU expansion segments, or ITS when PRANK is not used.

Prefer PRANK `-F` for ITS and other indel-rich spacer regions when preserving insertion/deletion structure matters. Note that PRANK is guide-tree sensitive; treat clades recovered only under PRANK as alignment-sensitive unless corroborated by MAFFT E-INS-i or other evidence.

## Trimming Choice

Use ClipKIT `smart-gap` as the default light trimming method for rDNA. It is usually easier to justify than strict trimming because it reduces obvious gap-dominated noise without automatically discarding most indel-rich signal.

After PRANK, avoid strong trimming. Rank options as:

```text
1. PRANK raw
2. PRANK + ClipKIT smart-gap
3. PRANK + trimAl gappyout
```

Avoid trimAl `strict` and `strictplus` as primary rDNA analyses, especially for ITS. If trimAl is used as a comparison, prefer `gappyout` and treat it as a sensitivity analysis rather than the default.

## 実行例

実行コマンドを作る場合だけ[環境探索とコマンド例](references/command-examples.md)を参照する。実在する入力・ツール・出力先に合わせる。

## Sensitivity Analysis

For publication-grade or consequential conclusions, recommend a minimal sensitivity analysis instead of a single topology.

ITS:

```text
PRANK raw
PRANK + ClipKIT smart-gap
MAFFT E-INS-i raw
MAFFT E-INS-i + ClipKIT smart-gap
```

SSU or LSU:

```text
MAFFT L-INS-i + ClipKIT smart-gap
MAFFT E-INS-i + ClipKIT smart-gap
```

When the user asks for "only the best" or a rapid preliminary analysis, provide the default recommendation first and mention sensitivity analysis only briefly as a caveat.

## 成果と完了

提案なら入力領域に合う方法と理由、実行なら再現可能なコマンド・樹・ログとその限界を返す。Methodsや詳しい実行報告を求められた場合だけ[報告例](references/reporting.md)を使い、無関係な空欄や節は作らない。許可済みの解析は結果確認と必要な修正まで進め、追加の感度分析を機械的に反復しない。

## Critical Caveats

Always surface relevant caveats without overstating them:

- PRANK often suits ITS, but it is guide-tree dependent.
- Strong trimming after PRANK may remove the indel structure PRANK was chosen to preserve.
- Increased bootstrap or SH-aLRT support does not automatically imply better biological signal.
- A clade supported only by one alignment strategy should be treated as provisional.
- Region-wise alignment is usually more defensible than one-pass rDNA concatenated alignment.
