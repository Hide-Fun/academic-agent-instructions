# Status enum recovery verification (O084 / I084, I084R)

Disposition: PASS. C068 andC071 now use the supported `REJECTED` enum. Their full original invalid records, scientific refutations, evidence and verification links remain preserved in diagnosis `D084-status-enum-recovery`.

## Verified reconstruction

The independently implemented `replay-collective-status-records.py` (SHA-256 `039bda5d648c5bbaa594dbe2311d6300cb6aca265fcd37462c0e79ed75f81723`) replayed records through the supplied public claim/finish/release/record APIs into a fresh temporary runtime. There was no direct SQL mutation, manual checkpoint edit, clock mocking or existing-Skill modification.

- Preserved83 operations,87 instances,230 evidence records,80 claims and3 attempts from the frozen snapshot.
- Changed only two claim status values, appended the explicit diagnosis, and let the official exporter derive a new checksum.
- The complete portable payload exactly equals that narrowly adjusted expectation. The evidence index is byte-identical.
- Historical interruptions I032/I053/I077/I080/I081/I084 were represented through actual one-second leases and official expiry release, preserving IDs/profiles/results rather than inventing new scientific executions.
- Official export/validate passed, then a byte-copied checkpoint was officially imported into a second empty root. Import/export/validate passed without warnings, and all three portable files were byte-identical after the round trip.
- Source workflow/checkpoint/evidence-index/runtime DB remained byte-identical throughout staging.
- The helper's AST check and five rejected preflight mutations passed: bad hash, interrupted result, pending history, incomplete dependencies and ambiguous instance order.

## Coordinator publication

The coordinator inspected the helper and report, independently checked the exact allowed payload difference, rechecked frozen source and staged hashes, and backed up the original runtime plus portable files without modification. It then placed only the verified complete cache and used the official exporter to write the current checkpoint/index. Actual-repository workspace validation passed.

Local recoverable backup: `.collective/artifacts/temporary/collective-status-before-repair-h4q340dn/`. This ignored runtime backup is not part of the portable repository and was not committed. No user source or data was deleted. Volatile timestamps, leases, heartbeats and events were not reconstructed; their original local history remains in that backup.

| Snapshot | SHA-256 |
|---|---|
| Frozen workflow file | `39e7a74b127e66fe77155e5ebf7a12b4b102ecef4409d835ddecc10ce85b9484` |
| Original checkpoint file | `83fe796dd93b00913e0a726d5bca35937d03639388253a60c000fe98355347dc` |
| Original checkpoint internal checksum | `52f93b6188eb4fa4fec5ec2198ffc66656c263332ed6d81737ca7181b9ea45a2` |
| Corrected staged/published checkpoint file | `0b1a8128a4a19656c7ed27d92d973107a26388555513ec806ebcb5de549b80c6` |
| Corrected checkpoint internal checksum | `4e02a4d1afc257d5b9631101b6ebcc6be6ac3a80668353e95aedcac744ec08b6` |
| Preserved original runtime DB | `19421427cdb98a1fd04ba0868d91ead9d304e0b1d45ef712ed0ec4b8383587a5` |
| Staged runtime DB before publication | `3ff9182095dc46d3a8fbb1c420513688bee15dedeb160062dcac31ffcf5a78e7` |
| Local staging report | `7134693f15d5980530fcfd5ad65c52b75a74a6d22b2ad1c194d9079b92dfdad9` |

Normal evidence recording and resumed I084R progress after publication will change the current checkpoint hash. The hashes above bind the exact repair transition, not all later progress. Scientific specifications, generated packages and prior verification conclusions were unchanged.
