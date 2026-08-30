# PREP/VIZ locator-boundary audit v7

This report is generated deterministically from v7 provenance and read-only source text.

## Disposition

`RECONCILE` — risk rows classified as `block_unresolved`, `split_locator`, or `replace_locator` must be reconciled before manifest authoring.

## Deterministic roster

- Eligible create-new PREP/VIZ provenance rows: 272
- Broad I/O/save/device/output token locators: 164
- R delimiter-boundary risk locators: 93
- Union roster rows (one per operation): 197
- Classification counts: `{'block_unresolved': 165, 'clean_non_io_token': 30, 'replace_locator': 1, 'split_locator': 1}`

The broad token scan is deliberately recall-oriented. A token is not treated as executable I/O unless the independent executable-call signature also matches a non-comment line. `clean_non_io_token` therefore records a classified false positive, not an omitted hit. R boundary risk uses quote/comment-stripped delimiter balance plus negative-prefix detection.

## Explicit corrections

- `op-04c391e6d9a181ce`: `split_operation` into `op-04c391e6d9a181ce-a` (583-589, matrix reshaping) and `op-04c391e6d9a181ce-b` (597-608, metadata/count partition and nonzero filtering). Lines 591-595 are executable export and are excluded.
- `op-14059dccd7ee84b7`: replace 148-161 with 152-187. This removes the closing lines of the upstream PREP expression, completes the plot assignment, and stops before `ggsave()`.

## Scope and limits

No source code was imported or executed. `block_unresolved` is conservative: it means this static roster does not establish a complete I/O-free replacement, not that no such replacement exists. The TSV preserves the whole-file SHA-256, exact current bounds, short line evidence, and explicit proposal for every roster row.
Source repositories remained read-only.
