# Concise GitHub issues

Write a concise GitHub issue from the information provided and facts actually verified in the authorized workflow. Optimize for information density, not completeness. Use Japanese by default for the title, body, and section headings. Follow an explicit language requirement from the user or repository when present; English source material alone does not change the default. Preserve exact technical identifiers and quoted source text.

## Structure

Use only the sections that are actually needed. The preferred Japanese structure is:

- `## 問題` (`Problem`): State the problem in 1–3 sentences.
- `## 期待する結果` (`Expected behavior`): State the desired outcome in 1–2 sentences.
- `## 完了条件` (`Acceptance criteria`): Use a short Markdown checklist (`- [ ]`) of concrete, testable conditions, usually 2–5 items.

Use the corresponding headings in the explicitly requested language when it is not Japanese.

Add `再現手順` (`Reproduction`), `関連ファイル` (`Relevant files`), or `補足` (`Notes`) only if they contain information necessary to implement the issue. These are optional sections, not a template to fill. Do not create empty or low-value sections.

## Writing rules

- Keep the entire issue as short as possible without losing actionable information.
- Do not add background that a developer does not need.
- Do not restate the same fact in multiple sections.
- Do not explain obvious implications.
- Do not add generic statements about maintainability, robustness, usability, or code quality.
- Do not invent details, reproduction steps, file paths, numerical thresholds, or acceptance requirements.
- Do not include implementation suggestions unless they are explicitly part of the request. Permission to investigate or create issues is not a request for implementation suggestions.
- Prefer one precise sentence over several explanatory sentences.
- Preserve exact technical identifiers, including names, paths, commands, versions, and error messages when relevant.
- If a detail does not affect implementation or acceptance, omit it.
- Target roughly 100–250 words for a normal issue. This is a guide, not a minimum or a quota; simple issues may be much shorter. Do not pad the issue or change the requested language to meet a word count.

Before returning or posting, remove repeated facts, unnecessary sections, unrequested implementation advice, and details not supported by the input. Keep any uncertainty that changes the task or its acceptance clear rather than filling it with guesses.

## manual-check and memo

For `manual-check`, retain only the affected behavior or scope and verification conditions needed for the human's decision. Put this information once in the relevant section, using `補足` (`Notes`) only when needed. Do not append a generic risk assessment or the skill's full review policy to every issue. Acceptance criteria describe observable outcomes; they do not prescribe an unrequested implementation.

For `memo`, keep the actual result or reference information. Do not invent a problem, expected behavior, or task checklist just to match the preferred structure. Labels remain GitHub metadata, not extra prose explaining the workflow.

## Output

When asked for an issue draft, return only the GitHub issue in Markdown, without an introduction, an explanation, a code fence around the issue, or a closing offer. When creating an issue through a GitHub tool, submit only that Markdown as the body. Keep any required authorization request or operation result separate from the issue body; never claim that a draft has been posted.

## Multiple deliverables

For independently verifiable deliverables, follow [複数タスクの分割とmeta Issue](issue-decomposition.md). Preserve one overall objective in the parent and give each child its own acceptance criteria and dependencies. Draft-only requests return parent and child drafts without posting. Do not split the steps of a single deliverable into artificial issues.
