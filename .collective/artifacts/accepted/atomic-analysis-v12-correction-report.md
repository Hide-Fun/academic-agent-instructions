# O075 bounded source/module corrections — pending independent acceptance

This is the author’s correction and validation report, not independent verification. O073 identified three source-faithfulness defects. O075 changes only those three manifests and their statistics-roster entries, and adds a derived v12 ledger, amendment evidence, baseline snapshot and deterministic builder/validator. Frozen v11 files, the old O028 report, other authors’ manifests, source analyses and existing Skills are not modified.

## Exact corrections

| Family | Correction | PREP steps | STAT steps | Unresolved questions |
|---|---|---:|---:|---:|
| poisson-mixed-count-model-analysis | The source calls `poisson()` at line 153 without a link argument. Remove explicit `log`; retain `design_parameters.link: null`, one author question and one blocker. | 0 | 7 | 13 |
| binomial-zero-inflation-diagnostic-audit | Source 163–166 remains STAT residual simulation/zero-inflation testing; source 169–177 becomes PREP rate calculation, classification and grouped counting. | 3 | 2 | 10 |
| two-group-welch-audit | Source 48–55 and 62–75 becomes PREP filtering, factor ordering, descriptive group summaries and extraction of the two group means; source 57–60 and 77–104 remains STAT test, ordered mean difference and audit assembly. | 4 | 3 | 7 |

All three statistical modules remain blocked. Zero-rate input-policy questions move to their PREP owner without duplication or resolution. Welch ordered-pair selection is now a separate PREP decision from STAT comparison-family identity/scope. Source scientific intent, count arithmetic, group-summary statistics, mean-difference direction and declared uncertainty extraction are preserved. No package defaults were queried or supplied.

Zero-rate PREP materializes the actual rate/class intermediate as `analysis_ready_data`, then the descriptive `zero_rate_counts`. Both shapes match the corresponding STAT input contracts, but neither is a computational input to DHARMa: the supplied fitted model is. The source places the independent observed-data branch after the diagnostic calls. No artificial passthrough operation or count-to-DHARMa dependency is claimed.

Welch PREP exposes the filtered/factored `analysis_ready_data`, `welch_group_summary` and `ordered_group_means`. STAT accepts these identical roles/keys. The source sequence is filtering/factoring → test → descriptive summary/mean extraction → result assembly. PREP grouping describes the partial dependency on the shared sample; it does not claim the test result generates the descriptive means. The source `mean_a - mean_b` arithmetic remains in STAT result assembly. Standalone-versus-upper-longitudinal applicability remains unresolved; standalone Welch is not declared invalid.

## v12 ledger delta

- Families remain exactly 66, all `create_new`: PREP-only 31, STAT-only 20, VIZ-only 13, mixed `PREP/STAT` 2.
- Provenance changes from 453 to 457 rows: active 90 → 94; blocked 358 and excluded 5 remain unchanged. Active modules are PREP 43, STAT 34, VIZ 17.
- The three affected catalog rows alone are amended. The other 63 catalog rows, all unaffected provenance rows, all scientific family-intent strings and all original operation IDs are preserved.
- The old zero diagnostic ID `opv10-c3036f6ad64e822d` narrows to 163–166. New PREP child `opv12-a0fa727e46f9bc85` covers 169–177.
- The old Welch ID `op-f523415d70b94656` narrows to 57–60. New children are `opv12-6c9d34d5cb8dc8d6` (PREP 48–55), `opv12-ad251fe2fa8760be` (PREP 62–75), and `opv12-cba346dfd57ccbc5` (STAT 77–104).
- New child IDs derive deterministically from parent ID, module and line bounds. Parent lineage and bounds are explicit. The union of child bounds plus enumerated function-wrapper/comment/blank lines equals each original parent block, without overlap or lost analytical statements. The pre-existing diagnostic plot remains outside executable steps.
- All 177 source-file hashes and all row bounds were checked against local source files without executing them.

## Narrow reuse amendment

`existing-skill-reuse-pair-matrix-v12.tsv` is a derived, rebound copy of the original 27-Skill/1782-pair evidence matrix, not a claimed complete audit rerun. Exactly three affected family decisions were reassessed; the other 63 decisions and their gate evidence are inherited unchanged except for propagated artifact/row hash fields. There are still 13 plausible pairs overall, and no eligible reuse/extension candidate.

Poisson and supplied-binomial zero-inflation audit intents still have no matching callable baseline Skill. The one plausible Welch pairing, `isotope-statistical-processing`, still fails canonical-operation equivalence: its model/EMM/Tukey/CLD runner does not implement Welch unequal-variance inference. Its nonempty response-subset support is respected. Adding explicit descriptive PREP stages does not make `isotope-data-processing` equivalent, because that Skill performs isotope-reference normalization/enrichment and does not contain this inference contract.

The current 27-Skill baseline was checked: all 152 recorded files and bundle hashes remain unchanged. No existing Skill was modified or generated.

## Reproducible validation

```sh
python3 -B .collective/artifacts/accepted/validate-analysis-family-catalog-v12.py --check-current-baseline
```

The validator checks exact allowed parent deltas, source-block union, 66-family/94-operation closure, inherited reuse decisions, 1782-pair closure, all unresolved STAT design blocks, 177 source bindings, the three individual generator `--check-manifest` checks and the three-family semantic/roster shard. It also rejects 19 negative mutations: 14 artifact/table defects plus three missing experimental-unit question links and two inconsistent mixed-module handoff keys.

The deterministic builder is `build-analysis-family-catalog-v12.py`. Pure repeat rendering of the five derived artifacts is byte-identical; applying each of the three manifest corrections and the roster update again is content-identical. Authoring uses only explicit source semantics and static transformations.

`atomic-analysis-v12-authoring-baseline.json` records the O075-start manifest/roster hashes and preserved identity/provenance fields. The optional `--check-unaffected-manifests` compares the other 63 semantic hashes against that snapshot; it is not required after a separately authorized concurrent VIZ correction. O075’s writer only targets its three manifests and affected roster entries. The 19 other statistics-roster entries remain unchanged.

## Artifacts and hashes

| Artifact | SHA-256 |
|---|---|
| analysis-family-catalog-v12.tsv | `57b6a1d40e3fb8196c1af39bcdeea1473ce9f48bc615869d78ebc0a8fb93e3c4` |
| analysis-operation-provenance-v12.tsv | `51ebf74583857912f69d8526fcddcd3c6d280139293bcffca2a5823d3d1bba1f` |
| existing-skill-reuse-audit-v12.tsv | `281d7066d23cddf314bd0d006293b3a0711d9ed25f017f46507016879b8841ee` |
| existing-skill-reuse-pair-matrix-v12.tsv | `c7c9dbe84f5726699441723b390827c9757b868efac538f35d6a4d5231b6e9df` |
| analysis-family-amendment-v12.json | `0b61462f3f26bd8044e53389a3684a5ed746f79eb8319b83ea12aa7c73ac79f3` |
| atomic-analysis-v12-authoring-baseline.json | `7e3aed3ee7cca2f4e4cb411e5a5b605fb22ae931c6f69360e38449f24dfe4344` |

Corrected manifests remain under `atomic-analysis-manifests/`; their affected review entries remain in `atomic-analysis-review-statistics.json`. The builder, validator and this correction report are new files under the accepted-artifact directory.

## Pending acceptance and limits

No `analysis-family-catalog-v12-verification.md` is authored by O075. Independent review must supply that verification before the coordinator rebinds all 66 manifests. The three corrected manifests deliberately retain their v11 bindings meanwhile; v12 reuse-ledger verification hashes identify the parent v11 verification, not acceptance of this amendment. The validator allows only preserved parent bindings or exact v12 bindings once an independent v12 verification file exists.

Research design, engine runtime behavior, source execution adoption, model assumptions, estimates, tests and scientific reproducibility remain unverified. No research script, model, statistical test, source helper, plot, pipeline, network operation, persistent Skill package generation/deployment or commit was executed. Generator manifest checks use temporary contract rendering only.
