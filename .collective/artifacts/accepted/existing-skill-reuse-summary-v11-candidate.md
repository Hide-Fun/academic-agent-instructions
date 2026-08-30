# Current-contract existing-Skill reuse audit v11

O055 uses the independently accepted v11r3 candidate; all decisions are static contract adjudications, not source execution.

- Families: 66; current personal Skills: 27; exact Cartesian pairs: 1782.
- Active operations: 90; total provenance rows: 453.
- Explicit plausible pairs: 13 across 11 families; nonplausible pairs: 1769.
- No-plausible-candidate families: 55; strongest candidate is none with empty selected hashes.
- Family decisions: create_new=66; reuse_existing=0; extend_existing=0.
- Every first fail short-circuits all later gates; partial never establishes reuse.
- Statistical runner accepts a nonempty unique subset of d13c/d15n/e13c/e15n; mandatory-all-four is not a rejection premise.
- Seasonal delta/epsilon views are bivariate carbon-versus-nitrogen; univariate geometry is not a rejection premise.
- Proposed branch names in rejection explanations are not implemented or approved extensions.

## Input bindings

- `analysis-family-catalog-v11r3-candidate.tsv`: `05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561`
- `analysis-operation-provenance-v11r3-candidate.tsv`: `32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d`
- `skill-packaging-contract.md`: `7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2`
- `analysis-family-catalog-v11r3-candidate-verification.md`: `61ddb7d4f0b70b44fd09c72fa2dce997a9866e77baa1e7a9a991f1c253b93c12`

## Output bindings

- `existing-skill-reuse-pair-matrix-v11.tsv`: `2a5add3201659456b08f3756111ff1d29879bc6a43e9874247fd4d29ed2a851a`
- `existing-skill-reuse-audit-v11-candidate.tsv`: `bc02dff05c494bb6df95f51f322272914d8b9fddd21908e95ad5d01ed5168a5d`
- `existing-skill-reuse-current-inventory-v11.json`: `8f906f0362fe19ac92b360e8df1ea3f3d46be33dd57c642dfdb6dc4d20a93af3`

## Hash recipes and limits

SHA256(concatenate for every regular file sorted by relative POSIX path: UTF8(path), NUL, raw SHA256(file bytes), LF). Reject all symlinks; include every regular file, no exclusions; no mode/mtime/absolute path.

SHA256(UTF8(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(comma,colon))))

All current Skill triggers and whole-file bundle hashes are bound in the inventory. Every matrix row cites the current catalog row and current Skill trigger; plausible gates add current implementation citations. Historical operation IDs remain valid identifiers and are not references to superseded audits.

The complete explicit scope inventory determines plausible intents; no token overlap, file-name heuristic, old audit verdict, or alphabetical tie-break is used. The two multi-candidate phylogeny families prefer select-phylogeny-sequences because its supplied-record/selection intent is closer than the mandatory end-to-end ITS workflow; neither candidate is eligible.

Deterministic validation proves serialization, bindings, gate order and declared adjudication consistency, not biological correctness. O065 verified the source-bound candidate; a separate operation must independently verify this reuse interpretation. Author-input questions remain unresolved. No existing Skill, source analysis, deployment, workflow state or network service is modified.
