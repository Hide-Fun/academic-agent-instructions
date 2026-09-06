---
name: community-data-preparation
description: Prepare community counts, binary presence records or feature labels through separately selected operations. Use for long-to-wide count tables with aligned metadata, positive-count presence encoding, or annotation-based feature renaming; do not infer a mandatory pipeline or alter counts during renaming.
---

# Community data preparation

Choose only the requested operation. Read its workflow and paired parameters; the three modes have different input and output shapes.

| Mode | Input and result | Workflow | Parameters |
| --- | --- | --- | --- |
| `count-matrix` | Long counts to ordered sample-by-feature counts plus aligned metadata; remove zero-total features as specified | [Workflow](references/modes/count-matrix/data_preprocessing_workflow.md) | [Parameters](references/modes/count-matrix/data_preprocessing_params.json) |
| `presence-absence` | Wide feature counts to long records with positive counts encoded as presence | [Workflow](references/modes/presence-absence/data_preprocessing_workflow.md) | [Parameters](references/modes/presence-absence/data_preprocessing_params.json) |
| `feature-labels` | Supplied annotation and community table to an explicit identifier/label map and renamed feature columns | [Workflow](references/modes/feature-labels/data_preprocessing_workflow.md) | [Parameters](references/modes/feature-labels/data_preprocessing_params.json) |

## Workflow

1. Establish input roles, observation keys, feature columns and requested output shape from actual inputs. Reuse existing user decisions for unchanged data.
2. Resolve the selected mode's nullable bindings, invalid-count policy, duplicate/key conditions, missingness and label collisions before dependent transformations. Do not silently impute, deduplicate or aggregate to make a contract pass.
3. Apply only the selected ordered transformations in reproducible project code. For multiple requested operations, explicitly map each output to the next input; do not assume that long presence records are a wide matrix.
4. Validate row/feature identity, metadata alignment and transformation-specific invariants. Count preparation preserves retained values; presence encoding uses `count > 0` and does not silently turn missing counts into absence. Renaming preserves all data values and non-feature names, and requires a collision policy because the source provides no collision audit.
5. Return the requested tables and, for renaming, the traceable map. Report removed zero-total features or unresolved input conditions when applicable.

Inference, plotting, file export, acquisition and environment installation are outside these contracts. The references are procedure specifications, not a bundled numerical runner. Each mode retains its source provenance and out-of-scope module records for maintenance without making those modules executable work.
