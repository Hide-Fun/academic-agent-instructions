#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
template_root="$(cd "$script_dir/.." && pwd)"
source_hook="$template_root/hooks/pre-commit"

git rev-parse --show-toplevel >/dev/null
configured_hooks_path="$(git config --path --get core.hooksPath || true)"

if [[ -n "$configured_hooks_path" ]]; then
  printf 'core.hooksPath is already configured: %s\n' "$configured_hooks_path" >&2
  printf 'Merge the PDF/SVG hook into the configured hook directory manually.\n' >&2
  exit 3
fi

hooks_dir="$(git rev-parse --git-path hooks)"
target_hook="$hooks_dir/pre-commit"

if [[ ! -f "$source_hook" ]]; then
  printf 'Hook source not found: %s\n' "$source_hook" >&2
  exit 1
fi

if [[ -e "$target_hook" || -L "$target_hook" ]]; then
  if cmp -s "$source_hook" "$target_hook"; then
    chmod +x "$target_hook"
    printf 'PDF/SVG pre-commit hook is already installed: %s\n' "$target_hook"
    exit 0
  fi

  printf 'Existing pre-commit hook was not overwritten: %s\n' "$target_hook" >&2
  printf 'Review both hooks and merge them manually if both behaviors are required.\n' >&2
  exit 2
fi

mkdir -p "$hooks_dir"
cp "$source_hook" "$target_hook"
chmod +x "$target_hook"
printf 'Installed PDF/SVG pre-commit hook: %s\n' "$target_hook"
