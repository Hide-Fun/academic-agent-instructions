# Analysis family catalog v5 correction ledger

1. Split the comparison source into FASTA conversion (12-22), FASTA comparison (24), tabular comparison (26-34), and count totals (36-38).
2. Corrected spatial-track semantics to filename-regex selection and explicitly removed any record-level date-filter claim.
3. Removed all EvidentialGene identity/coverage assertions; only NCPU=100, MAXMEM=500000, and idprefix=OpEVm are source-fixed.
4. Reclassified UMAP computation at line 210 as STAT, split metadata normalization/join at 212-218 as PREP, and blocked the PREP/VIZ/STAT family pending UMAP design choices.
5. Split temporal-turnover preprocessing into presence-absence conversion (48-56), richness extrema (58-59), label-map construction (63-66), and actual renaming (68-70).
6. Split fungal metadata assembly (47-58) from kingdom aggregation (66-69) and omitted I/O-only lines 60-61.
7. Split camera outlier identification (271-284) from exact anti-join removal (286-290). The duplicate initial source-unit is retained as a blocked lineage alias and does not duplicate a catalog variant.
8. Normalized all five excluded rows to empty parameters/questions and a generic classification-only summary; none supplies workflow facts.

Static locators establish implemented operations, not scientific fitness for a new dataset. No original analysis, model, plot, pipeline, download, or network operation was executed.
