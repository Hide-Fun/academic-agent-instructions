# Analysis classification discrepancy report

## Confirmed corrections (22 rows)

- `ampliconseq` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `backbone_ceratobasidiaceae` — removed config/config.yaml from execution_paths because it is configuration rather than an executable entrypoint
- `backbone_psathyrellaceae` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `backbone_sebacinaceae` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `biogeo_monotropoideae` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `biogeography_monotropastrum3` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `dasineura_pollination_of_smilax_insularis` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `dispformula_in_isotopic_data` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `fatty_acid_of_mycoheterotrophs` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `global_pattern_mhp` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `isotope20250227` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `metabolome_of_opatens` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `mycorrhizal_association_epipogium` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `mycorrhizal_association_sceptridium` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `orm_fungal_genomics` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `plant_distr` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `pollination_of_Smilax_nervomarginata` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `siz008` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `suetsugulab2025` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `temporal_turnover_of_sceptridium` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `terebrantia_tree` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form
- `vtx_from_amf` — normalized shard-2 execution_paths to GitHub-root-relative repo/path form

The 60 paths in 21 shard-2 rows were normalized to GitHub-root-relative form: `ampliconseq`, `backbone_psathyrellaceae`, `backbone_sebacinaceae`, `biogeo_monotropoideae`, `biogeography_monotropastrum3`, `dasineura_pollination_of_smilax_insularis`, `dispformula_in_isotopic_data`, `fatty_acid_of_mycoheterotrophs`, `global_pattern_mhp`, `isotope20250227`, `metabolome_of_opatens`, `mycorrhizal_association_epipogium`, `mycorrhizal_association_sceptridium`, `orm_fungal_genomics`, `plant_distr`, `pollination_of_Smilax_nervomarginata`, `siz008`, `suetsugulab2025`, `temporal_turnover_of_sceptridium`, `terebrantia_tree`, `vtx_from_amf`. `backbone_ceratobasidiaceae/config/config.yaml` was removed because it is workflow configuration, not an executable entrypoint. No seven-way classification or raw family label changed after challenge.

## Supported/no correction (111 rows)

All other resolved rows were source-inspected and retained without classification correction; for in-scope rows, entrypoints and claimed analysis operations were statically supported. Row keys: `_statistics_in_ecology`, `academic-agent-instructions`, `academic-agent-instructions/tmp`, `agents_setup`, `amf_reference_phylogeny`, `ampliconseq_temprate`, `an002`, `an003`, `apg`, `application`, `backbone_leotiomycetes`, `backbone_sebacinales`, `backbone_serendipitaceae`, `backbone_tulasnellaceae2`, `biodiversity-survey-repo-2025himeji`, `biodiversity-survey-repo-2025hiroshima_`, `biodiversity-survey-repo-2026hiroshima`, `biorange`, `boletaceae_taxonomy`, `bryophyte_fungal_interaction`, `calypsoinae_mycorrhiza_association`, `case_study1_amino_acids_mh`, `claident_nextflow`, `ClaidentInstaller`, `comarative_omf_genomics`, `compare_claident_results`, `cophylo`, `coralloid_rhizome_in_opatens`, `create-docx-redline-diff`, `db_for_orchid-mycorrhiza`, `deep_research_for_academia`, `dem2stats`, `dharma_ggplot2`, `distribution_mycoheterotroph`, `dive_in_anova`, `DN_SuperBook_PDF_Converter`, `DN_SuperBook_PDF_Converter/external_tools/external_tools/image_tools/RealEsrgan/RealEsrgan_Repo/Real-ESRGAN`, `DN_SuperBook_PDF_Converter_Linux`, `docs`, `dwalm`, `ecology_of_sambuscus`, `empress`, `envsearch`, `feed`, `fungal_sp_list`, `gbif_backbone_taxonomy`, `ggbipartite`, `ggbothbar`, `ggleadr`, `ggplot2guide`, `heteroskedasticity`, `intro2glm`, `intro2stats`, `isotope_of_sceptridium`, `isotope_of_schizaea_dichotoma`, `isotope_of_two_cremastra`, `japanese_arisaema`, `kawashima_pollination_20251120`, `label_adjuster`, `leak1994mh`, `llm-pdf-summarizer`, `mboes`, `merge_siz001_0010`, `metagraph_paper_resources`, `mhbook`, `mhp_list`, `micutilis`, `miseq_metabarcoding`, `molecular_basics_of_mhrhizome`, `molecular_convergence_orm`, `mycoheterotrophic_aminoacid_n_isotope`, `mycoheterotrophy_in_calypsoinae`, `mycorrhizal_association_ephippianthus`, `mycorrhizal_association_kanran`, `mycorrhizal_association_mock1`, `mycorrhizal_association_sciaphila`, `ncbi_its_db_workflow`, `ncbi_taxonomy`, `nihonkinoko`, `omf_genome_analysis`, `orchidspecies`, `osumiSv`, `PBNP`, `pelotons_of_Cappendiculata`, `phynteract`, `pollination_of_Heterosmilax_japonica`, `project_ management`, `quarto_slide_test`, `raster_with_sf_kokudo`, `redlists`, `rhizome_formation_of_cremastra`, `rnaseq_of_petrosavia`, `Rust_DN_SuperBook_PDF_Converter_Linux_Docker`, `samplesheets`, `seed_baiting_caphylla`, `specimen2label`, `ssh2mypc`, `statistics_in_ecology2`, `suetsugulab`, `suetsugulab2026`, `suetsugulab_bait2025`, `suetsugulab_bait2026`, `symphony`, `test_ggplot2_v4.0.0`, `thrips_of_smilax_insularis`, `time_course_isotope_of_sceptridium`, `tolaria`, `trimal`, `tukey_etc`, `viz_cophylo`, `writing_articles`.

In-scope members of this set remain `supported_pending_family_review` because deep Skill-family clustering belongs to O009; resolved exclusions are `verified`. This does not weaken the execution-path existence check.

## Contradicted (0 rows)

No retained in-scope entrypoint was generated or vendored, and no row was assigned `contradicted`.

## Unresolved (9 rows)

Row keys: `(non-git)`, `biodiversity-survey-repo-2025hiroshima`, `cophylogenetic_signals`, `kimotoFattyacid`, `mikawaDSM`, `modelingskills`, `rhizoctonia_backbone_phylogeney_mini`, `sasaki_glmm_20251119`, `tmp_creato`.

The synthetic `(non-git)` bucket was preserved, and `mikawaDSM`, `cophylogenetic_signals`, and the other ambiguous/untracked candidates were not assigned an adopted path without static provenance. In-scope rows with untracked paths but explicit README or matching-output provenance record that exception in `boundary_status`; unsupported untracked adoption remains `unresolved`.

## Exclusion risk sample

The risk-based source reinspection covered multiple representatives in every required class:

- coralloid_rhizome_in_opatens (large candidate repository; retained)
- suetsugulab_bait2025 (large multi-analysis repository; retained)
- biorange, dwalm, ggbipartite, dem2stats, PBNP (package/software boundary; excluded)
- cophylo, statistics_in_ecology2, miseq_metabarcoding, metagraph_paper_resources (teaching/demo; excluded)
- redlists, samplesheets, academic-agent-instructions, mhbook (docs/operations; excluded)
- comarative_omf_genomics, mhp_list, bryophyte_fungal_interaction, mboes (no verified path; excluded)
- Real-ESRGAN, academic-agent-instructions/tmp, agents_setup (vendor/generated/fixture; excluded)
- (non-git), mikawaDSM, cophylogenetic_signals, modelingskills (unresolved; not guessed)

No sampled generated/vendor entrypoint was promoted. The package repositories remained excluded even when they contain executable vignettes/tests because no repository-specific adopted analysis and output provenance was found.

## Classification and verification counts

Classifications (142 total): `exclude_docs_or_operations`=19, `exclude_generated_vendor_environment`=1, `exclude_software_or_package`=27, `exclude_teaching_or_demo`=16, `in_scope_research_analysis`=65, `no_verified_analysis_path`=6, `unresolved_execution_path`=8.

Verification: `supported_pending_family_review`=64, `unresolved`=9, `verified`=69.

## Limitations

- This was static inspection only; no original analysis, model, plot, or pipeline was rerun.
- Script existence and statically visible operations were checked, but runtime dependencies, data availability, and numerical reproducibility were not tested.
- No raw family label was changed because the source-level challenge found no clear contradiction; deeper clustering is deferred to O009.
- `untracked_or_non_git` in O008 is a provenance boundary, not proof of invalidity. Such paths were retained only with README/output adoption evidence and otherwise explicitly marked unresolved.
