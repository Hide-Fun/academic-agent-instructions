# Visualization manifest authoring (O029 with O074)

All 13 visualization families have explicit prepared-input specifications: 17 active source blocks, 119 atomic drawing/branch steps and 236 structured author questions. The eight-family O074 shard contributes 70 steps/89 questions; the five isotope/NMDS families contribute 49 steps/147 questions.

## Validation performed

- All 13 manifests pass generator `--check-manifest`, including temporary rendered-package validation.
- Per-manifest semantic checks and the merged visualization roster pass with no diagnostics.
- All 13 distinct source file hashes match their fixed provenance.
- Two builds of the complex shard and repeated combined-roster assembly yield the same 13-manifest set digest and roster hash.
- All 36 explicit author_input_ref references in the complex shard resolve to existing null decisions.

Manifest-set digest: `546bbcb67f65e7127bff6fab205ba8b1a4e16da516b5debe32cc2fe2656d8064`, using sorted filename + NUL + raw SHA256(content) + LF before a final SHA256.

Merged roster SHA256: `e523c157cceca5b11b98e381785594e114ce7839c8be0ecb7774d413aa6cbe9b`.

## Preserved distinctions

- Dynamic delta singletons precede labels; dynamic epsilon singletons follow labels. Both preserve the explicit limit-helper ratio 0.65; no fixed-axis settings are borrowed from existing isotope Skills.
- Seasonal isotope inputs remain bivariate isotope coordinates after upstream season selection. Only the first delta alternative specifies fill limits, breaks and drop false; no such defaults are added to other alternatives.
- NMDS leader-line and no-leader branches remain distinct. Prepared hulls, coordinates and labels are never recomputed inside visualization.
- The remaining families preserve explicit layer order, arguments, themes, scales, facets and composition branches. Named drawing helpers such as stat_summary are retained as one call, not reimplemented internally.
- Source-local labels, group values, palettes, unavailable helper contents and public text-size choices remain author questions. Source data transformations are input preconditions and upstream rules, not VIZ steps.

No source analysis, helper, model or plot was executed. Scientific adequacy, missing-row behavior, helper internals, label overlap and clipping remain unverified. Author-side static checks are not independent acceptance; O076/O031 must review before generation.
