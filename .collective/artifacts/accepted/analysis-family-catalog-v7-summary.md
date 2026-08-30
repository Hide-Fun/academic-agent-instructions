# Analysis family catalog v7 summary

Catalog v7 contains 137 source-supported create-new families linked to 415 provenance rows and 137 five-gate personal-Skill reuse decisions.

## Counts and hashes

- Source-unit roles: {'primary': 370, 'split_component': 42, 'synthetic_addition': 3}
- Provenance actions: {'blocked_unresolved': 50, 'create_new': 360, 'excluded_nonanalysis': 5}
- Catalog actions: {'create_new': 137}
- Execution readiness: {'blocked': 34, 'ready': 2, 'review_required': 101}
- Provenance SHA-256: `c59812d570cfc5b2abe05d3c025efc5e3806597b7defb192eaa795b07935cfed`
- Catalog SHA-256: `bae83a18ed62433da11c311bb77bc3e368212fdc6021fd695bf03e2561ae2ad3`
- Reuse-audit SHA-256: `0d3c3844e261c532dc9feb6aa5fc408d78ea62597d920fdc1944e4ab9faa225f`

## Evidence and claim proposals

- Evidence: v7 validator PASS proving 370 primary and 3 synthetic source-unit coverage, static path/hash/line validity, split lineage, canonical JSON, catalog/provenance parity, blocked/excluded isolation, operation-specific VTX question isolation, and exact reuse-audit/create-new family equality.
- Evidence: deterministic rebuild into an empty temporary directory is byte-identical for all six accepted v7 artifacts.
- Claim: the constants-only matrix lineage is blocked and its unsupported sole-variant family is absent from catalog and audit.
- Claim: all retained VTX variants now expose only operation-specific parameters and questions, with the dataset validator bounded to its I/O-free core.
