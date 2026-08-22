#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
MAX_AGENTS_BYTES=8192
R_SPECIFIC_PATTERN='tidyverse|ggplot2|openxlsx|quarto|air\.toml|air[[:space:]]+format|rscript|rmarkdown|knitr|renv|\.rproj|\.qmd|readr|dplyr|tidyr|purrr|Rコード|RDS'

usage() {
  printf '%s\n' \
    "Usage: $PROGRAM_NAME --bundle-root PATH --reference-docs-root PATH" \
    '' \
    'Validate a staged or installed global instruction bundle.' \
    '' \
    'Options:' \
    '  --bundle-root PATH          Directory containing AGENTS.md and the library.' \
    '  --reference-docs-root PATH  Absolute docs path embedded in Markdown files.' \
    '  -h, --help                  Show this help.'
}

fail() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

bundle_root=''
reference_docs_root=''

while (($# > 0)); do
  case "$1" in
    --bundle-root)
      (($# >= 2)) || fail '--bundle-root requires a value'
      bundle_root=$2
      shift 2
      ;;
    --reference-docs-root)
      (($# >= 2)) || fail '--reference-docs-root requires a value'
      reference_docs_root=$2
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

[[ -n "$bundle_root" ]] || fail '--bundle-root is required'
[[ -n "$reference_docs_root" ]] || fail '--reference-docs-root is required'
[[ "$reference_docs_root" == /* ]] || fail '--reference-docs-root must be absolute'
case "$reference_docs_root" in
  *$'\n'*|*$'\r'*)
    fail '--reference-docs-root must not contain newline characters'
    ;;
esac
[[ -d "$bundle_root" ]] || fail "bundle root does not exist: $bundle_root"

if [[ -d "$reference_docs_root" && ! -L "$reference_docs_root" ]]; then
  reference_docs_root=$(CDPATH= cd -- "$reference_docs_root" && pwd -P)
fi

agents_file=$bundle_root/AGENTS.md
docs_dir=$bundle_root/academic-agent-instructions/docs

[[ -f "$agents_file" && ! -L "$agents_file" ]] || fail "AGENTS.md is missing or is a symbolic link: $agents_file"
[[ -d "$docs_dir" && ! -L "$docs_dir" ]] || fail "docs library is missing or is a symbolic link: $docs_dir"

symlink_path=$(find "$docs_dir" -type l -print -quit)
[[ -z "$symlink_path" ]] || fail "symbolic links are not allowed in the bundle: $symlink_path"

library_markdown_count=$(find "$docs_dir" -type f -name '*.md' -print | wc -l | tr -d '[:space:]')
((library_markdown_count > 0)) || fail 'the bundle must contain at least one library document'

agents_bytes=$(wc -c < "$agents_file" | tr -d '[:space:]')
if ((agents_bytes > MAX_AGENTS_BYTES)); then
  fail "AGENTS.md is ${agents_bytes} bytes; the limit is ${MAX_AGENTS_BYTES} bytes"
fi

placeholder_match=$(grep -En -m 1 '\{\{[^{}]+\}\}' "$agents_file" || true)
if [[ -z "$placeholder_match" ]]; then
  placeholder_match=$(grep -REn -m 1 '\{\{[^{}]+\}\}' "$docs_dir" --include='*.md' || true)
fi
[[ -z "$placeholder_match" ]] || fail "unresolved placeholder: $placeholder_match"

relative_instruction_match=$(grep -En -m 1 '(^|[^[:alnum:]_./-])docs/instruction/' "$agents_file" || true)
if [[ -z "$relative_instruction_match" ]]; then
  relative_instruction_match=$(grep -REn -m 1 '(^|[^[:alnum:]_./-])docs/instruction/' "$docs_dir" --include='*.md' || true)
fi
[[ -z "$relative_instruction_match" ]] || fail "project-relative docs/instruction reference: $relative_instruction_match"

source_relative_match=$(grep -En -m 1 '(^|[^[:alnum:]_./-])global/docs/' "$agents_file" || true)
if [[ -z "$source_relative_match" ]]; then
  source_relative_match=$(grep -REn -m 1 '(^|[^[:alnum:]_./-])global/docs/' "$docs_dir" --include='*.md' || true)
fi
[[ -z "$source_relative_match" ]] || fail "source-relative global/docs reference: $source_relative_match"

r_specific_match=$(grep -Ein -m 1 "$R_SPECIFIC_PATTERN" "$agents_file" || true)
if [[ -z "$r_specific_match" ]]; then
  r_specific_match=$(grep -REin -m 1 "$R_SPECIFIC_PATTERN" "$docs_dir" --include='*.md' || true)
fi
[[ -z "$r_specific_match" ]] || fail "R-project-specific rule remains in the global bundle: $r_specific_match"

references_file=$(mktemp "${TMPDIR:-/tmp}/global-instruction-references.XXXXXX")
cleanup() {
  rm -f -- "$references_file"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

export REFERENCE_DOCS_ROOT=$reference_docs_root
perl -ne '
  BEGIN { $root = quotemeta($ENV{"REFERENCE_DOCS_ROOT"}) }
  while (/($root\/[A-Za-z0-9_.\/-]+\.md)/g) {
    print "$1\n";
  }
' "$agents_file" > "$references_file"
find "$docs_dir" -type f -name '*.md' -exec perl -ne '
  BEGIN { $root = quotemeta($ENV{"REFERENCE_DOCS_ROOT"}) }
  while (/($root\/[A-Za-z0-9_.\/-]+\.md)/g) {
    print "$1\n";
  }
' {} + >> "$references_file"
sort -u -o "$references_file" "$references_file"

reference_count=0
while IFS= read -r reference; do
  [[ -n "$reference" ]] || continue
  reference_count=$((reference_count + 1))
  relative_path=${reference#"$reference_docs_root"/}
  [[ "$relative_path" != "$reference" ]] || fail "reference is outside the configured docs root: $reference"
  case "$relative_path" in
    ../*|*/../*|*/..)
      fail "reference escapes the configured docs root: $reference"
      ;;
  esac
  [[ -f "$docs_dir/$relative_path" && ! -L "$docs_dir/$relative_path" ]] || fail "referenced document is missing: $reference"
done < "$references_file"

((reference_count > 0)) || fail "no absolute Markdown references found under: $reference_docs_root"

printf 'Validated global instruction bundle:\n'
printf '  AGENTS.md: %s bytes\n' "$agents_bytes"
printf '  Library documents: %s\n' "$library_markdown_count"
printf '  Checked references: %s\n' "$reference_count"
