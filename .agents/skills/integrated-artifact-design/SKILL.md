---
name: integrated-artifact-design
description: "Design, revise, or critique complex artifacts whose content, structure, evidence, presentation, interfaces, and implementation must work together. Use when integrating interacting sections, layers, or components in reports, research, software, visualizations, or agent workflows; not for isolated cosmetic or mechanical edits."
---

# Integrated Artifact Design

Produce **integrated coherence**: major design decisions should follow from one understandable purpose, and components should be mutually explanatory and mutually reinforcing. Individually impressive parts do not establish quality if their assumptions or interfaces conflict.

Integration means coherence across useful differences, not uniformity. Preserve distinct roles, levels of detail, visual encodings, and interfaces when those differences serve the artifact.

## Select the mode and boundary

- **Generation:** build a new artifact, or implement a requested revision, then test the integrated result.
- **Critique:** inspect an existing artifact and report evidence-backed findings. A review request does not authorize rewriting files or changing the artifact.
- For a mixed request, use critique to guide only the requested changes. Respect the selected medium, product, audience, and scope; an alternative architecture is something to evaluate, not permission to replace the assignment.

Apply this reasoning to interacting layers in documents, papers, presentations, dashboards, websites, interfaces, software, APIs, pipelines, notebooks, figures, workflows, prompts, agent systems, research plans, and specifications. Do not impose every layer on every artifact. Use appropriate domain and file-format tools for implementation and validation; this skill supplies the integration reasoning, not a replacement implementation stack.

## Establish the artifact contract

Before optimizing components, answer **what should this artifact make possible?** Establish:

| Contract item | Decision it governs |
| --- | --- |
| Primary goal | The question, action, understanding, or capability the artifact must support. |
| Audience or user | Who must understand, use, evaluate, or act on it, and what they already know. |
| Required outcome | What should be different after use; how success can be observed. |
| Constraints | Relevant accuracy, evidence, reproducibility, accessibility, compatibility, runtime, length, density, or maintenance requirements. |
| Failure conditions | Whole-artifact failures that strong individual parts cannot compensate for. |

Examples of failure conditions include unsupported conclusions, a comparison obscured by its visual encoding, a correct implementation with an unusable interface, or modules that disagree about units or states. Infer settled contract items from the request and inputs; distinguish assumptions from facts and ask only for missing information that materially changes the design.

## Choose the organizing model and invariant

Find the smallest coherent model that explains the largest number of important decisions. It must explain why the artifact has its particular organization, rather than merely name a generic template.

| Artifact | Possible organizing model | Example invariant |
| --- | --- | --- |
| Report or paper | question → evidence → inference → decision or implication | Every major claim is traceable to evidence and its limits. |
| Software or interface | user intent → state → operation → observable result | Actions produce feedback consistent with the actual state. |
| Figure | data structure → visual encoding → comparison → conclusion | The encoding supports the intended comparison without changing the meaning of the data. |
| Presentation | audience question → narrative progression → visual emphasis → decision | Every slide advances the central argument. |
| Analysis pipeline | input → transformation → validation → output → reproducibility | Outputs can be reproduced from declared inputs and transformations. |

Other models may be more suitable, such as claim → support → qualification, overview → detail → implication, or chronological progression. Adapt the model to the contract. State one highest-level invariant that should survive changes in implementation, then use it to evaluate lower-level choices.

## Decompose by function and map relationships

Identify what each component contributes, not just its format or file location. A report may need framing, evidence, interpretation, uncertainty, and synthesis; a system may need input, domain state, computation, validation, interface, and observability.

For every major component, identify its role in the organizing model and what would be lost if it were removed. Treat an unclear role as a candidate orphan, not an automatic reason to delete it.

Map the important relationships: dependency, transformation, explanation, support, constraint, validation, contrast, continuation, interface, or feedback. Use a compact diagram or table when it exposes a relationship that prose would hide.

At each important boundary, check:

- what enters and what leaves;
- which definitions, units, assumptions, states, or evidence cross it;
- whether the receiving component interprets them in the same way;
- whether the transition is visible to the reader or user;
- whether invalid or ambiguous states can cross unnoticed.

Follow at least one representative path end to end, such as research question → method → result → interpretation, or UI action → domain operation → state change → visible feedback. Checking the parts separately is insufficient when the failure lies between them.

## Diagnose coherence across layers

| Dimension | What to inspect |
| --- | --- |
| Purpose | Components advance the same primary goal; none substitute a different local goal. |
| Semantics | Terms, definitions, units, categories, and abstractions keep stable meanings unless a distinction is intentional. |
| Structure | Organization supports the actual reasoning or workflow: comparison is easy to compare, decisions have decision-relevant synthesis, and temporal dependencies retain their order. |
| Cross-layer agreement | Methods, results, figures, and interpretation agree; or user model, data model, API, implementation, tests, and documentation describe compatible behavior. |
| Interfaces | Boundaries preserve assumptions and meaning and handle relevant invalid states. |
| Evidence | Claims have appropriate support and uncertainty; polished presentation does not stand in for validity. |
| Style | Hierarchy, emphasis, density, navigation, and transitions reveal function rather than compete with it. |
| Operation | The artifact actually behaves as described, to the extent verified. |

Distinguish three relationships: a component can reinforce the whole, merely coexist with it, or actively conflict with it. Prefer decisions that solve several concrete problems together—for example, an evidence table that also makes uncertainty visible, or a domain type that both explains and constrains valid states. Do not add abstraction solely to make an architecture appear unified.

Look for local optimization that weakens the artifact: irrelevant analytical sophistication, graphics that compete with the message, a clever abstraction that obstructs common use, excessive background, purposeless animation, or modularity without meaningful boundaries.

Distinguish **useful reinforcement** from duplication. Prose may explain a result, a figure expose its pattern, and a table supply exact values; these have complementary functions. Repetition without an added function is a consolidation candidate. Also find concepts fragmented across sections or modules that would be clearer under one definition. Preserve productive differences instead of forcing identical section structures, equal visual prominence, or uniform interfaces.

## Compare alternatives and resolve conflicts

Before final integration, consider at least one plausible alternative organization. Compare it against the artifact contract and highest-level invariant: chronological versus thematic narrative, table versus figure, narrative report versus dashboard, or a direct versus modular implementation. A brief comparison is enough when evidence is clear; do not implement an alternative merely to satisfy this check. Keep the original organization when it better serves the contract.

Unless the task establishes a different priority, resolve competing local goals in this order:

1. Correctness.
2. Primary artifact goal.
3. Audience or user needs.
4. Evidence and traceability.
5. Structural clarity.
6. Maintainability.
7. Stylistic consistency.
8. Ornament.

Explain material tradeoffs rather than claiming every goal improved. Unify with the smallest sufficient change; a coherence review is not a mandate for wholesale redesign.

## Generate and integrate

Use the contract, model, invariant, functional decomposition, and interface map to generate components. Revisit the model when evidence exposes a bad assumption rather than accumulating contradictory local fixes.

Test the relevant coherence dimensions after assembly. Use evidence suited to the artifact: empirical support and uncertainty for research, tests and reproducible behavior for software, source traceability for reports, and actual interaction, accessibility, or visual checks for design. Do not report a benchmark, usability result, render, or calculation as verified without performing or inspecting it.

For complex work, maintain an internal coherence matrix with requirements as rows and applicable layers as columns. Mark concrete support, gaps, unverified items, and not-applicable cells; a checkmark should refer to inspected evidence, not intent. Include the matrix in the final artifact only when it helps the user.

Generation is not complete merely because all components exist. Resolve material integration failures and repeat the affected checks. When missing evidence or unavailable validation prevents completion, report the specific remaining gap instead of claiming the integration test passed. Avoid expanding the task into unrelated audits.

## Critique and deliver

In critique mode, use these finding categories where they apply; do not manufacture a finding for every category:

| Category | Meaning |
| --- | --- |
| Integrated strengths | Choices that reinforce several other parts. |
| Local strengths | Good parts whose contribution to the whole is limited. |
| Structural conflicts | Parts that imply incompatible models, meanings, or priorities. |
| Missing links | Important relationships that are absent or unclear. |
| Redundancies | Repetition without additional function. |
| Orphans | Components with no clear role in the central model. |
| Opportunities for unification | One better-supported abstraction, organization, or representation that could replace several weaker local solutions. |

Tie findings to identifiable components and evidence. State the impact on the contract, the severity, and an appropriately scoped improvement. Prioritize structural conflicts and useful unification over cosmetic polishing, and distinguish demonstrated problems from hypotheses requiring validation.

Before delivery, complete this internal synthesis: **“This artifact works because X organizes it, and A, B, C, and D play complementary roles in realizing X.”** If that cannot be stated clearly, inspect the remaining fragmentation. Do not add this sentence or the internal matrix to the artifact by default.

Deliver the requested artifact or review, with only the rationale, validation, tradeoffs, and unresolved limits needed to assess it. Its governing purpose, stable concepts, hierarchy, relationships, evidence, and behavior should be inferable from the artifact itself. The target is not maximal elaboration of every part; it is coherence across difference.
