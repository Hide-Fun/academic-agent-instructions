# Analysis-script candidate inventory v2

This corrected inventory uses portable locators relative to the `Github` source-collection root. It is discovery provenance, not a claim that every row should become a Skill.

- Git repository roots after exclusions: 147
- Candidate files: 2371
- Candidates with at least one analysis/workflow signal: 1771
- Repositories represented by signaled candidates: 128
- Inventory SHA-256: `f939f589d2cead009941549e7dcb3bc682d6ae6837c861364a7896674a5e6ef9`

## Corrections from O001

- Removed two stale `ggbipartite` paths: `R/geom_nodemarquee.R` and `R/geom_tipmarquee.R`.
- Added six tracked PowerShell scripts: four in `academic-agent-instructions` and two in `trimal`.
- Applied candidate-tree exclusions to repository-root discovery, removing the environment-derived `runtime/conda` pseudo-root.
- Added `boundary_class` to every candidate while retaining generated and vendored provenance.

## Boundary semantics

Classification is deterministic and evaluated in this order: generated paths, explicit vendored paths, fixture/test paths, tracked project files, then unresolved. `project_source` therefore means a remaining candidate is tracked by its nearest non-excluded Git repository; it does not assert suitability for Skill packaging. Remaining untracked or non-Git candidates are `unresolved` rather than guessed to be project source.

`generated` and `vendored_or_third_party` rows are retained as discovery provenance but are outside the Skill-conversion population. `fixture_or_test` rows are separately identifiable, and `unresolved` rows require manual boundary evidence.

### Counts by boundary

- fixture_or_test: 126
- generated: 415
- project_source: 1427
- unresolved: 376
- vendored_or_third_party: 27

### Generated provenance

- CLUMPAK result trees (`ClumpakResults`): 292
- R CMD check trees (`*.Rcheck`): 123

## Included script formats

- Jupyter: 1
- Nextflow: 13
- Nextflow config: 1
- Perl: 1
- PowerShell: 6
- Python: 268
- Quarto: 331
- R: 1246
- R Markdown: 28
- Shell: 474
- Snakemake: 2

## Static signals

- bioinformatics: 239
- data_io: 723
- statistics: 158
- transformation: 991
- visualization: 511
- workflow: 823

## Deterministic verification

Generator/validator command:

```sh
python3 .collective/artifacts/temporary/reconcile_inventory_v2.py
```

- os_walk_equals_rg: PASS
- all_paths_exist: PASS
- stale_paths_absent: PASS
- powershell_six_tracked: PASS
- powershell_repo_split: PASS
- environment_pseudo_roots_absent: PASS
- portable_locators_only: PASS
- boundary_total: PASS
- real_esrgan_26: PASS
- internal_libs_one: PASS

The independent enumerators are Python `os.walk` and `rg --files --hidden --no-ignore`, filtered through the same format and exclusion predicates. All TSV paths were then checked as regular files. The six included PowerShell files are tracked (four in `academic-agent-instructions`, two in `trimal`). Repository-root discovery applies the same exclusions, so the `runtime/conda` test-suite `.git` pseudo-root is absent.

## Discovery exclusions

O001's environment, dependency, cache, build, collective-runtime, and temporary-artifact exclusions are unchanged:

`.cache`, `.conda`, `.conda-env`, `.conda-pkgs`, `.git`, `.ipynb_checkpoints`, `.mypy_cache`, `.pixi`, `.pytest_cache`, `.quarto`, `.renv`, `.ruff_cache`, `.tox`, `.venv`, `__pycache__`, `build`, `dist`, `env`, `library`, `node_modules`, `packrat`, `renv`, `site_libs`, `target`, `vendor`, `venv`.

The path fragments `.collective/runtime`, `.collective/artifacts/temporary`, and `runtime/conda` are also excluded from both candidate and repository-root discovery.

## Unresolved boundary

There are 376 candidates whose project ownership cannot be established from path, repository, and tracking evidence alone: 319 are untracked within a detected repository and 57 have no detected repository root. They remain discoverable but require manual review before Skill conversion.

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
| `academic-agent-instructions` | 56 |
| `backbone_ceratobasidiaceae` | 49 |
| `ncbi_its_db_workflow` | 47 |
| `intro2glm` | 45 |
| `suetsugulab_bait2025` | 38 |
| `dwalm` | 37 |
| `ggbothbar` | 34 |
| `intro2stats` | 34 |
| `micutilis` | 33 |
| `ggbipartite` | 27 |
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
