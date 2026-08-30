# GLM / GLMM integration checks

The Skill's `assets/mock-binomial.csv` is entirely fictional. It has 216 observations, 18 blocks, 3 treatments and 25 trials per observation, generated with seed 104. No original research data or analysis is used here.

From the repository root, run the focused checks:

```sh
Rscript --vanilla .agents/skills/glm-glmm-modeling/tests/test_preparation.R
Rscript --vanilla .agents/skills/glm-glmm-modeling/tests/test_modeling.R
Rscript --vanilla .agents/skills/glm-glmm-modeling/tests/test_diagnostic_reproducibility.R
python3 -B -m unittest discover -s scripts/tests -p 'test_glm_glmm_skill_consolidation.py'
```

To reproduce the illustrated workflow, choose a new output directory whose parent already exists:

```sh
Rscript --vanilla .agents/skills/glm-glmm-modeling/scripts/example_glm_glmm_modeling.R /absolute/path/new-example-output --synthetic-example
```

The example deliberately uses preset **synthetic-only** decisions to test binomial fitting, beta-binomial revision, a revision-bound approval and Tukey comparisons. Real analyses must pause for actual user answers after step1 and each step2. The example's confirmation strings cannot be reused as real user approval.

The [verification report](verification.md) records executed checks and [retained example results](example-results/). Scientific adequacy for a future study is not established by these software tests.
