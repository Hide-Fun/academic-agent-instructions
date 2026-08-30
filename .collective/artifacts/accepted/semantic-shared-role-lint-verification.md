# Shared-role semantic lint correction (O067)

Distinct atomic operations may consume the same prepared object and share the same safety gate. The earlier per-field duplicate check incorrectly rejected this valid shape and could force inaccurate role names into a specification. The check now rejects an identical complete six-field semantic description plus parameters, excluding only the step ID. Known scaffold phrases remain independently rejected.

Deterministic checks:

- Two distinct operations sharing input, condition and stop fields pass the full semantic manifest validation path.
- Different explicit target parameters do not become a duplicate merely because the short operation text is shared.
- A duplicated complete step and an unauthored scaffold description still fail.
- Focused semantic validation: 19 tests passed.
- Complete atomic compiler/validator suite: 57 tests passed.
- Python syntax compilation and `git diff --check` passed.

Current SHA-256:

- `scripts/validate-atomic-analysis-manifest-semantics.py`: `3a624f0ab0f996f45b0054deb00f49e160f1539a1f8cd2edba54df0ba644b5dd`
- `scripts/tests/test_validate_atomic_analysis_manifest_semantics.py`: `a1e018b98c625ce7c5fe71c1b03511cbb9bc1ddd11c1d3053fd134ca830d3cb1`

Source binding, module boundaries, unknown-value linkage, complete STAT design blockers and operation coverage are unchanged. This structural check cannot prove natural-language semantic equivalence and does not replace source review. No source analysis was executed.
