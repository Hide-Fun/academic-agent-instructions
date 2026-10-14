#!/usr/bin/env bash

set -euo pipefail

PROGRAM_NAME=${0##*/}
MAX_AGENTS_BYTES=8192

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

masked_pattern_in_file() {
  RULE_PATTERN=$1 REFERENCE_DOCS_ROOT=$reference_docs_root perl -0777 -ne '
    BEGIN {
      $root = quotemeta($ENV{"REFERENCE_DOCS_ROOT"});
      $pattern = $ENV{"RULE_PATTERN"};
      $found = 0;
    }
    s/$root//gi;
    if (/$pattern/m) {
      print "$ARGV\n";
      $found = 1;
    }
    END { exit($found ? 0 : 1) }
  ' "$2"
}

find_masked_pattern() {
  pattern=$1
  if masked_pattern_in_file "$pattern" "$agents_file"; then
    return 0
  fi
  while IFS= read -r markdown_file; do
    if masked_pattern_in_file "$pattern" "$markdown_file"; then
      return 0
    fi
  done < <(find "$docs_dir" -type f -name '*.md' -print)
  return 1
}

relative_instruction_match=''
if relative_instruction_match=$(find_masked_pattern '(^|[^[:alnum:]_./-])docs/instruction/'); then
  :
fi
[[ -z "$relative_instruction_match" ]] || fail "project-relative docs/instruction reference: $relative_instruction_match"

source_relative_match=''
if source_relative_match=$(find_masked_pattern '(^|[^[:alnum:]_./-])global/docs/'); then
  :
fi
[[ -z "$source_relative_match" ]] || fail "source-relative global/docs reference: $source_relative_match"

r_specific_in_file() {
  REFERENCE_DOCS_ROOT=$reference_docs_root GLOBAL_AGENTS_FILE=$agents_file perl -0777 -ne '
    BEGIN { $root = quotemeta($ENV{"REFERENCE_DOCS_ROOT"}); $found = 0 }
    s/$root//gi;
    # Permit only the operational tokens in the approved AGENTS table rows.
    if ($ARGV eq $ENV{"GLOBAL_AGENTS_FILE"}) {
      s{^(\| xlsx/xls形式の表データ更新 \|[^\r\n]*)}{$x=$1; $x =~ s/\bopenxlsx\b//g; $x}gme;
      s{^(\| report/bookの生成・修正 \|[^\r\n]*)}{$x=$1; $x =~ s/\bquarto\b//g; $x}gme;
      s{^(\| 保存済みRDSのsummary出力 \|[^\r\n]*)}{$x=$1; $x =~ s/RDS//g; $x}gme;
    }
    if (/(?<![A-Za-z0-9_])(?:tidyverse|ggplot2|openxlsx|quarto|air\.toml|air\s+format|rscript|rmarkdown|knitr|renv|\.rproj|\.qmd|readr|dplyr|tidyr|purrr|RDS)(?![A-Za-z0-9_])/i || /Rコード/) {
      print "$ARGV\n";
      $found = 1;
    }
    END { exit($found ? 0 : 1) }
  ' "$1"
}

r_specific_match=''
if r_specific_match=$(r_specific_in_file "$agents_file"); then
  :
else
  while IFS= read -r markdown_file; do
    if r_specific_match=$(r_specific_in_file "$markdown_file"); then
      break
    fi
  done < <(find "$docs_dir" -type f -name '*.md' -print)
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
