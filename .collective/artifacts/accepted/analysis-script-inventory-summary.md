# Analysis-script candidate inventory

This inventory uses repository-relative locators under `~/Github`; it is discovery evidence, not a decision that every candidate is an analysis execution path.

- Git repository roots: 148
- Candidate files: 2367
- Candidates with at least one analysis/workflow signal: 1769
- Repositories represented by signaled candidates: 128
- Enumeration verification: Python `os.walk` and `rg --files --hidden --no-ignore` produced identical candidate sets.

## Included script formats

- Jupyter: 1
- Nextflow: 13
- Nextflow config: 1
- Perl: 1
- Python: 268
- Quarto: 331
- R: 1248
- R Markdown: 28
- Shell: 474
- Snakemake: 2

## Static signals

- bioinformatics: 239
- data_io: 723
- statistics: 158
- transformation: 988
- visualization: 512
- workflow: 822

## Repositories with the most candidates

| Repository root | Candidate files |
| --- | ---: |
| `mycorrhizal_association_sciaphila` | 343 |
| `mycorrhizal_association_sceptridium` | 118 |
| `fungal_sp_list` | 108 |
| `coralloid_rhizome_in_opatens` | 106 |
| `biogeography_monotropastrum3` | 93 |
| `label_adjuster` | 85 |
| `ggleadr` | 77 |
| `db_for_orchid-mycorrhiza` | 76 |
| `(non-git)` | 65 |
| `biorange` | 64 |
| `academic-agent-instructions` | 52 |
| `backbone_ceratobasidiaceae` | 49 |
| `ncbi_its_db_workflow` | 47 |
| `intro2glm` | 45 |
| `suetsugulab_bait2025` | 38 |
| `dwalm` | 37 |
| `ggbothbar` | 34 |
| `intro2stats` | 34 |
| `micutilis` | 33 |
| `ggbipartite` | 29 |
| `DN_SuperBook_PDF_Converter/external_tools/external_tools/image_tools/RealEsrgan/RealEsrgan_Repo/Real-ESRGAN` | 26 |
| `miseq_metabarcoding` | 24 |
| `time_course_isotope_of_sceptridium` | 24 |
| `biodiversity-survey-repo-2025hiroshima` | 23 |
| `empress` | 23 |
| `amf_reference_phylogeny` | 22 |
| `_statistics_in_ecology` | 20 |
| `mhbook` | 20 |
| `dem2stats` | 19 |
| `mycoheterotrophy_in_calypsoinae` | 19 |
| `apg` | 18 |
| `metagraph_paper_resources` | 18 |
| `suetsugulab_bait2026` | 18 |
| `orm_fungal_genomics` | 17 |
| `ClaidentInstaller` | 16 |
| `claident_nextflow` | 15 |
| `redlists` | 15 |
| `academic-agent-instructions/tmp` | 14 |
| `ampliconseq` | 14 |
| `biodiversity-survey-repo-2025hiroshima_` | 14 |
| `cophylogenetic_signals` | 14 |
| `phynteract` | 13 |
| `plant_distr` | 13 |
| `PBNP` | 12 |
| `an003` | 12 |
| `japanese_arisaema` | 12 |
| `kawashima_pollination_20251120` | 12 |
| `siz008` | 12 |
| `an002` | 11 |
| `case_study1_amino_acids_mh` | 11 |
| `suetsugulab2025` | 11 |
| `envsearch` | 10 |
| `mycorrhizal_association_ephippianthus` | 10 |
| `mycorrhizal_association_epipogium` | 10 |
| `pelotons_of_Cappendiculata` | 10 |
| `trimal` | 10 |
| `fatty_acid_of_mycoheterotrophs` | 9 |
| `samplesheets` | 9 |
| `ecology_of_sambuscus` | 8 |
| `isotope_of_sceptridium` | 8 |
| `thrips_of_smilax_insularis` | 8 |
| `biodiversity-survey-repo-2026hiroshima` | 7 |
| `project_ management` | 7 |
| `distribution_mycoheterotroph` | 6 |
| `isotope20250227` | 6 |
| `isotope_of_two_cremastra` | 6 |
| `molecular_convergence_orm` | 6 |
| `suetsugulab2026` | 6 |
| `agents_setup` | 5 |
| `compare_claident_results` | 5 |
| `omf_genome_analysis` | 5 |
| `pollination_of_Smilax_nervomarginata` | 5 |
| `rnaseq_of_petrosavia` | 5 |
| `seed_baiting_caphylla` | 5 |
| `terebrantia_tree` | 5 |
| `viz_cophylo` | 5 |
| `DN_SuperBook_PDF_Converter_Linux` | 4 |
| `Rust_DN_SuperBook_PDF_Converter_Linux_Docker` | 4 |
| `biodiversity-survey-repo-2025himeji` | 4 |
| `biogeo_monotropoideae` | 4 |
| `calypsoinae_mycorrhiza_association` | 4 |
| `cophylo` | 4 |
| `dasineura_pollination_of_smilax_insularis` | 4 |
| `llm-pdf-summarizer` | 4 |
| `molecular_basics_of_mhrhizome` | 4 |
| `osumiSv` | 4 |
| `pollination_of_Heterosmilax_japonica` | 4 |
| `suetsugulab` | 4 |
| `tukey_etc` | 4 |
| `writing_articles` | 4 |
| `backbone_leotiomycetes` | 3 |
| `backbone_psathyrellaceae` | 3 |
| `backbone_sebacinales` | 3 |
| `docs` | 3 |
| `metabolome_of_opatens` | 3 |
| `mycorrhizal_association_kanran` | 3 |
| `nihonkinoko` | 3 |
| `quarto_slide_test` | 3 |
| `sasaki_glmm_20251119` | 3 |
| `symphony` | 3 |

## Discovery exclusions

Directory names excluded as generated, dependency, environment, or cache trees:

`.cache`, `.conda`, `.conda-env`, `.conda-pkgs`, `.git`, `.ipynb_checkpoints`, `.mypy_cache`, `.pixi`, `.pytest_cache`, `.quarto`, `.renv`, `.ruff_cache`, `.tox`, `.venv`, `__pycache__`, `build`, `dist`, `env`, `library`, `node_modules`, `packrat`, `renv`, `site_libs`, `target`, `vendor`, `venv`.

The current collective runtime and temporary-artifact trees are also excluded. Files are not excluded merely because they are untracked; their status is recorded for later evidence-based classification.
