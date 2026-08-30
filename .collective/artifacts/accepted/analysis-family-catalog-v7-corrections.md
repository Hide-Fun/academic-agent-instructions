# Analysis family catalog v7 correction ledger

1. Replaced the `accession-scientific-name-label-preparation` reuse row with the actual comparison: source lines 63-79 construct display labels from taxonomy/accession metadata, whereas `create-sciname-phylogeny` lines 38-42 only clean and style existing tree labels. Gates 2-5 fail, so the family remains `create_new` / `not_reusable`.
2. Isolated `op-bafcbf1699ae4763` as blocked constants-only lineage. Because it was the only variant, removed `evidence-record-matrix-preparation` from both catalog and reuse audit.
3. Reduced `op-4945ee91687f81e8` to its source-fixed `D > ? > 1 > M` categorical priority and `1` fallback, removing all inherited ordination questions without inventing replacements.
4. Narrowed `op-f116d79ad50f969d` to the I/O-free validation core at lines 50-93. The source-fixed schema, vocabulary, uniqueness, comparator-role, formal-VTX, and required-field rules are recorded; fixed-path input and report printing are excluded. Inherited ordination questions were replaced by one vocabulary-applicability decision.

No source analysis, model, plot, pipeline, download, network operation, or source-repository write was executed.
