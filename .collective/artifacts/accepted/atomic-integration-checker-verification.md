# Atomic package integration checker (O069)

The offline checker is bound to the accepted package index. It checks the exact family set, safe names and paths, eleven-file package shape, no symlinks, binding hashes, recorded tree hashes, central-validator byte equality and the generator's literal contract-test template before executing any package code. The template is read through AST rather than importing the generator. Only the two accepted static validation scripts run, with bytecode disabled; a postflight verifies unchanged bytes.

- Focused artificial-fixture suite: 19 tests passed.
- Full atomic tooling suite after the geometry-boundary correction: 79 tests passed.
- Python syntax and git diff whitespace checks passed.
- Actual generated-package integration remains pending until packages exist.

SHA-256:

- scripts/check-atomic-analysis-skills.py: 9571905e02fed284d6d76479ce721849524868e80323d75f7a87f8ddbe0acfd2
- scripts/tests/test_check_atomic_analysis_skills.py: b0f7fd08b79517c99ae6273f9e716da1fd9a201c8d4a531dc49e1c1a5b4b3370

Run `python3 -B scripts/check-atomic-analysis-skills.py --root .` after the acceptance index and packages have been created. The index and central validator are trusted local inputs, not signed artifacts or an OS security boundary. Existing research helpers, source analyses and network services are never invoked by this checker.
