# Operation/module semantic audit v7 summary

## Disposition

`RECONCILE`

The audit covers all 360 `create_new` operations and all 137 `create_new` families. It is a static semantic gate, not evidence that original analyses were executed. Rows marked `confirmed` passed the conservative source-token, locator-boundary, and question-category checks; `reconcile` and `block` rows must not be converted into production manifests without the row-specific correction or review.

## Coverage and status

- Operations: 360; status counts: `{"block":26,"confirmed":131,"correct":2,"reconcile":201}`
- Families: 137; status counts: `{"block":18,"confirmed":10,"correct":1,"reconcile":108}`
- Proposed operation actions: `{"block_pending_module_reconciliation":26,"correct":1,"reconcile_locator":167,"reconcile_questions":15,"retain":150,"split_operation":1}`
- Operations with unresolved review requirements: 227
- Families with unresolved review requirements: 126

## Independently resolved high-impact rows

- `op-4945ee91687f81e8` remains PREP. `vtx_from_amf/scripts/visualize_long_table.py:167-176` implements only the fixed evidence-code priority `D > ? > 1 > M`, with `1` as the empty-set fallback. It has no rendering responsibility and needs no author question.
- `community-visualization-data-preparation` is corrected to that categorical aggregation contract. Rendering, layers, scales, grouping, and annotation language is rejected.
- `op-14059dccd7ee84b7` remains VIZ but is narrowed to the complete plotting expression at `ecology_of_sambuscus/script/fruit_rate.R:152-187`. The upstream label mutation and downstream `ggsave()` are excluded. Statistical-design questions are replaced by VIZ-specific role/order/label questions.
- `op-04c391e6d9a181ce` must split into `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:583-589` and `:597-608`; the intervening `write_excel_csv()` at lines 591-595 is excluded.

## Gate semantics

- `confirmed` means the current row has an own-module source signal, no detected file-I/O boundary, balanced static delimiters, and no known cross-module or multi-decision question contradiction.
- `correct` means the table contains a deterministic, source-supported correction.
- `reconcile` means the row has a locator, generic-contract, question-atomization, or static-support issue that cannot be corrected safely without targeted semantic review.
- `block` means current module ownership or family composition is contradicted strongly enough that manifest generation must stop.
- Token absence is not evidence of semantic absence. The tables therefore preserve `review_required` states instead of guessing scientific meaning.

## Reproducibility

- `operation-module-semantic-audit-v7.tsv` SHA-256: `a2380611d8732f0a6f15e1dd316ab27077b52ca7598f05af5988f2d8196a331c`
- `family-semantic-corrections-v7.tsv` SHA-256: `4731f6a6fa8fa30d437b5fef86b7c51625ceefd46bfdb2e66f462a79ec8112e8`
- Source files were read as bytes, checked against v7 whole-file SHA-256 values, and sliced only after validating 1-based line bounds.
- Original analysis, model, plotting, pipeline, download, and network code was not imported or executed.
