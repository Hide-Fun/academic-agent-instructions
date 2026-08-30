# Plot geometry versus output dimensions (O070)

Explicit visualization call arguments such as error-bar cap width and jitter height affect the plot itself and must not be discarded as output-device dimensions. The package validator now permits width/height only beneath an explicit `geom_*` or `position_*` call's `arguments` object in `parameters_by_step.VIZ-*`. Qualified call names and nested position calls use the same shape. Root dimensions, output calls, device-prefixed dimensions and nonvisualization width/height remain forbidden.

- Complete-package positive fixture with qualified error-bar width and nested jitter extents passed.
- Root width, output-function width, device_width, untyped height and PREP drawing extent negative fixtures failed as required.
- Full atomic tooling suite: 79 tests passed.
- Initial positive fixture correctly failed because its unrelated PREP-to-VIZ handoff was absent; the fixture was corrected with identical role/key contracts before the final pass.
- Python syntax compilation and git diff whitespace checks passed.

SHA-256:

- scripts/atomic-analysis-skill-validator.py: d192f4ce0de8ae2f4d5d7b8d2c215fc1345e4a0b28f5ad86d5a27fd4a582f7e3
- scripts/tests/test_atomic_analysis_skill_validator.py: 49b3d79fabcc1409250118a0ecb15a80858c2ce11e3056d8163ab826ee9ddacc

This is a structural exception, not proof that a named function exists or that its parameters reproduce a scientific result. Static source review remains required. No source analysis or plotting was executed.
