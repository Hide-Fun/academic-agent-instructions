# Analysis family catalog v3 corrections

## Source-locator corrections

- `event-timeline-visualization`: replaced the unrelated model-diagnostic locator with event-role preparation at `0517_smilax/plot_strata1_insect_timeline.R:11-32` and rendering at lines 34-108.
- `binomial-count-response-analysis`: corrected the ordinary mixed model to lines 121-143 and added the penalized separation-sensitivity branch at lines 164-191.
- Japanese community analysis: separated matrix preparation (583-608), NMDS (613-684), plot grammar (703-820), and PERMANOVA (838-893); corrected the dedicated leader-line plot to VIZ lines 229-331.
- `amplicon-processing-qc`: separated stage-count preparation (94-172) and plotting (174-194).
- The pre-experimental Welch/normality audit is now `pre-experimental-isotope-distribution-audit`, outside the longitudinal repeated-measures family.

## Five-criterion reuse reconciliation

- `isotope-data-processing`: all four v2 rows were revoked. Seasonal grouping, hierarchical peloton validation, combined bulk/amino-acid roles, or data-source normalization were not contained by the fixed project-by-plot bulk contract.
- `isotope-plot-delta` / `isotope-plot-epsilon`: all seven v2 rows were revoked. Dynamic limits, seasonal or data-source panels, and project compositions are incompatible with the fixed single-project, single-panel grammar.
- `isotope-statistical-processing`: all sixteen v2 rows were revoked. Their response sets, partitions, engines, or model branches were not contained by the existing four-response single-project contract.
- `create-sciname-phylogeny`: reuse remains only for the ordinary thresholded-support tree with scientific labels and scale bar. Accession mapping, ASTRAL local-posterior support, and the extended renderer at `scripts/render_sciname_phylogeny.R:445-714` with clade/tip/branch annotations are separate families; five ambiguous ordinary-tree rows remain blocked pending support and mapping decisions.

## Remaining semantic limits

- Static locators establish implemented operations, not scientific appropriateness for a new dataset.
- STAT families remain blocked when experimental units, replication, blocks, comparison families, or permutation designs are unresolved.
- The five blocked ordinary-tree rows cannot supply package facts until support-label interpretation and tip mapping are confirmed.
- No original analysis, model, plot, permutation, or pipeline was executed.
