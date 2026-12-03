---
name: rdna-phylogeny
description: SSU・ITS・LSUのアライメント、トリミング、連結と系統推定を選択・実行するときに使う。既存樹の作図だけには使わない。
---

# rDNA Phylogeny

## Input and method constraints

Treat SSU, ITS, and LSU as biologically distinct regions: never align concatenated SSU+ITS+LSU in one pass. Align and trim each region separately, then concatenate if needed and infer trees with IQ-TREE3 using partitions (`-m MFP` for single-region, `-m MFP+MERGE` with a partition file for concatenated analyses).

- Resolve regions from confirmed input, annotations, or existing project records. Ask only when unresolved region identity or boundaries affect the analysis. Continue read-only inspection and environment discovery while waiting.
- Check both `PATH` and named `conda`/`mamba` environments before concluding MAFFT, PRANK, ClipKIT, trimAl, or IQ-TREE3 is unavailable. In reports, state only the tool/version/environment actually used (omit the full list of checked environments).

## Method defaults

Start with the closest row. Document departures based on the dataset or a confirmed project decision.

| Input or condition | Recommended pipeline |
| --- | --- |
| SSU or conserved LSU (similar lengths, close taxa) | MAFFT L-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| SSU or LSU with distant taxa, D1/D2, expansion segments, partials, or large length gaps | MAFFT E-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS, ordinary indel-rich spacer dataset | PRANK `-F` -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS when PRANK is avoided/unstable/too slow, or speed/reproducibility is prioritized | MAFFT E-INS-i -> ClipKIT smart-gap -> IQ-TREE3 |
| ITS among very close taxa with few indels | Compare MAFFT L-INS-i as a sensitivity check |
| SSU + ITS + LSU combined | Region-wise align & trim -> concatenate -> IQ-TREE3 partition (`-m MFP+MERGE`) |

## References and Caveats

- Method & sensitivity details: [references/method-selection.md](references/method-selection.md)
- Executable CLI patterns: [references/command-examples.md](references/command-examples.md)
- English Methods prose & execution report format: [references/reporting.md](references/reporting.md)

Key caveats to surface when relevant: PRANK is guide-tree sensitive; strong trimming after PRANK erases the indel structure PRANK preserves; higher bootstrap/SH-aLRT support does not automatically mean better biological signal; clades recovered under only one alignment strategy should be treated as provisional.
