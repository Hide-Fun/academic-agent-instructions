# Analysis family catalog v3 summary

Catalog v3 contains 128 source-supported families linked to 402 provenance rows.

## Counts and hashes

- Source-unit roles: {'primary': 370, 'split_component': 29, 'synthetic_addition': 3}
- Provenance actions: {'blocked_unresolved': 28, 'create_new': 368, 'excluded_nonanalysis': 5, 'reuse_existing': 1}
- Catalog actions: {'create_new': 127, 'reuse_existing': 1}
- Execution readiness: {'blocked': 32, 'ready': 2, 'review_required': 94}
- Provenance SHA-256: `fe82b4fd7299817b27b3e2454f174076c731935a982fafd15bf44169dcf1e872`
- Catalog SHA-256: `26bb664cfb78fe29bbca0d7a423925c70c9e463072541bc50dec1ed8c286d87d`

## Reuse

- Reused family: `scientific-name-phylogeny-rendering` via `create-sciname-phylogeny`.
- Isotope PREP, VIZ, and STAT reuse was revoked because the five packaging criteria were not all satisfied.

## Unresolved and excluded

- Unresolved primary source units (28): `amf_reference_phylogeny::sequence-clustering`, `backbone_leotiomycetes::multiple-sequence-alignment`, `backbone_leotiomycetes::phylogenetic-tree-inference`, `backbone_leotiomycetes::phylogeny-plot`, `biodiversity-survey-repo-2025hiroshima_::spatial-gpx-cleaning`, `biogeography_monotropastrum3::mantel-test`, `coralloid_rhizome_in_opatens::rnaseq-read-qc-and-quantification`, `dasineura_pollination_of_smilax_insularis::effect-plot`, `dasineura_pollination_of_smilax_insularis::estimated-marginal-means`, `dasineura_pollination_of_smilax_insularis::generalized-linear-model`, `isotope20250227::isotope-scatterplot`, `kimotoFattyacid::dispersion-test`, `kimotoFattyacid::environment-vector-fitting`, `kimotoFattyacid::nonmetric-multidimensional-scaling`, `kimotoFattyacid::ordination-plot`, `kimotoFattyacid::permutational-multivariate-analysis`, `merge_siz001_0010::sequence-denoising`, `mycorrhizal_association_ephippianthus::phylogeny-plot`, `mycorrhizal_association_epipogium::phylogeny-plot`, `mycorrhizal_association_sciaphila::paper-figure-rendering`, `seed_baiting_caphylla::multiple-sequence-alignment`, `seed_baiting_caphylla::phylogenetic-tree-inference`, `seed_baiting_caphylla::phylogeny-plot`, `siz008::contaminant-removal`, `suetsugulab_bait2025::visitation-network-summary`, `suetsugulab_bait2026::generalized-linear-mixed-model`, `suetsugulab_bait2026::multiple-comparisons`, `terebrantia_tree::phylogeny-plot`
- Excluded source units (5): `biodiversity-survey-repo-2025himeji::spatial-format-conversion`, `isotope_of_sceptridium::workbook-summary`, `rnaseq_of_petrosavia::multi-sheet-analysis-workbook-export`, `suetsugulab_bait2026::nonmetric-multidimensional-scaling`, `suetsugulab_bait2026::regression-plot`

## Evidence and claim proposals

- Evidence: validator PASS record proving 370 primary units, 3 approved synthetic additions, deterministic split linkage, path bounds, hashes, JSON, and catalog/provenance parity.
- Evidence: `analysis-family-catalog-v3-corrections.md` as the static reconciliation record for all v2 contradictions and five-criterion reuse decisions.
- Claim: every catalog implementation variant is supported by a bounded static source block and no blocked or excluded row contributes workflow facts.
- Claim: reuse is asserted only for the ordinary tree operation that satisfies all five packaging criteria; all broader isotope and annotated-tree operations are distinct or unresolved.
