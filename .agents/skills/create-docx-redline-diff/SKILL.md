---
name: create-docx-redline-diff
description: Compare an original and a revised Microsoft Word `.docx` manuscript, align added or deleted paragraphs, copy the original, and encode differences as granular Word tracked changes. Use for Word diffs, redlines, comparison documents, change-tracked copies with differing paragraph counts, and workflows involving Zotero, EndNote, Mendeley, or Word citation fields. By default, execute immediately with the current Word user name and include citation changes without asking confirmation questions.
---

# Create DOCX Redline Diff

Create a new `.docx` from the original manuscript and express the revised manuscript's text as narrow `w:del` and `w:ins` ranges. Keep both inputs untouched.

## Resolve inputs and inspect first

1. Resolve original and revised roles from explicit user labels or unambiguous names such as `元原稿`, `original`, `変更後`, or `revised`. Ask about roles only when they remain ambiguous. Never infer roles from modification time.
2. Run the read-only preflight before execution:

```bash
python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx --preflight
```

3. Use the preflight internally to detect structural blockers. Do not pause to summarize it before execution when the defaults apply. Include the relevant citation and structure summary in the final result.

## Default execution policy

Do not ask startup questions about the editor name or citation handling. Unless the user explicitly requests different behavior in chat before execution:

- Run the exact read-only query `osascript -e 'tell application "Microsoft Word" to get user name'`, then pass its returned value through `--word-user-name`. Do not ask the user to confirm the value.
- Omit `--citation-fields`; the script defaults to `include`, applies visible citation changes, and may flatten citation fields in changed paragraphs.
- Start processing immediately after resolving unambiguous input roles.

Only use these overrides when explicitly requested in the current chat:

- Custom editor name: pass `--author "DISPLAY NAME"`.
- Preserve citation fields: pass `--citation-fields preserve`; use `--citation-conflicts keep-original` when the request permits holding changed citation displays, or `error` when it does not.

If Word user-name detection fails, stop without creating partial output and report that the user must either configure Word's user name or explicitly provide an editor name. Do not silently substitute the OS account name, document author, or model name. A macOS Automation permission prompt is an operating-system permission, not a startup question; request only the minimum read-only access needed for this query.

## Execute

Before first execution on a new machine, verify that the selected Python runtime can import `lxml`:

```bash
python3 -c "from lxml import etree"
```

If the shell Python lacks `lxml` in Codex.app, use `codex_app__load_workspace_dependencies` to locate the bundled Python runtime and run the script with that interpreter. Do not install packages from the network without user approval.

Default immediate execution:

```bash
osascript -e 'tell application "Microsoft Word" to get user name'

python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx \
  --output OUTPUT.docx --word-user-name "RETURNED WORD USER NAME" \
  --report REPORT.json
```

Explicit custom editor name while keeping default citation handling:

```bash
python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx \
  --output OUTPUT.docx --author "DISPLAY NAME" --report REPORT.json
```

Explicitly preserve original fields and hold reported citation changes:

```bash
python3 scripts/create_redline_diff.py ORIGINAL.docx REVISED.docx \
  --output OUTPUT.docx --word-user-name "RETURNED WORD USER NAME" \
  --citation-fields preserve --citation-conflicts keep-original \
  --report REPORT.json
```

Choose a new output path distinct from both inputs. Use the environment's user-facing output directory when defined.

## Recover without a dead end

- `CitationProtected` should occur only after an explicit request to preserve fields. Summarize the conflicts and the requested preservation constraint; do not silently switch back to the default include mode.
- If paragraph alignment confidence is too low or citation-range resolution is unsafe, explain the concrete blocker and do not create a partial output. Low alignment confidence usually means the wrong original manuscript was selected; suggest verifying the input roles first.
- Treat any other nonzero exit as failure and do not deliver a partial file.

## Validate and deliver

1. Verify the package with `unzip -t OUTPUT.docx`.
2. Require the complete accepted paragraph sequence to match the revised document, including paragraphs added or removed as whole-paragraph revisions, unless the user chose to hold citation changes. In that mode, require it to match the reported effective target and list every held citation difference.
3. Require the complete rejected paragraph sequence to match the original document, with inserted paragraphs disappearing entirely on rejection.
4. Preserve the original document's review-display settings. The script may add `w:trackRevisions`, but it must not add, remove, or modify `w:revisionView`, `w:doNotShowInsertionsAndDeletions`, `w:doNotShowPropertyChanges`, or other settings that control how revisions appear. Verify this against the original `word/settings.xml`.
5. The only routine Word automation allowed is the read-only AppleScript query `tell application "Microsoft Word" to get user name`. Do not select `All Markup`, balloon, or other review-display menu items and do not use `defaults write`, plist edits, AppleScript, or GUI automation to alter Word's settings. If the user explicitly requests a display-setting change, explain that it can affect other documents and obtain separate confirmation immediately before changing it.
6. Report that Word-side revision placement depends on the user's current Word setting. Deliver the new DOCX and summarize: changed paragraphs (including formatting-only paragraphs), text and formatting revision counts, citation fields preserved or flattened, and any held citation differences. Keep both inputs untouched.

## Safety and scope

- Never replace a whole paragraph merely because any text in it changed. Use word-and-punctuation-level revisions inside corresponding paragraphs.
- Paragraph counts may differ between the documents: align paragraphs automatically, and encode paragraphs without a counterpart as whole-paragraph tracked insertions or deletions including their paragraph mark. Keep aligned paragraph pairs at word-level granularity.
- Default to complete visible citation diffing, even though citation fields in changed paragraphs may be flattened.
- Preserve original citation fields only when the user explicitly requests preservation in the current chat.
- Abort when alignment confidence is too low, aligned paragraphs cross structural containers, a whole inserted/deleted paragraph is inside a table or text box or defines a section break, a citation cannot be matched safely, or changed paragraphs contain unsupported revisions, comments, drawings, hyperlinks, dynamic non-citation fields, or mixed content. Preserve boundary TOC bookmarks on aligned headings, and treat EndNote `EN.REFLIST` as a flattenable citation-management field only in include mode.
- Import direct run-formatting changes in aligned paragraphs as Word formatting revisions (`w:rPrChange`), including italic, superscript, subscript, and combinations of run properties. Formatting-only changes are therefore reported as changed paragraphs, while paragraph/style-level changes outside direct run properties remain out of scope.
- The script covers corresponding paragraphs in the main document, headers, footers, footnotes, and endnotes.
