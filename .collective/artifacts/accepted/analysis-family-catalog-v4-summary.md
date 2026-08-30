# Analysis family catalog v4 summary

Catalog v4 contains 134 source-supported create-new families linked to 407 provenance rows. No existing Skill reuse remains.

## Counts and hashes

- Source-unit roles: {'primary': 370, 'split_component': 34, 'synthetic_addition': 3}
- Provenance actions: {'blocked_unresolved': 44, 'create_new': 358, 'excluded_nonanalysis': 5}
- Catalog actions: {'create_new': 134}
- Execution readiness: {'blocked': 33, 'review_required': 101}
- Provenance SHA-256: `f65a946acb4dbb034bccde03c51960c10c9dbd059701c4ef69ca693547544b12`
- Catalog SHA-256: `55181af598fb95dac7c976da5adf7d77985b22cd6558aa1fb3a7b749b8b5c5d4`

## Unresolved and excluded

- Unresolved primary source units (44): `amf_reference_phylogeny::sequence-clustering`, `backbone_leotiomycetes::multiple-sequence-alignment`, `backbone_leotiomycetes::phylogenetic-tree-inference`, `backbone_leotiomycetes::phylogeny-plot`, `backbone_serendipitaceae::phylogenetic-validation`, `biodiversity-survey-repo-2025hiroshima_::spatial-gpx-cleaning`, `biogeography_monotropastrum3::mantel-test`, `calypsoinae_mycorrhiza_association::amplicon-community-composition`, `calypsoinae_mycorrhiza_association::community-composition-plot`, `coralloid_rhizome_in_opatens::rnaseq-read-qc-and-quantification`, `dasineura_pollination_of_smilax_insularis::effect-plot`, `dasineura_pollination_of_smilax_insularis::estimated-marginal-means`, `dasineura_pollination_of_smilax_insularis::generalized-linear-model`, `ecology_of_sambuscus::binomial-fruit-set-model`, `isotope20250227::isotope-scatterplot`, `isotope_of_two_cremastra::isotope-epsilon-plot`, `kimotoFattyacid::dispersion-test`, `kimotoFattyacid::environment-vector-fitting`, `kimotoFattyacid::nonmetric-multidimensional-scaling`, `kimotoFattyacid::ordination-plot`, `kimotoFattyacid::permutational-multivariate-analysis`, `merge_siz001_0010::sequence-denoising`, `mycorrhizal_association_ephippianthus::phylogeny-plot`, `mycorrhizal_association_epipogium::phylogeny-plot`, `mycorrhizal_association_kanran::amplicon-community-composition`, `mycorrhizal_association_kanran::community-composition-plot`, `mycorrhizal_association_sceptridium::community-distance`, `mycorrhizal_association_sceptridium::heatmap`, `mycorrhizal_association_sceptridium::hill-diversity`, `mycorrhizal_association_sceptridium::nestedness-turnover`, `mycorrhizal_association_sceptridium::nmds`, `mycorrhizal_association_sciaphila::paper-figure-rendering`, `mycorrhizal_association_sciaphila::phylogenetic-bipartite-network`, `mycorrhizal_association_sciaphila::phylogenetic-distance`, `seed_baiting_caphylla::multiple-sequence-alignment`, `seed_baiting_caphylla::phylogenetic-tree-inference`, `seed_baiting_caphylla::phylogeny-plot`, `siz008::contaminant-removal`, `suetsugulab_bait2025::binomial-mixed-model-treatment-analysis`, `suetsugulab_bait2025::grouped-boxplot-jitter`, `suetsugulab_bait2025::visitation-network-summary`, `suetsugulab_bait2026::generalized-linear-mixed-model`, `suetsugulab_bait2026::multiple-comparisons`, `terebrantia_tree::phylogeny-plot`
- Excluded source units (5): `biodiversity-survey-repo-2025himeji::spatial-format-conversion`, `isotope_of_sceptridium::workbook-summary`, `rnaseq_of_petrosavia::multi-sheet-analysis-workbook-export`, `suetsugulab_bait2026::nonmetric-multidimensional-scaling`, `suetsugulab_bait2026::regression-plot`

## Evidence and claim proposals

- Evidence: the v4 validator PASS record proving exact primary/synthetic lineage, deterministic split linkage, path bounds, hashes, JSON, and catalog/provenance parity.
- Evidence: `analysis-family-catalog-v4-corrections.md` as the complete v3-to-v4 contradiction ledger.
- Claim: no existing Skill satisfies all five reuse criteria for any v4 family.
- Claim: every catalog implementation variant is supported by a bounded static source block; blocked and excluded rows contribute no workflow facts.
