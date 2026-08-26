#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)
VALIDATOR=$SCRIPT_DIR/validate-global-install.sh

usage() {
  printf '%s\n' \
    "Usage: $PROGRAM_NAME [--dry-run] [--codex-home PATH]" \
    '' \
    'Install the global academic instruction bundle with backup and validation.' \
    '' \
    'Options:' \
    '  --dry-run          Stage and validate without changing CODEX_HOME.' \
    '  --codex-home PATH  Override CODEX_HOME for this invocation.' \
    '  -h, --help         Show this help.'
}

fail() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

dry_run=false
codex_home_arg=''

while (($# > 0)); do
  case "$1" in
    --dry-run)
      dry_run=true
      shift
      ;;
    --codex-home)
      (($# >= 2)) || fail '--codex-home requires a value'
      codex_home_arg=$2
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

command -v git >/dev/null 2>&1 || fail 'git is required'
command -v perl >/dev/null 2>&1 || fail 'perl is required'
[[ -f "$VALIDATOR" && ! -L "$VALIDATOR" ]] || fail "validator is missing or is a symbolic link: $VALIDATOR"

git_root=$(git -C "$REPO_ROOT" rev-parse --show-toplevel 2>/dev/null) || fail 'the installer must run from a Git worktree'
git_root=$(CDPATH= cd -- "$git_root" && pwd -P)
[[ "$git_root" == "$REPO_ROOT" ]] || fail "unexpected Git root: $git_root"

dirty_status=$(git -C "$REPO_ROOT" status --porcelain --untracked-files=normal)
[[ -z "$dirty_status" ]] || fail 'the source worktree is dirty; commit or remove all changes before installation'
source_commit=$(git -C "$REPO_ROOT" rev-parse --verify HEAD)

source_agents=$REPO_ROOT/global/AGENTS.md.in
source_docs=$REPO_ROOT/global/docs
[[ -f "$source_agents" && ! -L "$source_agents" ]] || fail "source template is missing or is a symbolic link: $source_agents"
[[ -d "$source_docs" && ! -L "$source_docs" ]] || fail "source library is missing or is a symbolic link: $source_docs"
source_symlink=$(find "$REPO_ROOT/global" -type l -print -quit)
[[ -z "$source_symlink" ]] || fail "symbolic links are not allowed in the source bundle: $source_symlink"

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
esac
case "$codex_home_raw" in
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
docs_target=$library_target/docs
override_target=$codex_home/AGENTS.override.md
backup_parent=$codex_home/backups/academic-agent-instructions
timestamp=$(date -u '+%Y%m%dT%H%M%SZ')
installed_at=$(date -u '+%Y-%m-%dT%H:%M:%SZ')
backup_root=$backup_parent/$timestamp

[[ ! -e "$override_target" && ! -L "$override_target" ]] || fail "AGENTS.override.md would mask the installation: $override_target"
[[ ! -L "$agents_target" ]] || fail "the existing AGENTS.md is a symbolic link: $agents_target"
[[ ! -L "$library_target" ]] || fail "the existing library is a symbolic link: $library_target"
[[ ! -L "$codex_home/backups" ]] || fail "the backup directory is a symbolic link: $codex_home/backups"
[[ ! -L "$backup_parent" ]] || fail "the instruction backup directory is a symbolic link: $backup_parent"
[[ ! -e "$agents_target" || -f "$agents_target" ]] || fail "the existing AGENTS.md path is not a file: $agents_target"
[[ ! -e "$library_target" || -d "$library_target" ]] || fail "the existing library path is not a directory: $library_target"

previous_agents=false
previous_library=false
[[ -e "$agents_target" ]] && previous_agents=true
[[ -e "$library_target" ]] && previous_library=true

stage_dir=''
lock_dir=''
install_started=false
old_agents_moved=false
old_library_moved=false
new_agents_placed=false
new_library_placed=false

cleanup() {
  status=$?
  trap - EXIT HUP INT TERM
  set +e
  restore_failed=false

  if ((status != 0)) && [[ "$install_started" == true ]]; then
    printf 'Installation failed; restoring the previous installation.\n' >&2
    if [[ "$new_agents_placed" == true && -e "$agents_target" ]]; then
      mv -- "$agents_target" "$stage_dir/failed-AGENTS.md" || restore_failed=true
    fi
    if [[ "$new_library_placed" == true && -e "$library_target" ]]; then
      mv -- "$library_target" "$stage_dir/failed-library" || restore_failed=true
    fi
    if [[ "$old_agents_moved" == true && -e "$backup_root/AGENTS.md" ]]; then
      mv -- "$backup_root/AGENTS.md" "$agents_target" || restore_failed=true
    fi
    if [[ "$old_library_moved" == true && -e "$backup_root/academic-agent-instructions" ]]; then
      mv -- "$backup_root/academic-agent-instructions" "$library_target" || restore_failed=true
    fi
    if [[ "$restore_failed" == true ]]; then
      printf 'Automatic restoration was incomplete; preserve and inspect: %s\n' "$backup_root" >&2
    fi
  fi

  if [[ -n "$stage_dir" && -d "$stage_dir" ]]; then
    rm -rf -- "$stage_dir"
  fi
  if [[ -n "$lock_dir" && -d "$lock_dir" ]]; then
    rmdir -- "$lock_dir" 2>/dev/null || true
  fi
  exit "$status"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

if [[ "$dry_run" == true ]]; then
  stage_dir=$(mktemp -d "${TMPDIR:-/tmp}/academic-agent-install.XXXXXX")
else
  if [[ ! -e "$codex_home" ]]; then
    mkdir -- "$codex_home"
  fi
  [[ -d "$codex_home" ]] || fail "CODEX_HOME is not a directory: $codex_home"
  lock_dir=$codex_home/.academic-agent-install.lock
  mkdir -- "$lock_dir" 2>/dev/null || fail "another installation may be running: $lock_dir"
  stage_dir=$(mktemp -d "$codex_home/.academic-agent-stage.XXXXXX")
fi

bundle_root=$stage_dir/bundle
staged_library=$bundle_root/academic-agent-instructions
mkdir -p -- "$staged_library"
cp -- "$source_agents" "$bundle_root/AGENTS.md"
cp -R -- "$source_docs" "$staged_library/docs"

while IFS= read -r markdown_file; do
  GLOBAL_DOCS_ROOT=$docs_target perl -pi -e 's/\{\{GLOBAL_DOCS_ROOT\}\}/$ENV{"GLOBAL_DOCS_ROOT"}/g' "$markdown_file"
done < <(find "$bundle_root" -type f -name '*.md' -print)

cat > "$staged_library/install-metadata.txt" <<EOF
installed_at_utc=$installed_at
source_commit=$source_commit
source_repository=$REPO_ROOT
codex_home=$codex_home
backup_directory=$backup_root
previous_agents=$previous_agents
previous_library=$previous_library
EOF

bash "$VALIDATOR" --bundle-root "$bundle_root" --reference-docs-root "$docs_target"

if [[ "$dry_run" == true ]]; then
  printf 'Dry run completed; CODEX_HOME was not changed.\n'
  printf '  Target AGENTS.md: %s\n' "$agents_target"
  printf '  Target library: %s\n' "$library_target"
  printf '  Future backup: %s\n' "$backup_root"
  exit 0
fi

[[ ! -e "$backup_root" ]] || fail "backup path already exists: $backup_root"
mkdir -p -- "$backup_root"
install_started=true

if [[ "$previous_agents" == true ]]; then
  mv -- "$agents_target" "$backup_root/AGENTS.md"
  old_agents_moved=true
fi
if [[ "$previous_library" == true ]]; then
  mv -- "$library_target" "$backup_root/academic-agent-instructions"
  old_library_moved=true
fi

mv -- "$bundle_root/AGENTS.md" "$agents_target"
new_agents_placed=true
mv -- "$staged_library" "$library_target"
new_library_placed=true

bash "$VALIDATOR" --bundle-root "$codex_home" --reference-docs-root "$docs_target"
install_started=false
if ! rmdir -- "$lock_dir"; then
  fail "installation succeeded but the install lock could not be removed: $lock_dir"
fi
lock_dir=''

printf 'Installed global academic instructions.\n'
printf '  AGENTS.md: %s\n' "$agents_target"
printf '  Library: %s\n' "$library_target"
printf '  Backup: %s\n' "$backup_root"
printf 'Start a new Codex run to load the new instruction chain.\n'
