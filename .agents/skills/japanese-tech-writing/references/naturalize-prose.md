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

## Qualifications and Endings

「ただし、〜ありません」の反復や、段落・文章の結論が否定や留保だけで終わる箇所を、文脈ごとに見直す。語尾の禁止リストや警告ゼロを目標にせず、その留保が何を限定しているかを判断する。

- 誤読を防ぐために必要な制約は、対象・条件・証拠の範囲として主張の文に組み込む。離れた場所へ移して主張を強く見せない。
- 同じ留保が近接して繰り返される場合は、意味の違いを確認してまとめる。「ただし」を「一方」「なお」へ置き換えるだけの修正にしない。
- 結論では、原稿から言える知見・判断、または原稿にある次の検証点を明確にする。否定文の後に定型的な前向きの一文を付け足すのではなく、段落内の情報の順序や主張の範囲を整える。
- 反証、未検出、禁止、適用対象外など、否定そのものが伝えるべき結論なら残す。「検出されなかった」を「存在しない」へ変えるなど、証拠の強さを動かさない。
- 留保を削って断定に変えたり、具体的な機序・追加実験・有用性を創作したりしない。言えることが限られる場合は、その範囲自体を結論にする。

### 判断例

例文の条件が原稿にもある場合に限って適用する。語句を機械的に置換しない。

- **関連と因果を区別する**
  - 前：成長量と処理条件に関連が見られた。ただし、因果関係を示した結果ではありません。
  - 後：今回の観察が示すのは、成長量と処理条件の関連です。
  - 「観察」「関連」に証拠の範囲を組み込み、因果を主張せずに知見で結ぶ。読者が因果と誤読する文脈なら、因果の留保も明記する。
- **共通の順序という断定を避ける**
  - 前：これらの形質が順に変化するという作業仮説です。ただし、全系統に共通する順序ではありません。
  - 後：これらの形質が変化する順序について、系統ごとに検討するための作業仮説です。
  - 仮説の位置づけと適用範囲を一文で示す。特定の順序が原稿に列挙されている場合は、その情報も保持する。
- **否定が結論なら残す**
  - 前：今回の測定では対象物質は検出されませんでした。
  - 後：変更なし。
  - 未検出が主要な結果なので、肯定形へ変えたり将来への期待を足したりしない。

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
