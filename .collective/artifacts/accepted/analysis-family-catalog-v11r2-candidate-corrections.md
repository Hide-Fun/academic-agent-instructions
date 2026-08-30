# Atomic analysis v11r2 corrections

O061 changes exactly two v11 family contracts and preserves every provenance and reconciliation row:

- Remove the unsupported `resolve duplicates` claim from `occurrence-coordinate-point-preparation`; keep `duplicate_record_policy` unresolved and readiness-bound.
- Remove the unsupported diagnosis claim from `nested-random-intercept-binomial-count-model-analysis`; retain only the source-bound fit and Tukey-contrast stages. The diagnostic stage remains exclusively in `binomial-zero-inflation-diagnostic-audit`.

No operation summary, parameter fact, locator, lineage relation, question, readiness value, or other family field changed.

Exact row-level dispositions: `{"block":12,"correct":22,"merge":8,"split":79}`.
