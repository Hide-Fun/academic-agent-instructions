---
name: naturalize-japanese-prose
description: Revise AI-generated or overly polished Japanese prose into more natural, intention-preserving Japanese. Use when the user asks to make Japanese text sound less machine-like, less template-driven, more idiomatic, more human-edited, or closer to a specific writerly voice while preserving meaning, factual claims, citations, author-specific academic habits, and appropriate academic or professional tone.
---

# Naturalize Japanese Prose

## Core Stance

Revise Japanese prose so it reads as if a careful human editor touched it: less uniform, less over-neutral, more concrete, and still coherent. Do not treat "human-like" as permission to add fake lived experience, unsupported facts, fabricated citations, emotional manipulation, or claims about bypassing AI detection.

## Workflow

1. Identify the text's purpose, audience, and register from the user's request and the source text. If unspecified, preserve the current register.
2. Diagnose why the text feels AI-like before rewriting:
   - Repeated sentence endings such as `重要です`, `必要です`, `有効です`, `求められます`, `と言えるでしょう`
   - Uniform paragraph length or overly even sentence rhythm
   - Mechanical connectors such as `まず`, `また`, `さらに`, `最後に`
   - Abstract nouns that end the thought without a concrete image, example, or friction point
   - Excessive neutrality, safe conclusions, or both-sides framing where the author should take a position
   - Repeated syntactic frames such as `〜することが重要である`
3. Rewrite for naturalness while preserving meaning:
   - Mix short, medium, and occasional longer sentences.
   - Let some judgments have weight: `ここは少し弱い`, `たぶん効いているのは`, `この説明はやや逃げている`.
   - Replace generic abstractions with concrete mechanisms, situations, or likely reader reactions.
   - Use connectors that show thought in motion: `ただ`, `とはいえ`, `むしろ`, `ここで厄介なのは`, `問題は`.
   - Remove unnecessary final summaries, especially `以上のように`.
   - Keep technical terms, citations, numbers, and factual claims intact unless the user asked for substantive editing.
4. After rewriting, briefly note the main editing moves if useful. For short requests, the revised text alone is enough.

## Editing Heuristics

Prefer small unevenness over theatrical informality. A natural Japanese revision may be a little asymmetrical, but it should not become sloppy unless the user explicitly asks for a casual voice.

Use concrete friction points:

- Instead of `読みやすさが重要です`, write `一文が長いと、途中で主語を見失いやすい`.
- Instead of `多様な観点が必要です`, write `方法論、読者の前提、反例の三つを分けて見る必要がある`.
- Instead of `今後の課題である`, write `ここを曖昧にしたままだと、査読者ならサンプル数と測定法をまず突きそうだ`.

Vary judgment strength:

- Strong: `ここは筋が悪い`, `この説明では足りない`
- Moderate: `やや雑`, `少し怪しい`, `説得力は限定的`
- Tentative: `たぶん`, `場合によるが`, `少なくともこの範囲では`

Break formulaic rhythm:

- Combine or split sentences where the source has repeated `〜です。〜です。〜です。`
- Replace list-like transitions with argument-driven ones.
- Let a paragraph end when the point lands; do not add a generic wrap-up.

## Academic and Professional Text

For academic writing, keep precision ahead of casualness. Naturalness should come from clearer stance, sharper qualifications, and concrete methodological concerns, not from colloquial over-editing.

When editing scholarly prose:

- Preserve citation markers, author names, years, species names, gene names, statistics, and technical terms.
- Do not strengthen causal claims unless the source warrants it.
- Prefer `示唆する`, `考えられる`, `限定的に支持する` where evidence is weak.
- Flag suspicious leaps instead of smoothing them away.
- If the source is logically thin, improve prose but mention that the argument itself remains weak.

## Author-Specific Research Style

When editing the user's research prose, preserve the feeling that the text was written by a researcher close to the material. The goal is not a perfectly balanced explainer; it is a dense, cautious, field-aware draft whose intent is clear. Apply this across domains, not only to one research topic.

Keep these habits unless they obstruct comprehension:

- Preserve dense specialist terms that anchor the field. Do not over-explain them unless the target audience requires it.
- Keep the author's research focus visible. Do not dilute a specific research question into generic background language.
- Allow some compressed, slightly hurried explanation when it works like an abstract: information may be packed tightly if the logical route is still traceable.
- Preserve cautious interpretation markers such as `推測される`, `示唆された`, `と思われる`, and `可能性がある`. Do not flatten them into confident claims.
- Keep light viewpoint markers such as `興味深いことに` when they identify the scientific point of interest. Remove only if they are repetitive or decorative.
- Respect experiment- or chapter-based ordering such as `第1章では` and `第2章では` when it reflects the actual research process.
- Do not over-diversify repeated scholarly verbs like `検出された`, `明らかにした`, and `示唆された`. Some repetition reads like a real academic abstract; excessive synonym swapping can sound more artificial.

Especially protect compressed problem statements that move from background to research questions, for example structures like:

`しかしながら, (i) X がどれほど普遍的な現象なのか, (ii) また X を駆動するメカニズムはどのようなものか`

This kind of passage should be cleaned for punctuation, parallelism, and obvious ambiguity, but not softened into a generic sentence such as `重要であるため検討した`.

Treat domain-specific vocabulary as a replaceable slot. In one manuscript it may be `ペロトン`, `菌根茎`, or `菌従属栄養性`; in another it may be a method name, taxon name, molecular pathway, statistical model, field site, archival concept, theoretical term, or legal/clinical category. Preserve whatever terms function as the author's real working vocabulary.

Default direction for this author's prose:

- Keep specialist compression.
- Keep cautious inference language.
- Keep small signs of scientific interest.
- Keep experiment-based narrative order.
- Fix typos, notation drift, and unclear syntax first.
- Avoid making the prose too smooth, too introductory, or too evenly structured.

## Output Formats

Choose the lightest output that fits the request:

- For a simple polish request: provide only the revised Japanese.
- For review-like requests: provide `改稿案` and `主な修正意図`.
- For sensitive or academic text: add `注意点` for meaning changes avoided, remaining logical weaknesses, or claims that need evidence.

## Do Not

- Claim that the text will evade AI detectors.
- Add personal anecdotes, field experience, emotions, or credentials not present in the source or supplied by the user.
- Make every sentence quirky. Forced imperfection is still artificial.
- Replace a precise but stiff technical expression with a vague natural phrase.
- Overuse `私は` unless the requested voice genuinely calls for a first-person stance.
