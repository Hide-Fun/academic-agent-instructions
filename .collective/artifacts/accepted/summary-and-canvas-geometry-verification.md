# Source-explicit summary and canvas geometry (O072)

The visualization-only drawing-argument exception now also recognizes `stat_summary`, `ggplot2::stat_summary`, and `cowplot::draw_plot`. No other call identities or JSON locations were broadened.

- `dasineura_pollination_of_smilax_insularis/scripts/02_breeding_system.R:70-94` supplies error-bar cap width 0.2 to `stat_summary`.
- `mycorrhizal_association_ephippianthus/script/06_combined_figures.R:8-44` supplies normalized canvas width and height 1 to `cowplot::draw_plot`.
- Complete-package positive fixtures accept these three identities. Existing negative cases still reject output-device, root, untyped, and nonvisualization dimensions.
- The complete atomic tooling suite passed: 79 tests. No source analysis, helper, model, or plotting execution was performed.

SHA-256:

- scripts/atomic-analysis-skill-validator.py: 305c58f9d55ef7ba0ea1a1b6a1cd84091293082881f408148a6e4c9ef7fe49e6
- scripts/tests/test_atomic_analysis_skill_validator.py: 204ad82fefe4abc9a300d89455c35b7d9f49b7b70cb630c7476acdb4ed814e09

This is a structural validation boundary, not scientific validation or confirmation of an external function's runtime behavior.
