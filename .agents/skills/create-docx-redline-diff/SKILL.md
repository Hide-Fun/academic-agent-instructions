---
name: create-docx-redline-diff
description: Compare an original and revised DOCX manuscript and create a granular tracked-change comparison copy. Use for two-version redlines, including citation differences; not general citation editing.
---

# Create DOCX Redline Diff

Create a new `.docx` from the original manuscript expressing the revised manuscript's text and direct run formatting as narrow tracked changes (`w:del`, `w:ins`, `w:rPrChange`), while keeping both inputs untouched.

## 1. Resolve inputs and preflight

1. Resolve original and revised roles from explicit user labels or unambiguous names (`元原稿`/`original` vs `変更後`/`revised`). Never infer roles from modification time; ask only when roles remain ambiguous.
2. Run the read-only preflight internally to detect structural blockers (do not pause for confirmation when defaults apply):

```bash
python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx --preflight
```

## 2. Default execution and overrides

Check that the Python runtime can import `lxml` (`python3 -c "from lxml import etree"`; do not install packages without approval). Choose a new output path distinct from both inputs.

Unless the user explicitly requests overrides in chat before execution, run immediately without startup questions:

1. Query Word's user name via read-only AppleScript: `osascript -e 'tell application "Microsoft Word" to get user name'` and pass `--word-user-name "RETURNED NAME"`. If this fails and no `--author` was given, stop without creating partial output and ask the user to configure Word's user name or specify an editor name (never substitute OS account, document author, or model name).
2. Keep default citation handling (omit `--citation-fields`, which defaults to `include`: diffs visible citation changes and may flatten citation fields/EndNote `EN.REFLIST` in changed paragraphs).

```bash
python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx \
  --output OUTPUT.docx --word-user-name "RETURNED WORD USER NAME" \
  --report REPORT.json
```

Explicit overrides (only when requested in current chat):
- Custom editor name: `--author "DISPLAY NAME"`
- Preserve original citation fields: `--citation-fields preserve` with `--citation-conflicts keep-original` (holds changed citation displays) or `error`. On `CitationProtected`, report conflicts without silently falling back to `include`.

Abort without partial output on any nonzero exit, low paragraph-alignment confidence (suggest checking original/revised roles), cross-container alignment, whole inserted/deleted paragraphs inside tables/text boxes or with section breaks, unsafe citation matching, or unsupported revisions/comments/drawings/hyperlinks/dynamic non-citation fields in changed paragraphs.

## 3. Validate and deliver

1. Verify archive integrity with `unzip -t OUTPUT.docx`.
2. Confirm from `REPORT.json` and XML checks that:
   - Accepting all revisions reproduces the complete revised paragraph sequence (or effective target with held citation differences listed).
   - Rejecting all revisions reproduces the complete original paragraph sequence (inserted paragraphs disappear completely; aligned paragraphs use word/punctuation-level diffs rather than whole-paragraph replacement).
   - Original `word/settings.xml` review-display settings (`w:revisionView`, `w:doNotShowInsertionsAndDeletions`, `w:doNotShowPropertyChanges`, etc.) are untouched aside from enabling `w:trackRevisions`. Never modify Word app preferences via GUI/AppleScript/`defaults`.
3. Deliver `OUTPUT.docx` and report changed paragraph count (including run-formatting-only changes), text/formatting revision counts, citation fields preserved or flattened, any held citation differences, and that revision display placement follows the user's Word view setting.
