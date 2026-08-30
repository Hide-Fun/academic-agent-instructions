# Independent visualization review (O076)

Disposition: RECONCILE_VIZ. All13 manifests,17 active source blocks and119 atomic steps were inspected. Source hashes/bounds, in-memory generator schema checks, semantic manifest/roster checks and all236 unresolved-null/question pairs passed. All56 author_input_ref values resolved to null decisions; three semantic nulls were separately declared. No files, temporary files, source analysis, drawing helpers or plots were written/executed by the reviewer.

## Confirmed input-contract defect

Medium severity: three isotope label inputs omit the group column shared with the base plot mapping. The label layer replaces x/y/label mapping but does not remove the source's group aesthetic. Its separate input contract must preserve the base group binding and the source's shared group/text column relation.

- `dynamic-limit-isotope-delta-visualization`: `isotope20250227/script/analysis.R:384,388-391,414-417` uses the same label column for base grouping and the separate text input.
- `seasonal-isotope-delta-visualization`: `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:256,269-282,313,326-339` has the same shared-column relationship.
- `seasonal-isotope-epsilon-visualization`: the same source at `370,383-395,427,440-452` has the same relationship.

The manifests required only label_x, label_y and label_text in those inputs. A future input satisfying that incomplete contract could lack the inherited grouping column. Actual drawing failure was not tested and is not claimed.

Minimum correction: add the label group role/binding, require equality with the base group column and the shared label-text column, and add the corresponding structured null questions. Do not introduce a source-absent inherit.aes=FALSE argument.

## Confirmed and refuted concerns

All13 family/source mappings were checked. Dynamic delta singletons precede labels and epsilon singletons follow them; ratio0.65 was retained without importing existing fixed-axis ratio0.6. Seasonal plots have two isotope axes; only the first delta alternative declares fill limits/breaks/drop=false. The NMDS no-leader alternative omits leader segments. UMAP alternatives and two-row composition alternatives are not serialized. Named stat_summary drawing calls preserve their explicit widths without reimplementing helper internals. Data-derived log values, PCA labels, transition labels and seasonal selections are prepared inputs, not VIZ transformations.

## Unverified

Scientific validity, actual data suitability, successful rendering, helper internals, dynamic limit algorithms, supplied theme/plot components, public text-size choices, label overlap and clipping remain unverified. The three shared-column corrections require targeted independent recheck; structural success alone does not establish those semantics.
