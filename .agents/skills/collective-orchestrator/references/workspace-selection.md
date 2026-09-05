# Workspace selection before collective writes

Run `workspace_plan.py` before `init_workspace.py`, before creating `.collective/`, and before delegating an operation that can write. The planner is read-only. It uses the filesystem boundaries declared by the active Codex run and read-only Git queries; it never tests access with `touch`, `mkdir`, `os.access`, `test -w`, or a trial edit, and it never creates a branch or worktree.

An operation capability such as `workspace.write` states what execution requires. It does not grant filesystem authority. Values supplied with `--writable-root` and `--read-only-root` describe the current run's effective boundary and must come from that runtime. Repository state, a config file, Unix mode bits, and this helper cannot infer or expand it.

## Plan a location

List every project-relative path that the operation may modify. The helper always adds `.collective`; for a Git repository it also adds `.gitignore`, because initialization may update both. Boundary and worktree-root arguments must be canonical absolute paths. `--root` may be the current directory (`.`) or its canonical absolute path.

`--project-root` is required and identifies the actual task project from the user's request and active project context. It is not inferred from the location of `SKILL.md`, the working directory of a helper script, or a convenient writable folder. `--root` must equal this anchor or identify one of its registered worktrees, verified against the same Git common directory. Thus an OS temporary audit directory or an unrelated skill distribution repository cannot substitute for the task project even when it is writable. For a non-Git task, `--root` must equal the explicit project anchor.

```sh
python3 <skill-dir>/scripts/workspace_plan.py \
  --root . \
  --project-root /absolute/task/project \
  --write-path src/result.json \
  --write-path reports/summary.md \
  --writable-root /absolute/task/project \
  --writable-root /absolute/approved/dedicated-parent \
  --read-only-root /absolute/task/project/.agents \
  --worktree-root /absolute/approved/dedicated-parent \
  --branch codex/collective-summary
```

Repeat boundary flags exactly as needed to represent the active run. The dedicated parent in this example may be passed as a writable root only when the active runtime declares it writable; its appearance in `--worktree-root` does not create that grant. Do not save machine-specific boundary or worktree paths in `.collective/workflow.json` or another portable workflow artifact.

Run this example from `/absolute/task/project`. For each target, the most specific enclosing boundary controls. Directory and nonexistent targets are also rejected when any declared read-only boundary lies below them, because a broad planned write could reach that protected subtree. Thus a declared read-only `.agents/` subtree remains protected even when its repository parent is writable. Conflicting declarations at the same path, path escapes, and existing symbolic-link or reparse-point components are contract errors. Canonicalizing a path does not make it an authorized task location.

The JSON result has one of these actions:

| action | meaning |
| --- | --- |
| `use_current` | Every required target in the current workspace is declared writable. |
| `use_worktree` | Use the absolute `workspace` shown. A matching registered worktree can be reused, or `argv` contains a proposed `git worktree add` command. |
| `setup_required` | No candidate is safe under the declared boundary. Stop before writing. |

Success exits 0. Invalid or ambiguous input exits 2 (argument omissions use argparse's usage error; contract errors use JSON on stderr). `setup_required` exits 3 with JSON on stderr. Results include the checked `project_root`. Callers must use the returned absolute `workspace` as their cwd and pass it as `--root` to subsequent collective scripts.

Python callers may import `plan_workspace(root, write_paths, writable_roots, read_only_roots=(), worktree_root=None, branch=None, *, project_root=...)`. The keyword-only project anchor is mandatory. It returns the same JSON-compatible dictionary and raises `ContractError` for invalid or ambiguous input. Neither API executes the returned `argv`. This is an intentional interface change: earlier callers must now supply the task anchor and honor the separate command `cwd`.

## Dedicated worktrees

Supplying `--worktree-root` selects a dedicated worktree for a mutating task even when the source checkout is clean and otherwise writable. The destination and every required target must be covered by a declared writable root. The planner will not guess an unavailable worktree parent and will not ask for one protected path to be escalated separately.

The planner validates the actual Git root, reads the exact current `HEAD`, records whether the source is dirty, and reads `git worktree list --porcelain -z`. It never stashes, resets, forces, or modifies the source. For a new destination, `argv` is an argument array that proposes creating a new branch at the exact source commit; it is data, not shell text, and the helper does not execute it. Its command prefix is exactly `git worktree add`, and `cwd` separately identifies the checked source checkout. Pass both to the execution tool. Do not convert the pair into `git -C ...`, `cd ... && git ...`, or a shell wrapper: those are different command forms for approval-prefix matching.

The existing user request can authorize scoped branch/worktree creation. Do not ask for that permission again as a conversational step. Use an existing applicable command approval when available. Matching a saved prefix does not override a runtime denial or guarantee approval-free execution; any remaining required approval must use the normal runtime mechanism, without changing tools or paths to evade it.

An existing destination is reusable only when Git lists it as a worktree of the same repository and its branch matches the requested branch. Before reuse, the planner confirms that the directory still exists, its actual Git toplevel is the destination, its common Git directory matches the source, and its current branch and HEAD agree with the registered record. A directory not registered by Git, a different branch at that destination, a branch checked out elsewhere, an existing unregistered branch, or an unsafe branch name stops planning. Inspect and resolve that state explicitly; never overwrite or repair it with force, reset, or stash.

After an authorized caller executes a proposed worktree command, run the planner again. Continue only when it returns the matching registered worktree, then change cwd to the selected workspace. Inspect that workspace for existing portable `.collective/` state and resume it when it identifies the same goal; do not initialize duplicate state merely because the source checkout lacks runtime files.

Once a task worktree is selected, use it as `--root` with the original `--project-root` and omit `--worktree-root` when checking its output paths. That verifies `use_current` inside the already selected worktree rather than requesting another branch. All operators use that same execution workspace.

## State and artifact placement

Keep runtime state in the selected workspace's `.collective/`, temporary notes in `.collective/artifacts/temporary/`, and accepted reports in `.collective/artifacts/accepted/` or the project's agreed output directory. Do not initialize a second workflow in an OS temporary directory, home, or another checkout. A writable `/private/tmp` declaration is a permission boundary, not a project-selection instruction. Isolated fixtures created and cleaned by automated unit tests may use the test runner's temporary directories; the active task's audit trail and deliverables may not use that exception.

Compiled contracts specify the selected root and artifact directories. Before any delegated write, verify that the operator's actual profile and runtime permit that path. A read-only operator returns results for Root to record; it must not attempt an artifact edit or select another directory. If a previous attempt already left files outside the task workspace, preserve them and report their location. Reconcile ownership and provenance before any explicitly scoped transfer; do not silently delete, move, or reinitialize recovery state.

If the approved worktree parent is absent from the active run's writable roots, filesystem registration or another setup step is required outside this helper. Apply that setup through the normal Codex configuration and approval path, then start a new run so its declared boundary reflects the change. Do not change permission, sandbox, trust, or approval settings as part of planning.
