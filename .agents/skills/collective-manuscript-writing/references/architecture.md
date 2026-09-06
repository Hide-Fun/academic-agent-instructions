# Architecture and invariants

This skill uses collective-orchestrator operations, fresh instances, and portable shared state. Operation names describe bounded work, not permanent agent identities. Root coordinates the process using its current model setting; it does not acquire an additional reviewer vote.

## Execution graph

```mermaid
flowchart TD
    A[Inputs and editable manifest] --> B[Validate configuration and freeze round snapshot]
    B --> L[Configured independent surveys: same question]
    L --> D[Deduplicate actual sources and preserve survey reports]
    B --> I[Interpretation: one operation]
    D --> S[Story planning: one operation]
    I --> S
    S --> W[Writing: one operation]
    W --> F[Freeze manuscript and evidence snapshot]
    F --> R[Configured independent reviews: identical full criteria]
    F --> P[Configured prose-flow assessments: advisory]
    R --> M[Match concrete issues and retain original votes]
    P --> M
    M --> H[Apply decision history and detect relevant changes]
    H --> CMP{Required semantic comparison complete?}
    CMP -->|No| MC[MATCHING_INCOMPLETE: preserve originals and append comparison]
    MC --> CMP
    CMP -->|Yes| K{Issue identity or edit policy ambiguous?}
    K -->|Yes| U[Grilling: show original spans and alternatives]
    U --> WAIT[WAITING_FOR_USER: preserve round and electorate]
    WAIT -->|Explicit confirmation| RES[Merge, split or defer; record user policy]
    K -->|No| SET[Settled issue identities and edit targets]
    RES --> SET
    SET --> E[Editorial problems: strict majority decision]
    SET --> N{Eligible new style-only proposal?}
    N -->|Yes: at most once per proposal| X[Configured fresh panel: neutral target, no prior reasoning or votes]
    X --> E
    SET --> Q{Factual support needs checking?}
    Q -->|Yes| C[Targeted source check: one operation]
    C --> T[Evidence-grounded factual decision]
    E --> G[Approved scoped change set]
    T --> G
    G --> J[Editing: one operation]
    J --> V[Verification: applied issues and newly introduced errors only]
    V --> Z{Terminal condition?}
    G -->|No edits needed| Z
    Z -->|Further useful cycle permitted| B2[Validate and freeze next round configuration and new draft]
    B2 --> F
    Z -->|Converged, stalled, budget exhausted, or information missing| O[Final manuscript and truthful status report]
```

The graph shows dependencies, not a requirement to launch every optional operation. Unchanged evidence can be reused with recorded provenance. Fresh literature research, interpretation, or story planning is needed only when changed inputs or unresolved questions warrant it. Verification findings requiring additional work must return through the appropriate issue or evidence decision path; verification itself cannot broaden the edit mandate.

## Configurable execution defaults

The editable manifest is the source of truth for operation models, reasoning efforts, instance counts, concurrency, and round limits. Validate it before execution and freeze a copy and hash for each round. Never silently substitute an unavailable model, reduce a required panel, or change a live round's configuration. A requested configuration change takes effect only in a newly validated snapshot.

| Operation | Default instances per invocation | Model | Reasoning |
| --- | ---: | --- | --- |
| Literature survey | 3, independent | gpt-5.6-sol | medium |
| Interpretation | 1 | gpt-5.6-sol | medium |
| Story planning | 1 | gpt-5.6-sol | medium |
| Writing | 1 | gpt-5.6-sol | high |
| Manuscript review | 3, independent | gpt-5.6-sol | medium |
| Prose-flow assessment | 1 | gpt-5.6-sol | medium |
| Issue matching | 1 | gpt-5.6-sol | medium |
| Grilling when ambiguous | Root/user conversation; no additional vote | Current Root model | Current Root setting |
| Additional style panel | 3, independent; conditional | gpt-5.6-sol | medium |
| Source check | 1; conditional | gpt-5.6-sol | medium |
| Editing | 1 | gpt-5.6-sol | high |
| Verification | 1 | gpt-5.6-sol | medium |

Root retains its current setting. These values are manifest defaults, not a second configuration source to hard-code in execution. Changes to panel counts must remain explicit and preserve a strict majority of the configured panel; missing reports never reduce the denominator. The agreed initial configuration uses three-member panels.

The concurrent worker cap is `min(configured cap, available total agent slots minus Root)`, currently three. Queue independent operations when slots are occupied. A cap limits simultaneous execution, not the number of independent reports required. Do not spawn extra coordinators or subpanels that evade this cap. If no worker slot or required capability is available, report the execution limit instead of pretending the operation ran.

## Portable state

Keep all state under the task's designated state root, using relative artifact references where possible. State must survive fresh contexts and continuation on another authorized environment. Do not depend on an agent's hidden memory, personal identity, or a machine-specific absolute path.

Preserve:

- Input inventory, immutable input hashes, manuscript snapshots, evidence provenance, and source deduplication records.
- Every frozen manifest, round identifier, operation contract, unique operation and instance identifier, and completion status.
- Original survey, review, prose-flow, source-check, and verification reports without overwriting earlier reports.
- Issue records, precise matching rationale, originating report references, explicit votes, panel membership, and denominator.
- Accepted, rejected, deferred, and unresolved issue histories, including why any previously rejected issue was reopened.
- The single-use status of each additional style panel, including its neutral target and independently counted result.
- Pending matching originals, complete finding-to-problem comparisons and bounded matching policies.
- Clarification requests, actual user responses and confirmed grouping/editing policies tied to their input and request hashes.
- Authorized edit sets, actual edits, before/after hashes, verification results, resource limits, and terminal status.

Each cycle creates new immutable operations and artifacts. Derived indexes and summaries may be rebuilt, but must not replace the original evidence. Corrections to a completed report are new, linked records. Keep proposed changes separate from applied changes and rejected proposals separate from unresolved factual defects.

## Isolation and authority

1. **Frozen inputs:** independent reviewers and survey instances work from the same question and relevant snapshot. Hash mismatches invalidate aggregation until resolved.
2. **Fresh contexts:** manuscript reviewers receive the whole criteria set without other reports, votes, reasoning, or identities. Prior-cycle decisions remain available to coordination and issue matching, not as prompts steering the independent reviewers.
3. **No permanent roles:** each operation has a bounded contract, explicit outputs, and fresh instance identifiers. Reuse artifacts, not epistemic personas.
4. **Evidence before factual conclusions:** source checks assess underlying sources. A majority cannot establish a fact, and duplicate references cannot inflate the evidence base.
5. **Traceable majority:** editorial support must concern the same concrete problem. Root, issue matching, prose-flow assessment, user confirmation, editing, and verification do not add votes. Related findings retain their individual spans and suggestions; neither a majority nor the first report chooses the remedy. The optional panel has a separate denominator and can run only once for an eligible new style-only proposal.
6. **History without loops:** rejected issues remain closed unless relevant content or evidence changes. Reopening records that change; accepted alternatives are not repeatedly undone on stylistic preference alone.
7. **Bounded editing:** editing touches only the approved scope. Verification checks the applied issues and new errors; whole-draft reconsideration belongs to the next independent review cycle.
8. **Least authority:** contracts specify allowed reads, writes, tools, output paths, and prohibited actions. Configuration does not grant filesystem, network, model, or delegation privileges absent from the active environment. No operation uses another instance or path to bypass a denial.
9. **Honest completion:** incomplete panels, inaccessible sources, failed checks, and unapplied changes stay visible. Distinguish convergence, stall, budget exhaustion, and missing information in the final state.

See [writing-policy.md](writing-policy.md) for the substantive criteria and decision rules. Execution interfaces and command syntax belong to the skill's runtime documentation, not this architecture reference.
