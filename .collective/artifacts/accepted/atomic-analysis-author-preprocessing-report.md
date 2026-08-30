# O027 PREP manifest authoring report

## Outcome and scope

Authored the 31 `module_scope=PREP`, `action=create_new` families in the frozen v11 catalog. Their 40 active provenance operations map to 156 observable PREP steps. There are 305 structured unresolved author decisions. VIZ and STAT remain nonapplicable with empty contracts and steps; STAT readiness is `not_applicable`.

The authored manifests are in `atomic-analysis-manifests/`. The independent shard roster is `atomic-analysis-review-preprocessing.json`, with all original nine review items per family completed, all six source-context issues retained and resolved to full existing manifest paths, and original collision metadata retained. This is semantic authoring acceptance, not permission to execute unresolved scientific decisions or final packaging acceptance. O031 remains the independent verification gate.

Read all 40 assigned active source blocks, across 23 distinct source files, without executing source code, analysis helpers, statistical fitting, drawing, pipelines, retrieval or network actions. Current complete-file SHA-256 values match the bound source evidence. Only this shard, its roster, this report and its uniquely named temporary author helper were changed. Shared rosters, catalogs, provenance tables, verification artifacts, runtime, scripts, skills and source repositories were not edited.

## Semantic decisions

- Split selection, arithmetic, reshape, aggregation, join, parsing and explicit audit operations. Share the identical richness aggregate needed by minimum and maximum rather than executing duplicate complete steps.
- Preserve source-specific numerical arguments, including the count denominator assumption 100, integrality tolerance `1e-6`, UniFrac alpha values, minimum tree overlap of two, the CLR all-value pseudocount, Cailliez score selection and source outgroup ranking target 4200. Applicability remains an author decision where scientific justification is unknown.
- Preserve explicit failure branches and warnings. PCoA is geometric preparation, not an inferential model: corrected-call failure and absent corrected scores have failure outputs, while raw diagnostic failure leaves raw diagnostic fields missing. Internal `ape::pcoa` calculations are not expanded.
- Keep source-absent key validation, count validity, duplicate handling, coordinate validity, parser internals and scientific admission policies as input obligations or unresolved contracts. They are not represented as completed source audits. Matrix/lookup keys in contracts specify admissible input identities, not observed uniqueness validation; unidentified record keys remain null.
- The total-count comparison contains only two helper conversions and two sums. It does not implement a difference, concordance test or tolerance decision. The structural comparison is only `waldo::compare`.
- The occurrence source filters missing latitude only. Longitude completeness, finite paired coordinates, ranges, duplicate handling and unique identity remain unresolved input obligations.
- The category-by-response preparation constructs symbolic response metadata and calls the explicit filtering-helper boundary only. Statistical fitting and the external analysis-helper contract remain outside PREP.
- The reference-record family has mutually exclusive `accession_header` and `taxonomy_path` branches. Branch choice is null; accession metadata is required only for the first branch. Undocumented helper internals remain unknown contracts.
- Current reuse audit and pair matrix support `create_new` for all 31 families. The two reference-selection families have specific near-match explanations against `select-phylogeny-sequences` and `unite-taxon-phylogeny`: supplied-record normalization and deterministic diversity-stratified selection do not match those existing canonical operations. No packaging-format difference is used as a reason to create a family.
- Removed local category/group values, species/site context, panel-style identifiers, paths and environment/I/O settings from executable specifications. Stable isotope identities remain. Source locators occur only in portable provenance.

All catalog author decisions remain represented. Compound marker/inclusion/clustering/authority and kingdom-denominator/unassigned questions were separated explicitly. Model-consumer and coordinate-context fields were renamed to preprocessing semantic meanings and documented in roster consolidation records; generic `context_decision` placeholders were removed rather than carried forward.

## Validation evidence

Reproduce the complete shard check from the repository root:

```bash
python3 -B .collective/artifacts/temporary/author_preprocessing_o027.py --validate
```

This runs the following exact structural/render command once for each assigned manifest:

```text
python3 -B scripts/generate-atomic-analysis-skill.py --manifest .collective/artifacts/accepted/atomic-analysis-manifests/<family>.json --check-manifest
```

Results: **31/31 exit 0**. The temporary generated package validators pass. The read-only semantic linter is imported and `validate_manifest` is called on each assigned family with its actual active rows, disallowed IDs and the four independently computed binding hashes; `validate_roster` is then called on this 31-family shard. Results: **0 diagnostics**. The check also verifies deterministic in-memory re-render against every stored manifest and roster, and verifies all **23 source hashes**.

Frozen bindings retained exactly:

| Binding | SHA-256 |
| --- | --- |
| catalog | `05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561` |
| operation provenance | `32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d` |
| packaging contract | `7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2` |
| verification | `babc0a0ee7e9128976df482d8af10ac74281a64346de38eb1d5b01092b7f64fe` |

Manifest shard digest: `f65d38aea7991fce37b7f8d56991c79af427773c2cb300a49e8b78c86feb02cb`.

Digest definition: sort families by name, concatenate `family + NUL + sha256(manifest_bytes) + LF`, then SHA-256 the UTF-8 concatenation.

No remaining tooling obstacle. Scientific results, real-data execution, helper behavior and visual output were not validated: those actions are outside the operation contract. No full package installation or source-result regeneration was performed. Local commit ownership remains with the coordinating operation so unrelated parallel authoring cannot enter this shard's commit.

## Per-family counts

| Family | PREP steps | Author questions |
| --- | ---: | ---: |
| amplicon-type-feature-abundance-summary | 2 | 6 |
| annotated-fungal-otu-assembly | 9 | 24 |
| binomial-count-role-preparation | 2 | 10 |
| binomial-denominator-count-preparation | 4 | 10 |
| camera-event-interval-outlier-filtering | 6 | 11 |
| categorical-evidence-priority-aggregation | 1 | 5 |
| community-count-matrix-preparation | 6 | 8 |
| community-feature-label-normalization | 4 | 10 |
| community-gunifrac-distance-preparation | 6 | 6 |
| community-gunifrac-metadata-alignment | 6 | 7 |
| community-pcoa-embedding-preparation | 12 | 8 |
| community-presence-absence-preparation | 2 | 8 |
| community-richness-extrema-audit | 3 | 6 |
| compositional-bray-distance-calculation | 1 | 8 |
| compositional-clr-transformation | 6 | 5 |
| count-response-reshape-preparation | 4 | 11 |
| demultiplexed-length-total-summary | 1 | 4 |
| direct-category-comparison-preparation | 3 | 14 |
| diversity-stratified-outgroup-sampling | 11 | 12 |
| embedding-coordinate-metadata-join | 5 | 9 |
| fungal-eligibility-filtering | 3 | 10 |
| grouped-binomial-trial-aggregation | 2 | 8 |
| kingdom-abundance-summary | 1 | 7 |
| multiresponse-category-analysis-preparation | 11 | 16 |
| multiresponse-category-model-preparation | 11 | 15 |
| occurrence-coordinate-point-preparation | 4 | 10 |
| phylogeny-reference-record-preparation | 17 | 16 |
| pipeline-count-total-comparison | 4 | 11 |
| pipeline-structural-table-comparison | 1 | 10 |
| pre-experimental-isotope-subset-preparation | 6 | 11 |
| prepared-backbone-rank-subsetting | 2 | 9 |
| **Total** | **156** | **305** |
