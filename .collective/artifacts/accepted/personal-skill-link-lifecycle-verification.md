# Complete personal Skill link lifecycle regression (O080)

Added `scripts/tests/test_personal_skill_link_lifecycle.py`, SHA-256 `dfbcc8dc6fb8ca01ac477bfb70ede108013a9bcef76512c41a063b321ecb97f0`.

The independent implementation operator tested the original27 Skills. After the66-package promotion, the coordinator reran:

```sh
python3 -B -m unittest discover -s scripts/tests -p test_personal_skill_link_lifecycle.py -v
```

Result: PASS,1 test. `discovered=93 linked_first=92 already_linked=93 validated=93 restored=true source_unchanged=true`.

## Verified invariants

- Every manager invocation explicitly targets a generated isolated temporary absolute home, never the real global environment.
- inspect and dry-run leave the complete fixture unchanged.
- One conflicting directory (nested/empty/binary content and modes) and one conflicting plain file are fully backed up before replacement.
- A pre-existing correct link retains its inode. An unmanaged directory remains unchanged.
- managed/replaced/created/linked metadata and completed marker describe the exact93-Skill install.
- All93 links point to current repository sources and validate successfully.
- Second install creates no additional backup and leaves the entire fixture unchanged.
- Explicit-backup rollback restores the exact starting Skill tree, including the two conflicts, correct pre-existing link and unmanaged content.
- Source-tree digest is identical before/after. Snapshots use lstat and never traverse Skill links.

This is an isolated Bash regression, not production installation. PowerShell and injected placement-failure recovery were not executed in this operation. Normal `check-skills.sh` discovers the test automatically.
