# Complete STAT design blocker alignment (O066)

The semantic manifest linter and package validator now agree that a blocked statistical module must list every unresolved design leaf exactly once in `execution_readiness.blocked_by`. The semantic linter still requires the four named critical fields, but no longer incorrectly limits the blocker set to those four fields when additional design decisions are unresolved.

The semantic linter recursively collects null design leaves, verifies their addressability and one-to-one author-input linkage, and rejects missing, duplicate, extra, or validation-only execution-blocker paths. An unresolved execution-blocking parameter conflict must point to a null statistics design path; a known alternative can instead be represented by an explicitly resolved branch.

Validation:

- Focused semantic-linter tests: 17 passed.
- Full atomic compiler/validator suite: 55 passed.
- Positive fixtures with additional and nested null design fields pass both semantic and package STAT checks when all author questions and blockers are present.
- Removing a noncritical design blocker fails both checks. Missing or duplicate author-input items fail semantic validation.
- A validation-only execution-blocking conflict fails; moving the same unresolved conflict to its correct design path with complete linkage passes both checks.
- `py_compile` and `git diff --check` passed.

SHA-256:

- `scripts/validate-atomic-analysis-manifest-semantics.py`: `6a0f889daf21db6e4b4d3b8fe96d7815775b040dcac5c441bea1e3a1e6e3d403`
- `scripts/tests/test_validate_atomic_analysis_manifest_semantics.py`: `2121500f6ee54bb7ed7c98df125d82298de74fd1b145e8f79b97c5ecea325044`

This verifies structural execution gating only. It does not resolve any scientific design question, execute a model, or establish source-to-natural-language equivalence.

