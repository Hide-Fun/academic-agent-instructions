#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)

usage() {
  printf '%s\n' \
    "Usage: $PROGRAM_NAME MODE [--codex-home PATH] [--source-cache PATH] [--offline]" \
    '' \
    'Set up every repository-backed personal Skill and every commit-locked Skill.' \
    '' \
    'Modes:' \
    '  inspect    Report personal links, locked Skills, system Skills, and runtimes.' \
    '  dry-run    Report changes without downloading or modifying files.' \
    '  install    Install locked Skills, then link personal Skills.' \
    '  validate   Validate locked Skills, system Skills, and personal links.' \
    '' \
    'Options:' \
    '  --codex-home PATH   Override CODEX_HOME for both managers.' \
    '  --source-cache PATH Reuse or populate commit-pinned GitHub archives.' \
    '  --offline           Refuse network access; require every archive in the cache.' \
    '  -h, --help          Show this help.'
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
  inspect|dry-run|install|validate)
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

codex_home=''
source_cache=''
offline=false
while (($# > 0)); do
  case "$1" in
    --codex-home)
      (($# >= 2)) || fail '--codex-home requires a value'
      codex_home=$2
      shift 2
      ;;
    --source-cache)
      (($# >= 2)) || fail '--source-cache requires a value'
      source_cache=$2
      shift 2
      ;;
    --offline)
      offline=true
      shift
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

command -v python3 >/dev/null 2>&1 || fail 'python3 is required for locked Skill setup'
if [[ "$offline" == true && -z "$source_cache" ]]; then
  fail '--offline requires --source-cache'
fi

locked_args=("$mode")
personal_args=("$mode")
if [[ -n "$codex_home" ]]; then
  locked_args+=(--codex-home "$codex_home")
  personal_args+=(--codex-home "$codex_home")
fi
if [[ -n "$source_cache" ]]; then
  locked_args+=(--source-cache "$source_cache")
fi
if [[ "$offline" == true ]]; then
  locked_args+=(--offline)
fi

printf 'locked_skills\n'
python3 "$SCRIPT_DIR/manage-locked-skills.py" "${locked_args[@]}"
printf 'personal_skills\n'
bash "$SCRIPT_DIR/manage-personal-skills.sh" "${personal_args[@]}"
