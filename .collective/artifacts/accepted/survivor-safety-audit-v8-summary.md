# Survivor safety audit v8 summary

## Disposition

`RECONCILE`

This fail-closed audit re-read all 147 v8 `create_new` source blocks and rebuilt all 67 v8 families only from strict survivors. It did not execute or import source code.

## Counts

- Operation dispositions: `{"block":60,"correct":34,"retain":53}`
- Family dispositions: `{"correct":43,"remove":24}`
- Proposed narrowed family names: `["amino-acid-isotope-category-model-analysis","amplicon-abundance-summary","amplicon-demultiplexed-length-summary","camera-time-series-normalization","heteroscedastic-test-method-comparison","isotope-factorial-cell-contrast-analysis","multiresponse-isotope-contrast-analysis","occurrence-spatial-data-preparation","phylogenetic-transition-sensitivity-heatmap"]`
- Retained exact operation corrections: `["op-01995b464aa3e70a:61-71","op-065c04bc9aac7fc4:267-273","op-08ab9af3044d7243:133-134","op-20225a719d1a5639:146-153","op-216e7004f8442058:22-28","op-364367be5e1b02da:483-489","op-380c005c13bbb86d:43-47","op-423797d6763483a8:156-167","op-44a316495a7aaf7c:143-153","op-463004fb92d2e2c7:684-697","op-4a66843b28f690e0:99-146","op-5090e66191b79d19:58-62","op-647e87db3cfc63b2:594-602","op-6d77900685052a7e:170-175","op-74429f4e0b8e2333:70-94","op-7b0f778e3f304578:1140-1164","op-7e2614ec9d1267b6:14-17","op-7f7e2fa3abec6272:690-767","op-8fb79ac09b967568:52-79","op-9b06a0e8a5dfd0ca:1354-1416","op-bb1d0f141fba24d1:48-58","op-bccbcdf195718ea0:168-199","op-c67c6e3daea67ef6:584-585","op-c6e235a9cafb6b8b:99-101","op-c6f36fd1ecc8ef71:119-203","op-d59f650506f7afe7:162-191","op-d9b8d568df08e96b:557-585","op-ed283dd4ce93c522:187-199","op-f07bd093696b538d:43-55","op-f316c8af70a7d224:194-214","op-fa6e1174fcc56e49:173-198","op-feb0b8770e3791c9:473-484","opv4-977c6106c44b57f7:179-204","opv4-b494ffd0b37cea00:220-230"]`
- Operations with unresolved limits: 60
- Families with unresolved limits: 47

## Required O047 assertions

- `op-364367be5e1b02da` is corrected to the complete I/O-free plotting expression at lines 483-489; `cairo_pdf()` and `dev.off()` are excluded.
- `op-40eaa6a3b940505b`, `op-52655ad8078864bb`, `op-69db58e1eb6eef4c`, `op-95bd2f3bf51f24b9`, `op-da96db75a6699573`, and `op-5643eb332d0a049d` are blocked for explicit output, discovery/read, wrapper-only, or unsupported-locator evidence.

## Reproducibility

- `survivor-operation-safety-audit-v8.tsv` SHA-256: `60e05f510d66e63dae0abeb8c798000598475ed6e5489d7c6b43bc64b609c20d`
- `survivor-family-semantic-audit-v8.tsv` SHA-256: `0c9f8947ea5ced3967540a7684a5dd1c3c02203d82e7e3d59342866e75ddb61f`
- Source whole-file hashes and exact current bounds are revalidated by the independent validator.
