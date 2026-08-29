#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)
SKILLS_ROOT=$REPO_ROOT/.agents/skills

fail() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

[[ -d "$SKILLS_ROOT" && ! -L "$SKILLS_ROOT" ]] || fail "skills root is missing or is a symbolic link: $SKILLS_ROOT"
source_symlink=$(find "$SKILLS_ROOT" -type l -print -quit)
[[ -z "$source_symlink" ]] || fail "personal Skill sources must not contain symbolic links: $source_symlink"

checked=0
for skill_dir in "$SKILLS_ROOT"/*; do
  [[ -d "$skill_dir" ]] || continue
  name=${skill_dir##*/}
  case "$name" in
    ''|*[!a-z0-9-]*) fail "invalid Skill directory name: $name" ;;
  esac
  skill_file=$skill_dir/SKILL.md
  [[ -f "$skill_file" ]] || fail "SKILL.md is missing: $skill_dir"
  frontmatter_name=$(sed -n '/^name:/ { s/^name:[[:space:]]*//; s/[[:space:]]*$//; p; q; }' "$skill_file")
  frontmatter_name=${frontmatter_name#\"}
  frontmatter_name=${frontmatter_name%\"}
  frontmatter_name=${frontmatter_name#\'}
  frontmatter_name=${frontmatter_name%\'}
  [[ "$frontmatter_name" == "$name" ]] || fail "frontmatter name does not match directory: $name != ${frontmatter_name:-<missing>}"
  checked=$((checked + 1))
done
[[ "$checked" -gt 0 ]] || fail "no personal Skills found under $SKILLS_ROOT"

while IFS= read -r shell_file; do
  [[ -n "$shell_file" ]] || continue
  bash -n "$shell_file"
done < <(find "$SKILLS_ROOT" "$REPO_ROOT/scripts" -type f -name '*.sh' -print)

if command -v python3 >/dev/null 2>&1; then
  while IFS= read -r python_file; do
    [[ -n "$python_file" ]] || continue
    python3 -c 'import ast, pathlib, sys; ast.parse(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"), filename=sys.argv[1])' "$python_file"
  done < <(find "$SKILLS_ROOT" -type f -name '*.py' -print)
fi

if command -v Rscript >/dev/null 2>&1; then
  while IFS= read -r r_file; do
    [[ -n "$r_file" ]] || continue
    Rscript -e 'parse(file = commandArgs(trailingOnly = TRUE)[1])' "$r_file" >/dev/null
  done < <(find "$SKILLS_ROOT" -type f -name '*.R' -print)
fi

printf 'personal Skills checked: %s\n' "$checked"
