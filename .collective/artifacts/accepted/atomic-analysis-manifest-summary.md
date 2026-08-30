# Accepted atomic manifest assembly (O030)

All66 reviewed manifests were mechanically rebound to v12 catalog/provenance and O079 verification. No nonbinding field changed: reversing only bindings reproduces O079's exact prebinding content digest.

- O079 prebinding digest: `dc4712a31e35e7d16a870a47d1ffcc21092d462412e8d269574bbf992d9ef50b`
- Final66-manifest digest: `969cd351e1c58108fb4311e23e88719acd9d4a294a41c6a56d0006b0f36a9334`
- Set digest recipe: filename + NUL + raw SHA256(file) + LF in filename order, followed by SHA-256.
- Inventory semantic hash recipe: omit top-level bindings, JSON encode with sorted keys, UTF-8, ensure_ascii=false and compact comma/colon separators, then SHA-256.
- Final roster SHA-256: `7bd6252aa5ecfe54df6a71ba0089ad244c32071ff98cdc40d91c68fb42194a3d`
- Batch SHA-256: `29bec3322f85933d1070bae1dd34c58cfc1c70f941017ef2fc248b48428b75fc`
- Inventory SHA-256: `382fcf30d097eb39bb6cbf6db747645e06ced95f0ea2ab77531fdf036bbc99aa`
- Families: PREP-only31, STAT-only20, VIZ-only13, PREP/STAT2; source operations94.
- Canonical steps382: PREP163, STAT100, VIZ119.
- Unresolved author decisions768: PREP309, STAT220, VIZ239. All22 STAT-applicable families are blocked.
- Roster is an exact union of the three independently reviewed shards; no review status was promoted by this assembly.

## Verification boundary

Source semantics are accepted by O073/O076/O079. This script proves identity and binding closure only. The separate O030 check report records schema/render/semantic executions; O031 independently verifies the final gate. No scientific analysis, model fitting or drawing is executed.

## Reproduce assembly

```bash
python3 -B .collective/artifacts/accepted/assemble-atomic-analysis-batch.py --check
```

Use --write only to regenerate this exact accepted assembly. It refuses changed source artifacts or changed nonbinding manifest content.
