#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)
SOURCE_ROOT=$REPO_ROOT/.agents/skills

usage() {
  printf '%s\n' \
    "Usage: $PROGRAM_NAME MODE [--codex-home PATH] [--skill NAME ...] [--backup PATH]" \
    '' \
    'Manage links from CODEX_HOME/skills to this repository.' \
    '' \
    'Modes:' \
    '  inspect    Report selected skills and their global link states.' \
    '  dry-run    Report changes required to link selected skills.' \
    '  install    Back up conflicts and create repository-backed links.' \
    '  validate   Require selected skills to have the expected links.' \
    '  rollback   Restore an explicitly selected install backup.' \
    '  retire-inspect / retire-dry-run / retire / retire-validate / retire-rollback' \
    '             Manage explicitly selected registered dangling links (Python 3).' \
    '             Retirement-only --source-repo PATH selects a same-repository checkout.' \
    '' \
    'Options:' \
    '  --codex-home PATH  Override CODEX_HOME for this invocation.' \
    '  --skill NAME       Select an exact skill name; repeat for multiple skills.' \
    '                     Omit only for the complete repository skill set.' \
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
  retire-inspect|retire-dry-run|retire|retire-validate|retire-rollback)
    command -v python3 >/dev/null 2>&1 || fail 'Python 3 is required for retired-link management'
    exec python3 "$SCRIPT_DIR/manage-retired-skill-links.py" "$@"
    ;;
esac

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
selected_names=''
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
    --skill)
      (($# >= 2)) || fail '--skill requires a value'
      case "$2" in
        ''|*[!a-z0-9-]*) fail "invalid selected skill name: $2" ;;
      esac
      selected_names=${selected_names}${2}$'\n'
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
if [[ "$mode" == rollback && -z "$backup_arg" ]]; then
  fail '--backup is required for rollback'
fi
if [[ "$mode" == rollback && -n "$selected_names" ]]; then
  fail '--skill is not valid with rollback; the backup defines its scope'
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
  *$'\n'*|*$'\r'*) fail 'CODEX_HOME must not contain newline characters' ;;
  */../*|*/..|*/./*|*/.) fail "CODEX_HOME must not contain ambiguous path components: $codex_home_raw" ;;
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
  "$REPO_ROOT"|"$REPO_ROOT"/*) fail 'CODEX_HOME cannot be the source repository or one of its descendants' ;;
esac
case "$REPO_ROOT" in
  "$codex_home"/*) fail 'CODEX_HOME cannot contain the source repository' ;;
esac
if [[ -n "${HOME:-}" && -d "$HOME" ]]; then
  physical_home=$(CDPATH= cd -- "$HOME" && pwd -P)
  [[ "$codex_home" != "$physical_home" ]] || fail 'CODEX_HOME cannot be the user home directory'
fi
[[ ! -e "$codex_home" || -d "$codex_home" ]] || fail "CODEX_HOME exists but is not a directory: $codex_home"

[[ -d "$SOURCE_ROOT" && ! -L "$SOURCE_ROOT" ]] || fail "skill source is missing or is a symbolic link: $SOURCE_ROOT"
source_symlink=$(find "$SOURCE_ROOT" -type l -print -quit)
[[ -z "$source_symlink" ]] || fail "repository skills must not contain symbolic links: $source_symlink"

skill_names=''
for source in "$SOURCE_ROOT"/*; do
  [[ -d "$source" && -f "$source/SKILL.md" ]] || continue
  name=${source##*/}
  case "$name" in
    ''|*[!a-z0-9-]*) fail "invalid skill directory name: $name" ;;
  esac
  skill_names=${skill_names}${name}$'\n'
done
[[ -n "$skill_names" ]] || fail "no skills found under $SOURCE_ROOT"
if [[ -n "$selected_names" ]]; then
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    [[ -d "$SOURCE_ROOT/$name" && -f "$SOURCE_ROOT/$name/SKILL.md" ]] || fail "unknown repository skill: $name"
  done <<< "$selected_names"
  skill_names=$(printf '%s' "$selected_names" | LC_ALL=C sort -u)$'\n'
fi

skills_target=$codex_home/skills
backup_parent=$codex_home/backups/personal-skills

is_expected_link() {
  target=$1
  source=$2
  [[ -L "$target" ]] || return 1
  resolved_target=$(CDPATH= cd -- "$target" 2>/dev/null && pwd -P) || return 1
  [[ "$resolved_target" == "$source" ]]
}

print_state() {
  current_name=$1
  current_source=$SOURCE_ROOT/$current_name
  current_target=$skills_target/$current_name
  if is_expected_link "$current_target" "$current_source"; then
    printf 'linked\t%s\t%s\n' "$current_name" "$current_source"
  elif [[ -L "$current_target" ]]; then
    printf 'different-link\t%s\t%s\n' "$current_name" "$(readlink "$current_target")"
  elif [[ -e "$current_target" ]]; then
    printf 'existing-path\t%s\t%s\n' "$current_name" "$current_target"
  else
    printf 'missing\t%s\t%s\n' "$current_name" "$current_target"
  fi
}

if [[ "$mode" == inspect || "$mode" == dry-run ]]; then
  printf 'source_root=%s\n' "$SOURCE_ROOT"
  printf 'codex_home=%s\n' "$codex_home"
  printf 'skills_target=%s\n' "$skills_target"
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    if [[ "$mode" == inspect ]]; then
      print_state "$name"
    elif is_expected_link "$skills_target/$name" "$SOURCE_ROOT/$name"; then
      printf 'keep\t%s\n' "$name"
    elif [[ -e "$skills_target/$name" || -L "$skills_target/$name" ]]; then
      printf 'backup-and-link\t%s\n' "$name"
    else
      printf 'link\t%s\n' "$name"
    fi
  done <<< "$skill_names"
  exit 0
fi

if [[ "$mode" == validate ]]; then
  [[ -d "$codex_home" && ! -L "$codex_home" ]] || fail "CODEX_HOME is missing or is a symbolic link: $codex_home"
  [[ -d "$skills_target" && ! -L "$skills_target" ]] || fail "skills target is missing or is a symbolic link: $skills_target"
  failures=0
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    if is_expected_link "$skills_target/$name" "$SOURCE_ROOT/$name"; then
      printf 'ok\t%s\n' "$name"
    else
      printf 'invalid\t%s\n' "$name" >&2
      failures=$((failures + 1))
    fi
  done <<< "$skill_names"
  [[ "$failures" -eq 0 ]] || fail "$failures personal skill link(s) failed validation"
  printf 'validated=%s\n' "$(printf '%s' "$skill_names" | sed '/^$/d' | wc -l | tr -d ' ')"
  exit 0
fi

if [[ "$mode" == rollback ]]; then
  [[ "$backup_arg" == /* ]] || fail "backup path must be absolute: $backup_arg"
  backup_arg_parent=${backup_arg%/*}
  backup_arg_name=${backup_arg##*/}
  [[ -d "$backup_arg_parent" && -n "$backup_arg_name" ]] || fail "backup path is invalid: $backup_arg"
  backup_root=$(CDPATH= cd -- "$backup_arg_parent" && pwd -P)/$backup_arg_name
  expected_backup_parent=$backup_parent
  if [[ -d "$backup_parent" ]]; then
    expected_backup_parent=$(CDPATH= cd -- "$backup_parent" && pwd -P)
  fi
  case "$backup_root" in
    "$expected_backup_parent"/*) ;;
    *) fail "backup is outside the personal skill backup directory: $backup_root" ;;
  esac
  [[ -d "$backup_root" && ! -L "$backup_root" ]] || fail "backup is missing or is a symbolic link: $backup_root"
  [[ -f "$backup_root/completed" && -f "$backup_root/managed.txt" && -f "$backup_root/replaced.txt" ]] || fail "backup metadata is incomplete: $backup_root"
  backup_symlink=$(find "$backup_root/existing" -type l -print -quit 2>/dev/null || true)
  if [[ -n "$backup_symlink" ]]; then
    : # Legacy global links are expected backup artifacts.
  fi
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    case "$name" in ''|*[!a-z0-9-]*) fail "invalid skill name in backup: $name" ;; esac
    is_expected_link "$skills_target/$name" "$SOURCE_ROOT/$name" || fail "refusing rollback because the current target changed: $skills_target/$name"
  done < "$backup_root/managed.txt"
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    unlink "$skills_target/$name"
    if [[ -e "$backup_root/existing/$name" || -L "$backup_root/existing/$name" ]]; then
      mv "$backup_root/existing/$name" "$skills_target/$name"
    fi
  done < "$backup_root/managed.txt"
  printf 'rolled_back=%s\n' "$backup_root"
  exit 0
fi

[[ "$mode" == install ]] || fail "unsupported mode: $mode"
mkdir -p "$codex_home"
[[ ! -L "$codex_home" ]] || fail "CODEX_HOME must not be a symbolic link: $codex_home"
if [[ -e "$skills_target" ]]; then
  [[ -d "$skills_target" && ! -L "$skills_target" ]] || fail "skills target must be a real directory: $skills_target"
else
  mkdir "$skills_target"
fi

changes=0
while IFS= read -r name; do
  [[ -n "$name" ]] || continue
  is_expected_link "$skills_target/$name" "$SOURCE_ROOT/$name" || changes=$((changes + 1))
done <<< "$skill_names"
if [[ "$changes" -eq 0 ]]; then
  printf 'already_linked=%s\n' "$(printf '%s' "$skill_names" | sed '/^$/d' | wc -l | tr -d ' ')"
  exit 0
fi

mkdir -p "$backup_parent"
[[ -d "$backup_parent" && ! -L "$backup_parent" ]] || fail "backup directory must be a real directory: $backup_parent"
timestamp=$(date -u +%Y%m%dT%H%M%SZ)
backup_root=$backup_parent/$timestamp
suffix=0
while [[ -e "$backup_root" || -L "$backup_root" ]]; do
  suffix=$((suffix + 1))
  backup_root=$backup_parent/$timestamp-$suffix
done
mkdir -p "$backup_root/existing"
: > "$backup_root/managed.txt"
: > "$backup_root/replaced.txt"
: > "$backup_root/created.txt"
: > "$backup_root/linked.txt"
printf '%s\n' "$SOURCE_ROOT" > "$backup_root/source-root.txt"

recover_install() {
  status=$?
  trap - ERR INT TERM
  set +e
  recovery_incomplete=0
  if [[ -f "$backup_root/managed.txt" ]]; then
    while IFS= read -r recover_name; do
      [[ -n "$recover_name" ]] || continue
      recover_target=$skills_target/$recover_name
      if is_expected_link "$recover_target" "$SOURCE_ROOT/$recover_name"; then
        unlink "$recover_target"
      fi
      if [[ -e "$backup_root/existing/$recover_name" || -L "$backup_root/existing/$recover_name" ]]; then
        if [[ -e "$recover_target" || -L "$recover_target" ]]; then
          printf 'error: recovery target is occupied: %s\n' "$recover_target" >&2
          recovery_incomplete=1
        else
          mv "$backup_root/existing/$recover_name" "$recover_target" || recovery_incomplete=1
        fi
      fi
    done < "$backup_root/managed.txt"
  fi
  if [[ "$recovery_incomplete" -eq 0 ]]; then
    printf 'error: install failed; prior targets were restored; preserved backup=%s\n' "$backup_root" >&2
  else
    printf 'error: install failed and recovery was incomplete; preserved backup=%s\n' "$backup_root" >&2
  fi
  exit "$status"
}
trap recover_install ERR INT TERM

while IFS= read -r name; do
  [[ -n "$name" ]] || continue
  source=$SOURCE_ROOT/$name
  target=$skills_target/$name
  if is_expected_link "$target" "$source"; then
    continue
  fi
  printf '%s\n' "$name" >> "$backup_root/managed.txt"
  if [[ -e "$target" || -L "$target" ]]; then
    mv "$target" "$backup_root/existing/$name"
    printf '%s\n' "$name" >> "$backup_root/replaced.txt"
  else
    printf '%s\n' "$name" >> "$backup_root/created.txt"
  fi
  ln -s "$source" "$target"
  printf '%s\n' "$name" >> "$backup_root/linked.txt"
done <<< "$skill_names"

touch "$backup_root/completed"
trap - ERR INT TERM
printf 'linked=%s\n' "$changes"
printf 'backup=%s\n' "$backup_root"
printf 'source_root=%s\n' "$SOURCE_ROOT"
printf 'codex_home=%s\n' "$codex_home"
