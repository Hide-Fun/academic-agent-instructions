# Analysis family catalog v6 correction ledger

1. Isolated `op-0d608d4bd417c9e2` and `op-6de1907f0b10714e` as non-factual blocked lineage. The comparison family now contains only the four complete split components at lines 12-22, 24, 26-34, and 36-38.
2. Removed `portable waypoint date-window rule` from `op-315dadf584c4d2b9` and `spatial-track-preparation`; filename selection remains the literal `2025.+` regex and no record-date filter is asserted.
3. Narrowed `op-4dde89e7853fddce` to the atomic EvidentialGene invocation at line 163. Only `NCPU=100`, `MAXMEM=500000`, `-logfile`, and `-debug` are invocation parameters; concatenation, moves, publication-set conversion, tx2gene generation, and `idprefix` are excluded. Unrelated inherited questions were removed, leaving only the accepted redundancy-reduction policy.
4. Isolated unsupported `op-0e4ea9c510a9beed` as blocked. Also isolated `op-c1b4aa8584cf2e9e`: lines 311-315 do not close the `mutate()` call, while the complete call includes the write at line 316, so no complete I/O-free atomic locator exists.
5. Added a deterministic one-row-per-final-create-new-family reuse audit against current personal `.agents/skills` contracts. All five packaging gates are explicit; no v6 family passes all five, so no reuse action is asserted.

Static locators establish implemented operations, not scientific fitness for a new dataset. No source analysis, model, plot, pipeline, download, network operation, or source-repository write was executed.
