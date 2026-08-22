#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)
VALIDATOR=$SCRIPT_DIR/validate-global-install.sh
SOURCE_AGENTS=$REPO_ROOT/global/AGENTS.md.in
SOURCE_DOCS=$REPO_ROOT/global/docs
REFERENCE_DOCS_ROOT=/opt/codex/academic-agent-instructions/docs

fail() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

if (($# > 0)); then
  case "$1" in
    -h|--help)
      printf 'Usage: %s\n' "$PROGRAM_NAME"
      printf 'Validate global/ without installing it. A dirty worktree is allowed.\n'
      exit 0
      ;;
    *)
      fail "unknown argument: $1"
      ;;
  esac
fi

command -v perl >/dev/null 2>&1 || fail 'perl is required'
[[ -f "$SOURCE_AGENTS" && ! -L "$SOURCE_AGENTS" ]] || fail "source template is missing or is a symbolic link: $SOURCE_AGENTS"
[[ -d "$SOURCE_DOCS" && ! -L "$SOURCE_DOCS" ]] || fail "source library is missing or is a symbolic link: $SOURCE_DOCS"
[[ -f "$VALIDATOR" && ! -L "$VALIDATOR" ]] || fail "validator is missing or is a symbolic link: $VALIDATOR"

source_symlink=$(find "$REPO_ROOT/global" -type l -print -quit)
[[ -z "$source_symlink" ]] || fail "symbolic links are not allowed in the source bundle: $source_symlink"

grep -q '{{GLOBAL_DOCS_ROOT}}' "$SOURCE_AGENTS" || fail 'AGENTS.md.in does not contain {{GLOBAL_DOCS_ROOT}}'
grep -Rq '{{GLOBAL_DOCS_ROOT}}' "$SOURCE_DOCS" --include='*.md' || fail 'global/docs does not contain {{GLOBAL_DOCS_ROOT}}'

stage_dir=$(mktemp -d "${TMPDIR:-/tmp}/global-distribution-check.XXXXXX")
cleanup() {
  rm -rf -- "$stage_dir"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

bundle_root=$stage_dir/bundle
staged_library=$bundle_root/academic-agent-instructions
mkdir -p -- "$staged_library"
cp -- "$SOURCE_AGENTS" "$bundle_root/AGENTS.md"
cp -R -- "$SOURCE_DOCS" "$staged_library/docs"

while IFS= read -r markdown_file; do
  GLOBAL_DOCS_ROOT=$REFERENCE_DOCS_ROOT perl -pi -e 's/\{\{GLOBAL_DOCS_ROOT\}\}/$ENV{"GLOBAL_DOCS_ROOT"}/g' "$markdown_file"
done < <(find "$bundle_root" -type f -name '*.md' -print)

bash "$VALIDATOR" --bundle-root "$bundle_root" --reference-docs-root "$REFERENCE_DOCS_ROOT"
printf 'Validated source distribution: %s\n' "$REPO_ROOT/global"
