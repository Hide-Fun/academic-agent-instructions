# rDNA method selection

Use when choosing an aligner, trimming policy or requested sensitivity comparison. Defaults are recommendations within the confirmed region, not authorization to expand the analysis.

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
