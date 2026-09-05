# Workspace selection before collective writes

Run `workspace_plan.py` before `init_workspace.py`, before creating `.collective/`, and before delegating an operation that can write. The planner is read-only. It uses the filesystem boundaries declared by the active Codex run and read-only Git queries; it never tests access with `touch`, `mkdir`, `os.access`, `test -w`, or a trial edit, and it never creates a branch or worktree.

An operation capability such as `workspace.write` states what execution requires. It does not grant filesystem authority. Values supplied with `--writable-root` and `--read-only-root` describe the current run's effective boundary and must come from that runtime. Repository state, a config file, Unix mode bits, and this helper cannot infer or expand it.

## Plan a location

List every project-relative path that the operation may modify. The helper always adds `.collective`; for a Git repository it also adds `.gitignore`, because initialization may update both. Boundary and worktree-root arguments must be canonical absolute paths. `--root` may be the current directory (`.`) or its canonical absolute path.

```sh
python3 <skill-dir>/scripts/workspace_plan.py \
  --root . \
  --write-path src/result.json \
  --write-path reports/summary.md \
  --writable-root /absolute/runtime-declared/root \
  --writable-root /absolute/approved/dedicated-parent \
  --read-only-root /absolute/runtime-declared/root/.agents \
  --worktree-root /absolute/approved/dedicated-parent \
  --branch codex/collective-summary
```

Repeat boundary flags exactly as needed to represent the active run. The dedicated parent in this example may be passed as a writable root only when the active runtime declares it writable; its appearance in `--worktree-root` does not create that grant. Do not save machine-specific boundary or worktree paths in `.collective/workflow.json` or another portable workflow artifact.

For each target, the most specific enclosing boundary controls. Directory and nonexistent targets are also rejected when any declared read-only boundary lies below them, because a broad planned write could reach that protected subtree. Thus a declared read-only `.agents/` subtree remains protected even when its repository parent is writable. Conflicting declarations at the same path, path escapes, and existing symbolic-link or reparse-point components are contract errors. Use canonical paths such as `/private/tmp/...` on systems where `/tmp` is a symbolic link.

The JSON result has one of these actions:

| action | meaning |
| --- | --- |
| `use_current` | Every required target in the current workspace is declared writable. |
| `use_worktree` | Use the absolute `workspace` shown. A matching registered worktree can be reused, or `argv` contains a proposed `git worktree add` command. |
| `setup_required` | No candidate is safe under the declared boundary. Stop before writing. |

Success exits 0. Invalid or ambiguous input exits 2 with JSON on stderr. `setup_required` exits 3 with JSON on stderr. Callers must use the returned absolute `workspace` as their cwd and pass it as `--root` to subsequent collective scripts.

Python callers may import `plan_workspace(root, write_paths, writable_roots, read_only_roots=(), worktree_root=None, branch=None)`. It returns the same JSON-compatible dictionary and raises `ContractError` for invalid or ambiguous input. Neither API executes the returned `argv`.

## Dedicated worktrees

Supplying `--worktree-root` selects a dedicated worktree for a mutating task even when the source checkout is clean and otherwise writable. The destination and every required target must be covered by a declared writable root. The planner will not guess an unavailable worktree parent and will not ask for one protected path to be escalated separately.

The planner validates the actual Git root, reads the exact current `HEAD`, records whether the source is dirty, and reads `git worktree list --porcelain -z`. It never stashes, resets, forces, or modifies the source. For a new destination, `argv` is an argument array that proposes creating a new branch at the exact source commit; it is data, not shell text, and the helper does not execute it.

An existing destination is reusable only when Git lists it as a worktree of the same repository and its branch matches the requested branch. Before reuse, the planner confirms that the directory still exists, its actual Git toplevel is the destination, its common Git directory matches the source, and its current branch and HEAD agree with the registered record. A directory not registered by Git, a different branch at that destination, a branch checked out elsewhere, an existing unregistered branch, or an unsafe branch name stops planning. Inspect and resolve that state explicitly; never overwrite or repair it with force, reset, or stash.

After an authorized caller executes a proposed worktree command, run the planner again. Continue only when it returns the matching registered worktree, then change cwd to the selected workspace. Inspect that workspace for existing portable `.collective/` state and resume it when it identifies the same goal; do not initialize duplicate state merely because the source checkout lacks runtime files.

If the approved worktree parent is absent from the active run's writable roots, filesystem registration or another setup step is required outside this helper. Apply that setup through the normal Codex configuration and approval path, then start a new run so its declared boundary reflects the change. Do not change permission, sandbox, trust, or approval settings as part of planning.
