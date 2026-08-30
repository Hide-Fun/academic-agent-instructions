# Isotope label input correction (O078)

O076 independently found a missing shared group/text column relation in dynamic delta and both seasonal isotope families. Those three input contracts now include a label group role, one additional null binding/question each, and an explicit inherited-aesthetic binding constraint. The base group, label group and label_text bindings must identify the same column. No source-absent layer argument was introduced.

The canonical drawing-step objects are unchanged. Before/after SHA256 of their sorted-key JSON encoding:

- dynamic-limit-isotope-delta-visualization: `bb717ace775dfd6fed0ddf0b9837bdf1235ad1bae7e9fe13428e9541375a19dc`
- seasonal-isotope-delta-visualization: `7e507c0866ec9b84a281809b6cd2d8373c22e280b3c4558c1319447af2b98e63`
- seasonal-isotope-epsilon-visualization: `c27212c08edba07193c064d73ce62a27194b3469300a65223579c45c14426fb5`

Validation:

- All13 VIZ manifests still pass rendered-package and semantic/roster checks. They retain119 steps and now239 author questions.
- Six focused tests pass across the three actual manifests: accepted shared bindings; rejection of a missing group role, absent equality constraint, source-absent inheritance override, conflicting resolved bindings, and missing author question.
- The complete atomic tooling suite passes85 tests.
- All13 VIZ source-file hashes remain unchanged; no source code, helper or plot was executed.

Updated merged VIZ roster SHA256: `d391b84b6401772363a1a58458dac857500dd07e7f76bacb714973aec5ba9025`.

Updated13-manifest set digest: `dd0bd4e180de92eaacbc30d47bd406e976ccbdf89635b5c8afb52bc21069f161` (sorted filename + NUL + raw SHA256(content) + LF, then SHA256).

Regression module: `scripts/tests/test_atomic_isotope_label_contracts.py`, SHA256 `ad20954a024356e62c9f95ef166e85f4aefb320eb0121b2da4beb9bf00eab986`.

This author-side correction does not claim rendered behavior or scientific validation. Independent targeted acceptance follows in O079/O031.
