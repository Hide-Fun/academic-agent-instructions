# Complete v7 existing-Skill reuse audit summary

This is a static packaging-contract audit. It did not execute source analyses or access the network.

## Result

- Families: **137** v7 `create_new` families.
- Current personal Skills: **27**.
- Pair rows: **3699** (= 137 × 27), unique by `canonical_family × skill_name`.
- Family decisions: {"create_new": 137}.
- Reuse is claimed only when all five ordered gates pass. No lexical match is sufficient.
- Accession-label row: `accession-scientific-name-label-preparation` selects `create-sciname-phylogeny` as the plausible candidate, but the standalone accession-keyed mapping intent/input/output is not supplied by the renderer; decision remains `create_new`.

## Gate counts across all pairs

- `intent_gate`: fail=3659, partial=40
- `semantic_input_output_gate`: fail=12, not_evaluated_after_prior_fail=3648, partial=39
- `canonical_operations_interpretation_gate`: fail=16, not_evaluated_after_prior_fail=3648, partial=35
- `invariant_scope_boundary_gate`: fail=35, not_evaluated_after_prior_fail=3648, partial=16
- `parameter_branch_fit_gate`: fail=51, not_evaluated_after_prior_fail=3648

## Input and output hashes

- v7 catalog: `bae83a18ed62433da11c311bb77bc3e368212fdc6021fd695bf03e2561ae2ad3`
- v7 provenance: `c59812d570cfc5b2abe05d3c025efc5e3806597b7defb192eaa795b07935cfed`
- prior v7 nearest-candidate audit: `0d3c3844e261c532dc9feb6aa5fc408d78ea62597d920fdc1944e4ab9faa225f`
- packaging contract: `7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2`
- O042 verification report: `f54119c94f5014ce861b9592708849c44a9763e0c96adc141e31366fb5b91691`
- pair matrix: `7786bd43bd435ef268be2c7b5936a9fea24ec064ca5a09b0fdf831b62700b755`
- complete family audit: `3fa244a3d5827860d5dc46a388ff9eebc3deb7d0df633a7e8e99a76691680abc`

## Skill inventory and contract hashes

The contract hash is SHA-256 over the sorted set of every regular file below that Skill directory, encoded as `relative-path NUL file-sha256 NEWLINE`. It therefore binds the inspected SKILL.md, directly relevant references, scripts, tests, and agents metadata without treating any one excerpt as the entire contract.

- `annals-of-botany-submission-check`: contract `575942b31566391caf45e23c23ac916077a88270a135391bd5d3a2dc1f9dfe97`, SKILL.md `6d88794be453e7ae4f28b5be3a4257cd82c39f73172acec71e6431321f98ab47`
- `bmc-plant-biology-submission-check`: contract `a33261cf865f4348a11a9ea7a5b9f998714637904c973f994e94df9549d0b9e1`, SKILL.md `423fae841933c81e711c1e3ebbef8af9adf862a26ad7952e96136ff22f94d87b`
- `cognitive-rhythm-writing`: contract `dcc07975788e53b9a2d3036114042c12e7be37024efa7e0ef1ede3d86928f23d`, SKILL.md `65486e64f33ce2ab03c5db198b1f92e2838e71abfb1a80085d1b405340c11437`
- `collective-orchestrator`: contract `ff2b95a64bbe86bef1cac27c8cd5ac2caf4f4c077e3303ea49fd9c40034237a9`, SKILL.md `bfd9d71dc69011ecda9242bd1dbbcb2dff175be1a343851fe8a52ed445226325`
- `consolidate-csv-outputs`: contract `a7951c11b70c244606615b347c217e112a01e500fef5fa1cf9a9227970aea38f`, SKILL.md `38bf6f4ca57e0204d325f8380c98ff2fd5b2d23e52e6aaf9f1af7b8e62528c1e`
- `create-docx-redline-diff`: contract `76645666f5cad6a37191aa582a3f35686028da38fbe1be6fc3c843859676a27b`, SKILL.md `924205a5f5f9b231c4cd1219e81f8365d06c0f7eda439b5f3b4919b087f55a0f`
- `create-sciname-phylogeny`: contract `dd2bb066112a486444b46315a6d46ca2f6f86cfdfdc703f8a662688ffbf5d752`, SKILL.md `8ae51d5c3842e78c8dbb651fc9d13d70be690d4de680ed3bd48fe7eb5265a8e7`
- `edit-xlsx-preserving-format`: contract `6a1a5b81eab3f0b11763bccf20849e744be0e869a43e134d55f072021909f615`, SKILL.md `6ec899668cd0f0fa59eda65ef579e0fc2aea14adff896967b40a7ef8376614f9`
- `isotope-data-processing`: contract `2892e50094de24c4417ac586dfda67bae79f7d738e9564f77185a82b46970905`, SKILL.md `1093f12b44882a77870ec03896b7c1b17a43931364bb7ed9750fd23ffe9e1b13`
- `isotope-plot-delta`: contract `57d9592d1915412564e4928ec8906b7c34fcf2922d1d529fa01d8c3611fef92b`, SKILL.md `6f6348ca3005fdf510cf0f2f8058f70895d7d4469751799d3abf09417b1e5fba`
- `isotope-plot-epsilon`: contract `5e34c65893c99d1993fe5c8f54eab87d1a55b3651f8eb450309b85e1c0c90b23`, SKILL.md `ad7abc55bd884a07a6605b6b8d4d8f858655cc4cfffa59a7e0741f8adc8e7a36`
- `isotope-statistical-processing`: contract `0c7eb6602d8085e8de9c818a82d802fc3362989d64cd75649262a0ff7cf6ebf2`, SKILL.md `a348ce0aed8983ce484be5d0ca69b6d29633bf648cfc372f646385d9135defb4`
- `japanese-tech-writing`: contract `47be3295ae6939ad7b06d65f25da51a228eaa92f48f8b2cb878dca731e44205a`, SKILL.md `8993273c4fee325f8ceef752d2f0c30fda781be41c53a70501ea35157256a107`
- `journal-submission-shared`: contract `c13e218a661f9204cc83eab016d6fd24a0b4c0c39de9def4e436cfcc352bfbe4`, SKILL.md `d0da61d206766ed97b3a0c9a09322cf56710013fbc40c13ebfeabd78dbd1874e`
- `manage-academic-agent-instructions`: contract `02e9c3eaa9f6e2ef2a7fbd1a973656bcf0f0a472c8948b0c90412f215383a2a7`, SKILL.md `0f2e2d5a167c01312e7fe9381c95514dfe9907296cf00fd2ac218b784a468c64`
- `mycoheterotrophy-manuscript-writer`: contract `d188ada3d7a2e2c3bd491cd1b83f8085cd80a77bdf0d7054dba350367d0acb6c`, SKILL.md `85cf6ad66da6c0f680f32c4623952452f5bace3486c8378a58987d49ef59159a`
- `mycorrhiza-submission-check`: contract `2a7b3141c878027fb35340af871122d289fa2a9e782488cfa859000312cc7510`, SKILL.md `2dd66a1737dd865bd861356a97e74b15fc2e39a8bd44f1afacdec5aaa85f0da9`
- `naturalize-japanese-prose`: contract `6428e83e77b2be77f51a2efc4a579d658afc622aa5e45bc9296f80e08d179e2b`, SKILL.md `8d117f3272b0d333c3ceeffca478d5d44fc0fda5989d256547e4e2dddf2c0dff`
- `new-phytologist-submission-check`: contract `d1a41f6b783b50b04af6ceb6a3fcaecc17d71605640e4460258fb98dc798ae08`, SKILL.md `c8ca9f228387e37074b6b6854ca5e0b98fed86badff4c1cebe7f53a0250b734e`
- `optimize-map-labels`: contract `e785ebf579d11efac39b173cd447b65cba726ce4620596d10bf44c1e980d0bd3`, SKILL.md `6a92f20aa4e40ef9fbe29cb1293bdd7e7df1ab292f58407503bf36a16c83c3ba`
- `organize-project-artifacts`: contract `1a82a6276c5d2cf438b525874d89f70a5c1161235287c9dbd5d92083ebc1d311`, SKILL.md `8c1356a374318240a275bb1b22877f0ea101185d987828d4a35a7d01e1fa03d9`
- `paper-summary`: contract `8698583986b63e2df16982284bb632a3a91552455213ff4d9f9d2dfd6ff698ed`, SKILL.md `4e128268b547844174a76df94f6caccac49c595e7fcef4a3bac729147f60f608`
- `rdna-phylogeny`: contract `e80c9bea0f7922c54b0ae478ee638963956d17f730031531a1ce0d909971a9ce`, SKILL.md `96e9b5f92b5c83f98c0aa274244affccc35b3918263bddc73014fb68463e3c03`
- `select-phylogeny-sequences`: contract `db6de9bb55c3906a3f84e6babc251c9ec7e2b81bb60b7bdcd5fd0c25c2c76358`, SKILL.md `d7040b0bdb985bb4467e8454f7276e1699388448170859d9a18ba080ddec0aff`
- `unite-taxon-phylogeny`: contract `eec12334e418595eb556189748b8b41a602e30b579747654efa4f7a20e1ef59c`, SKILL.md `ad32f7d63c349b34f693ff2681e59c499200fa4d86c5cc2378237a7582bd55f5`
- `word-tracked-editor`: contract `39ab8deac2c5e9274444af0b95a6f9e9ca21fa745cb65028ec45ea9f0d443d94`, SKILL.md `9b258ad71c672006fd939f36dfa3dfc9e0439d10439a856cffb7f73c8d0da808`
- `write-audit-academic-manuscript`: contract `1316fb47e8df7a0ca77d5253a9a9e0be8cc4fa14f181de6d97fc4d5d208c225c`, SKILL.md `ca4d6ca17ae2c959b48dbb302727d013472859940a3ab4e50b7328f738b5fb97`

## Evidence limits

- The prior v7 audit supplies the plausible-candidate set and its gate judgments. This matrix expands that evidence to all 27 Skills; it does not infer reuse from name similarity.
- For a noncandidate Skill, the inspectable line-2/3 name and trigger description establish the first intent mismatch. Later gates are `not_evaluated_after_prior_fail`, preserving the contract's ordered decision procedure.
- For plausible candidates, exact evidence from the prior v7 audit is retained verbatim and hash-bound to the current Skill bundle. `partial` never counts as `pass`.
- Source implementations were not re-executed or newly analyzed in O045.

## Proposed evidence and claim records

- Evidence: the pair matrix proves complete Cartesian coverage, current contract hashes, ordered gate statuses, and a first decisive mismatch for every family×Skill pair.
- Evidence: the complete family audit deterministically derives one strongest row per family and preserves `create_new` unless a five-pass pair exists.
- Claim: under the current 27-Skill inventory, no v7 family qualifies for `reuse_existing`; no `extend_existing` claim is made by this audit.
