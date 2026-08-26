# Report fields

Each compliance finding contains:

- `id`
- `category`
- `status`
- `rule_strength`
- `verification_state`
- `confirmation_owner`
- `requirement`
- `location`
- `observed`
- `required_action`
- `source_url`
- `evidence`
- `notes`

Completion is allowed only when:

- every `MUST` item is verified and passes or is not applicable;
- all manuscript references resolve to real files;
- every submitted supplementary file is cited;
- CSV/workbook round-trip verification passes;
- provenance and column definitions are present;
- format compliance and editorial/scientific risk are reported separately.
