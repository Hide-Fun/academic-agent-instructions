# Analysis family catalog v5 summary

Catalog v5 contains 138 source-supported create-new families linked to 415 provenance rows.

## Counts and hashes

- Source-unit roles: {'primary': 370, 'split_component': 42, 'synthetic_addition': 3}
- Provenance actions: {'blocked_unresolved': 45, 'create_new': 365, 'excluded_nonanalysis': 5}
- Catalog actions: {'create_new': 138}
- Execution readiness: {'blocked': 34, 'ready': 1, 'review_required': 103}
- Provenance SHA-256: `ed0d0df9a76488d4ead7c96869564107cfc58153d3fb1f8e06463d0b6e943016`
- Catalog SHA-256: `96f57b9404a9d76170ea11b1bc7b11e0cac57d3093a77f34cc30a693ef0bbbc0`

## Unresolved and excluded

- Unresolved primary source units (45): `amf_reference_phylogeny::sequence-clustering`, `backbone_leotiomycetes::multiple-sequence-alignment`, `backbone_leotiomycetes::phylogenetic-tree-inference`, `backbone_leotiomycetes::phylogeny-plot`, `backbone_serendipitaceae::phylogenetic-validation`, `biodiversity-survey-repo-2025hiroshima_::spatial-gpx-cleaning`, `biogeography_monotropastrum3::mantel-test`, `calypsoinae_mycorrhiza_association::amplicon-community-composition`, `calypsoinae_mycorrhiza_association::community-composition-plot`, `coralloid_rhizome_in_opatens::rnaseq-read-qc-and-quantification`, `dasineura_pollination_of_smilax_insularis::effect-plot`, `dasineura_pollination_of_smilax_insularis::estimated-marginal-means`, `dasineura_pollination_of_smilax_insularis::generalized-linear-model`, `ecology_of_sambuscus::binomial-fruit-set-model`, `isotope20250227::isotope-scatterplot`, `isotope_of_two_cremastra::isotope-epsilon-plot`, `kimotoFattyacid::dispersion-test`, `kimotoFattyacid::environment-vector-fitting`, `kimotoFattyacid::nonmetric-multidimensional-scaling`, `kimotoFattyacid::ordination-plot`, `kimotoFattyacid::permutational-multivariate-analysis`, `merge_siz001_0010::sequence-denoising`, `mycorrhizal_association_ephippianthus::phylogeny-plot`, `mycorrhizal_association_epipogium::phylogeny-plot`, `mycorrhizal_association_kanran::amplicon-community-composition`, `mycorrhizal_association_kanran::community-composition-plot`, `mycorrhizal_association_sceptridium::community-distance`, `mycorrhizal_association_sceptridium::heatmap`, `mycorrhizal_association_sceptridium::hill-diversity`, `mycorrhizal_association_sceptridium::nestedness-turnover`, `mycorrhizal_association_sceptridium::nmds`, `mycorrhizal_association_sciaphila::paper-figure-rendering`, `mycorrhizal_association_sciaphila::phylogenetic-bipartite-network`, `mycorrhizal_association_sciaphila::phylogenetic-distance`, `pollination_of_Smilax_nervomarginata::annotation-summary`, `seed_baiting_caphylla::multiple-sequence-alignment`, `seed_baiting_caphylla::phylogenetic-tree-inference`, `seed_baiting_caphylla::phylogeny-plot`, `siz008::contaminant-removal`, `suetsugulab_bait2025::binomial-mixed-model-treatment-analysis`, `suetsugulab_bait2025::grouped-boxplot-jitter`, `suetsugulab_bait2025::visitation-network-summary`, `suetsugulab_bait2026::generalized-linear-mixed-model`, `suetsugulab_bait2026::multiple-comparisons`, `terebrantia_tree::phylogeny-plot`
- Excluded source units (5): `biodiversity-survey-repo-2025himeji::spatial-format-conversion`, `isotope_of_sceptridium::workbook-summary`, `rnaseq_of_petrosavia::multi-sheet-analysis-workbook-export`, `suetsugulab_bait2026::nonmetric-multidimensional-scaling`, `suetsugulab_bait2026::regression-plot`

## Evidence and claim proposals

- Evidence: v5 validator PASS proving exact primary/synthetic coverage, deterministic split lineage, path bounds and hashes, JSON, isolation, and catalog parity.
- Evidence: `analysis-family-catalog-v5-corrections.md` as the eight-item v4-to-v5 atomic reconciliation ledger.
- Claim: every eligible implementation variant is bounded to the static block that performs its claimed atomic operation.
- Claim: blocked, lineage-alias, and excluded rows supply no executable workflow facts.
