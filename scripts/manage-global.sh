#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)
INSTALLER=$SCRIPT_DIR/install-global.sh
VALIDATOR=$SCRIPT_DIR/validate-global-install.sh

usage() {
  printf '%s\n' \
    "Usage: $PROGRAM_NAME MODE [--codex-home PATH] [--backup PATH]" \
    '' \
    'Manage the global academic instruction bundle.' \
    '' \
    'Modes:' \
    '  inspect    Report the resolved target and current installation.' \
    '  dry-run    Stage and validate without changing CODEX_HOME.' \
    '  install    Back up and install the global bundle.' \
    '  validate   Validate the currently installed global bundle.' \
    '  rollback   Restore the explicitly selected installation backup.' \
    '' \
    'Options:' \
    '  --codex-home PATH  Override CODEX_HOME for this invocation.' \
    '  --backup PATH      Backup directory to restore; required for rollback.' \
    '  -h, --help         Show this help.'
}

fail() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

[[ $# -gt 0 ]] || {
  usage >&2
  exit 2
}

case "$1" in
  inspect|dry-run|install|validate|rollback)
    mode=$1
    shift
    ;;
  -h|--help)
    usage
    exit 0
    ;;
  *)
    fail "unknown mode: $1"
    ;;
esac

codex_home_arg=''
backup_arg=''
while (($# > 0)); do
  case "$1" in
    --codex-home)
      (($# >= 2)) || fail '--codex-home requires a value'
      codex_home_arg=$2
      shift 2
      ;;
    --backup)
      (($# >= 2)) || fail '--backup requires a value'
      backup_arg=$2
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      fail "unknown argument: $1"
      ;;
  esac
done

if [[ "$mode" != rollback && -n "$backup_arg" ]]; then
  fail '--backup is valid only with rollback'
fi

if [[ -n "$codex_home_arg" ]]; then
  codex_home_raw=$codex_home_arg
elif [[ -n "${CODEX_HOME:-}" ]]; then
  codex_home_raw=$CODEX_HOME
else
  [[ -n "${HOME:-}" ]] || fail 'HOME is not set and CODEX_HOME was not provided'
  codex_home_raw=$HOME/.codex
fi

[[ "$codex_home_raw" == /* ]] || fail "CODEX_HOME must be an absolute path: $codex_home_raw"
case "$codex_home_raw" in
  *$'\n'*|*$'\r'*)
    fail 'CODEX_HOME must not contain newline characters'
    ;;
  */../*|*/..|*/./*|*/.)
    fail "CODEX_HOME must not contain ambiguous path components: $codex_home_raw"
    ;;
esac
[[ ! -L "$codex_home_raw" ]] || fail "CODEX_HOME must not be a symbolic link: $codex_home_raw"

codex_parent=${codex_home_raw%/*}
codex_basename=${codex_home_raw##*/}
[[ -n "$codex_parent" && -n "$codex_basename" ]] || fail "CODEX_HOME is too broad: $codex_home_raw"
[[ -d "$codex_parent" ]] || fail "the parent of CODEX_HOME does not exist: $codex_parent"
codex_parent=$(CDPATH= cd -- "$codex_parent" && pwd -P)
codex_home=$codex_parent/$codex_basename

[[ "$codex_home" != / ]] || fail 'CODEX_HOME cannot be the filesystem root'
case "$codex_home" in
  /Applications|/Library|/System|/Users|/bin|/etc|/opt|/private/tmp|/private/var|/sbin|/tmp|/usr|/var)
    fail "CODEX_HOME is too broad: $codex_home"
    ;;
esac
case "$codex_home" in
  "$REPO_ROOT"|"$REPO_ROOT"/*)
    fail 'CODEX_HOME cannot be the source repository or one of its descendants'
    ;;
esac
case "$REPO_ROOT" in
  "$codex_home"/*)
    fail 'CODEX_HOME cannot contain the source repository'
    ;;
esac
if [[ -n "${HOME:-}" && -d "$HOME" ]]; then
  physical_home=$(CDPATH= cd -- "$HOME" && pwd -P)
  [[ "$codex_home" != "$physical_home" ]] || fail 'CODEX_HOME cannot be the user home directory'
fi
[[ ! -e "$codex_home" || -d "$codex_home" ]] || fail "CODEX_HOME exists but is not a directory: $codex_home"

agents_target=$codex_home/AGENTS.md
library_target=$codex_home/academic-agent-instructions
metadata_target=$library_target/install-metadata.txt
override_target=$codex_home/AGENTS.override.md
lock_target=$codex_home/.academic-agent-install.lock
backup_parent=$codex_home/backups/academic-agent-instructions

metadata_value() {
  key=$1
  file=$2
  count=$(grep -c "^${key}=" "$file" || true)
  [[ "$count" == 1 ]] || fail "install metadata must contain exactly one ${key} entry: $file"
  sed -n "s/^${key}=//p" "$file"
}

validate_install_metadata() {
  [[ -f "$metadata_target" && ! -L "$metadata_target" ]] || fail "install metadata is missing or is a symbolic link: $metadata_target"
  installed_at=$(metadata_value installed_at_utc "$metadata_target")
  source_commit=$(metadata_value source_commit "$metadata_target")
  source_repository=$(metadata_value source_repository "$metadata_target")
  recorded_home=$(metadata_value codex_home "$metadata_target")
  recorded_backup=$(metadata_value backup_directory "$metadata_target")
  recorded_previous_agents=$(metadata_value previous_agents "$metadata_target")
  recorded_previous_library=$(metadata_value previous_library "$metadata_target")

  [[ -n "$installed_at" && -n "$source_commit" ]] || fail "install metadata has an empty time or source commit: $metadata_target"
  [[ "$source_repository" == /* ]] || fail "install metadata source_repository is not absolute: $source_repository"
  [[ "$recorded_home" == "$codex_home" ]] || fail "install metadata belongs to a different CODEX_HOME: $recorded_home"
  case "$recorded_backup" in
    "$backup_parent"/*) ;;
    *) fail "install metadata backup is outside the managed backup directory: $recorded_backup" ;;
  esac
  [[ "${recorded_backup%/*}" == "$backup_parent" ]] || fail "install metadata backup is not a direct child of the managed backup directory: $recorded_backup"
  [[ -d "$recorded_backup" && ! -L "$recorded_backup" ]] || fail "recorded backup is missing or is a symbolic link: $recorded_backup"
  recorded_backup_symlink=$(find "$recorded_backup" -type l -print -quit)
  [[ -z "$recorded_backup_symlink" ]] || fail "recorded backup contains a symbolic link: $recorded_backup_symlink"
  [[ "$recorded_previous_agents" == true || "$recorded_previous_agents" == false ]] || fail 'invalid previous_agents value in metadata'
  [[ "$recorded_previous_library" == true || "$recorded_previous_library" == false ]] || fail 'invalid previous_library value in metadata'
  if [[ "$recorded_previous_agents" == true ]]; then
    [[ -f "$recorded_backup/AGENTS.md" && ! -L "$recorded_backup/AGENTS.md" ]] || fail 'metadata requires a backed-up AGENTS.md'
  else
    [[ ! -e "$recorded_backup/AGENTS.md" && ! -L "$recorded_backup/AGENTS.md" ]] || fail 'metadata says no prior AGENTS.md existed, but the backup contains one'
  fi
  if [[ "$recorded_previous_library" == true ]]; then
    [[ -d "$recorded_backup/academic-agent-instructions" && ! -L "$recorded_backup/academic-agent-instructions" ]] || fail 'metadata requires a backed-up instruction library'
  else
    [[ ! -e "$recorded_backup/academic-agent-instructions" && ! -L "$recorded_backup/academic-agent-instructions" ]] || fail 'metadata says no prior library existed, but the backup contains one'
  fi
}

case "$mode" in
  inspect)
    command -v git >/dev/null 2>&1 || fail 'git is required'
    source_commit=$(git -C "$REPO_ROOT" rev-parse --verify HEAD 2>/dev/null) || fail 'could not resolve the source commit'
    dirty_status=$(git -C "$REPO_ROOT" status --porcelain --untracked-files=normal 2>/dev/null) || fail 'could not inspect the source worktree'
    printf 'Global academic instruction status:\n'
    printf '  Source repository: %s\n' "$REPO_ROOT"
    printf '  Source commit: %s\n' "$source_commit"
    printf '  Source worktree: %s\n' "$([[ -z "$dirty_status" ]] && printf clean || printf dirty)"
    printf '  CODEX_HOME: %s\n' "$codex_home"
    printf '  AGENTS.md: %s\n' "$([[ -f "$agents_target" ]] && printf present || printf absent)"
    printf '  Library: %s\n' "$([[ -d "$library_target" ]] && printf present || printf absent)"
    printf '  Override: %s\n' "$([[ -e "$override_target" || -L "$override_target" ]] && printf present || printf absent)"
    printf '  Install lock: %s\n' "$([[ -e "$lock_target" || -L "$lock_target" ]] && printf present || printf absent)"
    if [[ -f "$metadata_target" && ! -L "$metadata_target" ]]; then
      printf '  Metadata: %s\n' "$metadata_target"
      sed -n -e 's/^installed_at_utc=/    installed_at_utc: /p' \
        -e 's/^source_commit=/    source_commit: /p' \
        -e 's/^backup_directory=/    backup_directory: /p' "$metadata_target"
    else
      printf '  Metadata: absent\n'
    fi
    ;;
  dry-run)
    args=(--dry-run --codex-home "$codex_home")
    exec bash "$INSTALLER" "${args[@]}"
    ;;
  install)
    exec bash "$INSTALLER" --codex-home "$codex_home"
    ;;
  validate)
    [[ -d "$codex_home" ]] || fail "CODEX_HOME does not exist: $codex_home"
    [[ -f "$agents_target" && ! -L "$agents_target" ]] || fail "AGENTS.md is missing or is a symbolic link: $agents_target"
    [[ -d "$library_target" && ! -L "$library_target" ]] || fail "the instruction library is missing or is a symbolic link: $library_target"
    library_symlink=$(find "$library_target" -type l -print -quit)
    [[ -z "$library_symlink" ]] || fail "symbolic links are not allowed in the installed library: $library_symlink"
    validate_install_metadata
    exec bash "$VALIDATOR" \
      --bundle-root "$codex_home" \
      --reference-docs-root "$library_target/docs"
    ;;
  rollback)
    [[ -n "$backup_arg" ]] || fail 'rollback requires --backup PATH'
    [[ -d "$codex_home" ]] || fail "CODEX_HOME does not exist: $codex_home"
    [[ ! -e "$override_target" && ! -L "$override_target" ]] || fail "AGENTS.override.md would mask the restored installation: $override_target"
    [[ ! -L "$agents_target" ]] || fail "the current AGENTS.md is a symbolic link: $agents_target"
    [[ ! -L "$library_target" ]] || fail "the current library is a symbolic link: $library_target"
    [[ ! -L "$backup_parent" ]] || fail "the backup parent is a symbolic link: $backup_parent"
    [[ ! -e "$agents_target" || -f "$agents_target" ]] || fail "the current AGENTS.md path is not a file: $agents_target"
    [[ ! -e "$library_target" || -d "$library_target" ]] || fail "the current library path is not a directory: $library_target"
    [[ -f "$metadata_target" && ! -L "$metadata_target" ]] || fail "current install metadata is missing or is a symbolic link: $metadata_target"

    [[ "$backup_arg" == /* ]] || fail "backup must be an absolute path: $backup_arg"
    case "$backup_arg" in
      *$'\n'*|*$'\r'*|*/../*|*/..|*/./*|*/.)
        fail "backup contains unsafe path components: $backup_arg"
        ;;
    esac
    backup_parent_arg=${backup_arg%/*}
    backup_basename=${backup_arg##*/}
    [[ -d "$backup_parent_arg" && -n "$backup_basename" ]] || fail "backup does not exist: $backup_arg"
    backup_parent_physical=$(CDPATH= cd -- "$backup_parent_arg" && pwd -P)
    backup_root=$backup_parent_physical/$backup_basename
    [[ "$backup_parent_physical" == "$backup_parent" ]] || fail "backup is outside the managed backup directory: $backup_root"
    [[ -d "$backup_root" && ! -L "$backup_root" ]] || fail "backup is missing or is a symbolic link: $backup_root"
    backup_symlink=$(find "$backup_root" -type l -print -quit)
    [[ -z "$backup_symlink" ]] || fail "symbolic links are not allowed in a backup: $backup_symlink"

    recorded_backup=$(sed -n 's/^backup_directory=//p' "$metadata_target")
    previous_agents=$(sed -n 's/^previous_agents=//p' "$metadata_target")
    previous_library=$(sed -n 's/^previous_library=//p' "$metadata_target")
    [[ "$recorded_backup" == "$backup_root" ]] || fail "selected backup does not match current install metadata: $backup_root"
    [[ "$previous_agents" == true || "$previous_agents" == false ]] || fail 'invalid previous_agents value in metadata'
    [[ "$previous_library" == true || "$previous_library" == false ]] || fail 'invalid previous_library value in metadata'
    if [[ "$previous_agents" == true ]]; then
      [[ -f "$backup_root/AGENTS.md" && ! -L "$backup_root/AGENTS.md" ]] || fail 'the selected backup does not contain the previous AGENTS.md'
    elif [[ -e "$backup_root/AGENTS.md" || -L "$backup_root/AGENTS.md" ]]; then
      fail 'metadata says no prior AGENTS.md existed, but the selected backup contains one'
    fi
    if [[ "$previous_library" == true ]]; then
      [[ -d "$backup_root/academic-agent-instructions" && ! -L "$backup_root/academic-agent-instructions" ]] || fail 'the selected backup does not contain the previous library'
    elif [[ -e "$backup_root/academic-agent-instructions" || -L "$backup_root/academic-agent-instructions" ]]; then
      fail 'metadata says no prior library existed, but the selected backup contains one'
    fi

    timestamp=$(date -u '+%Y%m%dT%H%M%SZ')
    rollback_stash=$backup_parent/rollback-current-$timestamp
    suffix=0
    while [[ -e "$rollback_stash" || -L "$rollback_stash" ]]; do
      suffix=$((suffix + 1))
      rollback_stash=$backup_parent/rollback-current-$timestamp-$suffix
    done
    mkdir -- "$lock_target" 2>/dev/null || fail "another installation may be running: $lock_target"
    release_preparation_lock() {
      status=$?
      trap - EXIT HUP INT TERM
      rmdir -- "$lock_target" 2>/dev/null || true
      exit "$status"
    }
    trap release_preparation_lock EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM
    mkdir -- "$rollback_stash"

    current_agents_moved=false
    current_library_moved=false
    old_agents_restored=false
    old_library_restored=false
    rollback_finished=false

    restore_current_on_failure() {
      status=$?
      trap - EXIT HUP INT TERM
      set +e
      recovery_failed=false
      if ((status != 0)) && [[ "$rollback_finished" == false ]]; then
        printf 'Rollback failed; restoring the installation that was active before rollback.\n' >&2
        if [[ "$old_agents_restored" == true && -e "$agents_target" ]]; then
          mv -- "$agents_target" "$backup_root/AGENTS.md" || recovery_failed=true
        fi
        if [[ "$old_library_restored" == true && -e "$library_target" ]]; then
          mv -- "$library_target" "$backup_root/academic-agent-instructions" || recovery_failed=true
        fi
        if [[ "$current_agents_moved" == true && -e "$rollback_stash/AGENTS.md" ]]; then
          mv -- "$rollback_stash/AGENTS.md" "$agents_target" || recovery_failed=true
        fi
        if [[ "$current_library_moved" == true && -e "$rollback_stash/academic-agent-instructions" ]]; then
          mv -- "$rollback_stash/academic-agent-instructions" "$library_target" || recovery_failed=true
        fi
        if [[ "$recovery_failed" == true ]]; then
          printf 'Automatic recovery was incomplete; preserve and inspect: %s and %s\n' "$backup_root" "$rollback_stash" >&2
        fi
      fi
      rmdir -- "$lock_target" 2>/dev/null || true
      exit "$status"
    }
    trap restore_current_on_failure EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM

    if [[ -e "$agents_target" ]]; then
      mv -- "$agents_target" "$rollback_stash/AGENTS.md"
      current_agents_moved=true
    fi
    if [[ -e "$library_target" ]]; then
      mv -- "$library_target" "$rollback_stash/academic-agent-instructions"
      current_library_moved=true
    fi
    if [[ "$previous_agents" == true ]]; then
      mv -- "$backup_root/AGENTS.md" "$agents_target"
      old_agents_restored=true
    fi
    if [[ "$previous_library" == true ]]; then
      mv -- "$backup_root/academic-agent-instructions" "$library_target"
      old_library_restored=true
    fi
    if [[ "$previous_agents" == true ]]; then
      [[ -f "$agents_target" && ! -L "$agents_target" ]] || fail 'restored AGENTS.md failed the post-rollback type check'
    else
      [[ ! -e "$agents_target" && ! -L "$agents_target" ]] || fail 'AGENTS.md exists after rollback even though no previous file was recorded'
    fi
    if [[ "$previous_library" == true ]]; then
      [[ -d "$library_target" && ! -L "$library_target" ]] || fail 'restored library failed the post-rollback type check'
      restored_library_symlink=$(find "$library_target" -type l -print -quit)
      [[ -z "$restored_library_symlink" ]] || fail "restored library contains a symbolic link: $restored_library_symlink"
    else
      [[ ! -e "$library_target" && ! -L "$library_target" ]] || fail 'a library exists after rollback even though no previous library was recorded'
    fi
    rollback_finished=true
    trap - EXIT HUP INT TERM
    rmdir -- "$lock_target" 2>/dev/null || fail "could not remove the install lock: $lock_target"

    printf 'Restored the selected global instruction backup.\n'
    printf '  CODEX_HOME: %s\n' "$codex_home"
    printf '  Restored from: %s\n' "$backup_root"
    printf '  Replaced installation preserved at: %s\n' "$rollback_stash"
    printf 'Start a new Codex run to load the restored instruction chain.\n'
    ;;
esac
