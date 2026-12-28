---
name: implement-slice
description: "Implement authorized code slices with TDD as the preferred testable-behavior strategy, justified opt-outs, local verification and atomic Git handoffs; not test-only work."
---

# Implement Slice

## Purpose

Implement one supported, independently verifiable code slice without silently modifying its requirement meaning or crossing its mutation boundary.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/implementation.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/implementation/rules/implementation.md`
* Skill: `contexts/implementation/skills/test-driven-development/SKILL.md`
* Optional input contract: `contracts/design-evidence.md`
* Input contract: `contracts/design-plan.md`
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/work-item.md`
* Optional input contract: `contracts/test-basis.md`
* Optional output contract: `contracts/test-evidence.md`
* Optional input diagnosis: `contracts/debugging-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Working State

Keep the current authorized slice, source baseline, Change Boundary, and pre-edit intention partition (purposes, independent revert test, verification, safe intermediate states and dependency order). Track PR-plan status when material, repository state, commit authority and its source, Git handoff SHA, tests/checks, unresolved risks and external effects. Preserve external-effect identifiers when material to safe resumption.

## Workflow

```mermaid
flowchart TD
    Start["Authority and Slice Integrity: inspect invoking authority, approved scope and repository"] --> ScopeGate{"Scoped implementation mutation authorized?"}
    ScopeGate -->|No or unclear| Block
    ScopeGate -->|Yes| ResolveCommit["Resolve local-commit authority from implementation permission and explicit restrictions"]
    ResolveCommit --> Strategy{"Composite change needs a PR strategy before code mutation?"}
    Strategy -->|Yes, missing| PlanPR["Git Engineer: read-only PR planning handoff"]
    PlanPR --> PlanReady{"PR Boundary and allowed slice reconciled?"}
    PlanReady -->|No| Block["Stop with evidence and responsible owner"]
    PlanReady -->|Yes| Partition["Before first source/test edit: name reversible atomic intentions and safe order"]
    Strategy -->|Not required or existing plan valid| Partition
    Partition --> PartitionGate{"Separation test supports planned units and valid intermediate states?"}
    PartitionGate -->|No or unclear| Block
    PartitionGate -->|Yes| ApprovedPlan{"Durable plan, explicit approval and current intention valid?"}
    ApprovedPlan -->|No or missing| ComposePlan["Shared read-only execution-plan composition: present version or report blocker"]
    ComposePlan --> Block
    ApprovedPlan -->|Yes| Plan["Choose next approved atomic intention and record pre-edit start"]
    Plan --> Test{"TDD required or preferred for supported behavior?"}
    Test -->|Yes and feasible| TDD["test-driven-development: RED/GREEN/REFACTOR"]
    Test -->|Structural-only, no new behavior| Baseline["Capture passing behavioral baseline and preservation obligations"]
    Baseline --> Change
    TDD --> Outcome{"Inner phase/operation obligations reconciled?"}
    Test -->|Justified exception| Explain["Record concrete reason, risk and alternative checks"]
    Explain --> Change["Apply minimal in-scope implementation"]
    Change --> Outcome
    Outcome -->|Supported result or non-refactoring work| Check["Verification and Feedback: execute applicable checks"]
    Outcome -->|Incomplete, blocked, assessment only or unresolved| Block
    Test -->|Required but unavailable or unsafe| Block
    Check --> Gate{"Verified and coherent intention?"}
    Gate -->|Yes| NetChange{"Whole intention has verified authorized net changes?"}
    NetChange -->|Yes| CommitAuthority{"Resolved local-commit authority permits commit?"}
    NetChange -->|No; verified no-op with no outstanding obligation| NoChange["Record verified no-op; no commit"]
    NetChange -->|Unknown or required outcome unsatisfied| Block
    NoChange -->|No remaining dependent work or plan obligations| Done
    NoChange -->|Remaining intentions or PR obligations| ReplanNoChange["Reconcile dependencies and PR boundary; revise and reapprove if needed"]
    ReplanNoChange --> Block
    CommitAuthority -->|Yes| Commit["Git Engineer: create-semantic-commits handoff"]
    Commit --> CommitVerified{"Commit SHA, intended diff and resulting state verified?"}
    CommitVerified -->|Yes| More{"More authorized intentions?"}
    CommitVerified -->|No, failed or unavailable| Block
    CommitAuthority -->|Explicitly denied| Uncommitted["Record uncommitted verified intention and restriction"]
    CommitAuthority -->|Unknown| Block
    Uncommitted --> Continuation{"Explicit permission for safe uncommitted continuation?"}
    Continuation -->|Yes| More
    Continuation -->|No| DoneUncommitted["Return uncommitted state; stop before next intention"]
    More -->|Yes| Repartition{"New independent behavior or changed intent boundary?"}
    Repartition -->|Yes| Partition
    Repartition -->|No| ApprovedPlan
    More -->|No| Done["Completion: record evidence and status"]
    Gate -->|Actionable failure| Diagnose["Establish diagnosis and evidence; revise only within authorized scope"]
    Diagnose -->|Material new progress possible| Reassess{"New behavior, changed test basis, or strategy uncertainty?"}
    Reassess -->|Yes or uncertain| Partition
    Reassess -->|No; repair existing tested behavior| RepairGate{"Existing intention still authorized and current?"}
    RepairGate -->|Yes| Change
    RepairGate -->|No| Block
    Diagnose -->|Unproductive or out of scope| Block
    Gate -->|Missing authority or unsafe effect| Block
```

Apply the named sections of `contexts/implementation/rules/implementation.md`. When TDD is selected, delegate its inner RED/GREEN/REFACTOR loop to `contexts/implementation/skills/test-driven-development/SKILL.md` rather than rewriting it here. Git owns semantic commit execution; Implementation supplies a completed in-scope intention with actual changes and waits for verified Git evidence before selecting another intention when a local commit is permitted. For a verified no-op follow NetChange, not the commit path. Do not treat silence in an authorized implementation plan as missing commit authority. When TDD is selected, multiple RED/GREEN/REFACTOR cycles may complete the same intention **only if Git's separation test shows no separately verifiable/revertible outcome**; return here for integrated verification and Git handoff as soon as the intention is complete, before selecting another.

## HTTP API Contract Realization (Conditional)

For a slice that implements or changes an HTTP API, inspect accepted interface/behavior decisions in `contracts/design-evidence.md` and the actual published API/client behavior before the first edit. Preserve selected method and status semantics, representations, error contract, authorization, cache and preconditions, concurrency, retry/idempotency and compatibility **when applicable**. When implementing collection queries, follow the approved filtering, ordering, pagination, projection and cursor guarantees; test observable edge cases such as equal sort keys, replay, changed filters and cross-tenant access as relevant.

When an approved API contract uses `If-Match` to prevent lost updates, enforce its precondition with an **atomic** write at the authoritative state boundary. A separate version read followed by an unconditional update is insufficient; verify the behavior against actual concurrency. Do not equate ETag with idempotency or require it without a supported need.

Do not treat a Design reference as an implementation command or a new acceptance source. If a guarantee is not justified, return a behavioral ambiguity to Requirements or a technical choice to Design. Use the existing TDD and verification flow for supported behaviors, including a production database integration test when index plans or isolation semantics materially determine correctness. A unit mock cannot prove query performance or concurrency guarantees.

## Protected Output Contract Realization (Conditional)

When an accepted change affects outward data, trace the authorized audience, purpose, field-level policy and published representation before coding. Construct only approved response properties and transformations; do not serialize domain/ORM objects, stack traces or internal metadata merely because a framework makes it easy. Reuse a suitable existing Presenter, DTO or serializer rather than creating mandatory Clean Architecture ceremony. Verify sensitive information stays protected across errors, logs, traces, event payloads, caches and exports **where those paths are reachable**. Treat masking as a representation decision, not an authorization check. Return missing policy or legal authority to Requirements instead of inventing it.

## Relational Data Contract Realization (Conditional)

For a material relational schema, migration or derived read-model change, retrieve accepted Design Evidence and the relevant relational decisions before editing. Preserve supported identities, dependencies, historical facts, constraints, null semantics, ownership, transaction/isolation and consistency boundaries. Implement the selected decomposition and enforcement strategy; do not assume a normal form alone establishes business integrity. Follow approved safe migration/backfill, mixed-version compatibility, cutover, reconciliation and recovery obligations; distinguish durable effects from Git reversal. Maintain projection freshness, replay/deduplication and rebuilding guarantees as applicable. Use Testing's relational verification criteria against an isolated compatible database engine where required. Missing or contradicted semantic/technical decisions return to Requirements or Design, not an opportunistic schema redesign.

Before affected edits, inspect any relevant Security Evidence and current accepted protection obligations. Reconcile affected controls and verification with the approved Design Plan (source and scope); use evidence to preserve guarantees, not to approve new requirements or controls. Return changed material premises to Requirements/Design and obtain required reapproval before dependent edits.

## Pre-Edit Atomic Intention Plan

The `ApprovedPlan` gate validates the persisted approved version (apply shared read-only composition and stop pending approval if missing), and records intention start before edits. Material repartition returns to its actual planning owner and shared composition for a revised approved version; technical drift returns to Design for evaluation. Do not merely change working state. The `Partition` gate precedes **all production and test edits**, including TDD RED. Before executing the first edit, identify each candidate intention by its purpose, expected observable change, verification, meaningful revert boundary, dependency order and a valid intermediate repository state. For a single clearly indivisible change, a brief one-item plan is sufficient. A PR plan or work item is not evidence that a card contains only one intention. When an unexpected independent change appears, preserve the current unit without mixing the new work, re-run the Git separation test and get the first intention verified/committed before editing the next. Do not use task-level commits or external TDD cadence to override Git atomicity.

## Test Strategy Selection

Before production edits, apply the **Test-Driven Execution** policy in `contexts/implementation/rules/implementation.md`. Prefer the existing TDD Skill for testable observable behavior without waiting for a TDD keyword. An explicit caller opt-out of TDD permits direct implementation but never waives applicable tests; otherwise use direct implementation only for a recorded concrete exception and alternative verification plan. Explicitly required TDD that cannot run safely stops the affected change. After diagnosis, reselect TDD when behavior or its test basis changes; only a repair to the same already-tested behavior may proceed without a fresh RED, with the original test evidence preserved. Neither path expands mutation or remote-operation authority.

For **standalone behavior-preserving refactoring**, use the structural-only branch: select representative existing tests or prepare authorized characterization/contract tests under Testing's canonical criteria and the approved intention before structural edits. Record actual baseline results, covered contracts/effects and uncovered obligations; resolve critical gaps before transforming, and record justified alternative verification for noncritical limitations. Run the same applicable integrated checks after each small transformation. A passing baseline is not a TDD RED; do not weaken assertions to manufacture one. For **preparatory refactoring**, use Git's separation test before the first edit and keep independent verified changes separate from subsequent behavior work. When refactoring is material or the code is legacy, read `references/refactoring.md` ([conditional guide](references/refactoring.md)) for a bounded selection and verification procedure; do not invoke the TDD inner loop for structural-only work. Report the actual evidence and any uncovered behavioral ambiguity rather than assuming equivalence.

For material repetitive or structural transformations (including applicable migrations), apply **Automated Transformation Integrity** and consult the centralized [automated code transformation](../../../refactoring/skills/apply-refactoring/references/automated-code-transformation.md) only when the mechanism decision, discovery or execution warrants it. For behavior-changing migrations use this reference as knowledge within the authorized behavior workflow, not the structural-only Skill. Consume relevant Design constraints and Testing criteria.

For each verification and correction loop, apply the parent Implementation Rule's Verification and Feedback policy, running only the smallest necessary affected test cases (individual cases before whole files or suites) under `contexts/testing/rules/testing.md`. Reconcile actual changes since the last valid check, not merely the last commit; hand off observed scope and material inputs to Git. Publication uses the same affected-scope rule unless Git requires a full-pipeline fallback; it is not a new Implementation stage.

## Composes

* At the existing Change step for authorized structural-only or preparatory work, apply `contexts/refactoring/skills/apply-refactoring/SKILL.md` as the bounded inner transformation procedure, natively or by scoped delegation when materially useful. Pass approved plan/digest, current intention and recorded start, exact scope, baseline and permissions. The inner procedure returns `contracts/refactoring-evidence.md`-compatible evidence; it cannot call this lifecycle, advance intentions or commit. For every material structural transformation, actually load and apply the canonical Refactoring Rule and the bounded apply-refactoring procedure before the protected decision/write; load the preservation and automation references as applicable to the actual concern. Native execution (same session) satisfies this requirement without spawning a specialist. For trivial work, apply the same applicable obligations proportionately without unnecessary delegation or reference expansion. If required content cannot be retrieved, stop the affected operation; do not infer compliance from metadata or claim a specialist ran.
* Reconcile the returned disposition, actual workspace, diff, verification and residuals against the current intention using the Refactoring Evidence contract. Only supported applied/no-op outcomes may pass Outcome; assessed alone does not complete execution, and incomplete/blocked or unresolved results stop dependent progression even with green tests. Reconcile actual effects before any authorized retry; do not relabel a failure as no-op. TDD composes the transformation only after GREEN. Material unexpected dependencies return to Design or plan reconciliation and reapproval as required. A specialist result is not integrated completion.

### Verified no-change outcome

Judge the **whole intention**, not merely the inner REFACTOR diff, against its recorded pre-edit workspace, scope, obligations and actual effects. A no-op requires a supported reason not to transform, observed applicable checks and no unresolved required change or effect. Reconcile index/worktree/untracked state and unrelated pre-existing edits; do not infer no change from an empty staged diff or unchanged HEAD alone. If a required planned result remains unsatisfied, block or replan, rather than mark it fulfilled. Preserve authorized net test, documentation or GREEN changes and use the normal Git handoff if those changes constitute a verified atomic intention. Do not create an empty commit or invent a SHA for a verified whole-intention no-op.

Record the no-op under the existing Design Plan execution evidence with source/plan/intention identity, observed state and rationale; report no change, not a new implementation or commit. If the authorized objective is satisfied without changes and nothing remains, close with verified no-change evidence. If other intentions or PR coverage depend on the planned result, reconcile actual preconditions, scope, dependencies and PR assignment with their owners before continuation. Material changes require a new approved version. Where the runtime requires a commit-backed predecessor or open-start resolution and cannot represent no-op, stop for reconciliation/revised plan rather than bypass the guard or create an artificial commit. Do not count no-op as a verified commit or PR.

### Failure diagnosis boundary

For a nontrivial or unexplained failure, use the canonical Debugging investigation **when it provides material information**; consume the resulting `contracts/debugging-evidence.md` as evidence, not mutation authority. Simple, already-evidenced local failures need no extra delegation. If expected behavior is unsupported, defer to Requirements; if the proposed repair changes a critical architectural contract, defer to Design. Only this authorized Implementation operation may edit production code and related tests. New source revisions or contrary observations require diagnostic revalidation; do not loop through speculative patches or assume a fixed retry count proves an architectural flaw.

## Cross-context Handoffs

* **Before mutation, if PR decomposition is material:** ask the Git Engineer to use `contexts/git/skills/manage-pull-request/SKILL.md` in read-only `plan` mode under `contexts/git/rules/pull-request.md`, unless a current plan already exists. Consume its PR Boundary, included/excluded scope, dependencies and intended base without granting additional implementation or publication authority.
* **After each verified intention with actual changes:** recheck the staged change against the pre-edit reversible-intention partition and hand the Git Engineer the current atomic change boundary (including paths/hunks and unrelated-work exclusions), actual workspace/revision, observed checks and resolved effective local-commit authorization. Git applies `contexts/git/skills/create-semantic-commits/SKILL.md` and returns an observed commit SHA, exact committed scope, resulting repository status, or a blocker. Never perform an unverified substitute commit or count a requested handoff as a completed commit.
* **Explicitly prohibited local commits:** retain the verified intention as uncommitted evidence; do not automatically begin another intention without explicit safe-continuation authorization. A PR plan does not authorize a commit, push, PR creation or merge.

For material durable knowledge apply the Implementation Rule's Durable documentation realization section before the dependent edit and when reconciling intention completion. Consume only applicable source sections and dependencies, maintain authorized durable targets, and bind observed documentation evidence or unresolved obligations to the existing intention and handoff. Direct entry and documentation-only work retain the approved-plan gate.

Apply the Implementation Rule's Durable documentation realization guidance also when no artifact references were supplied. Recover sufficient material knowledge in read-only preflight, route unresolved meaning to its owner and preserve approved-plan and publication boundaries.

## Output

Return the bounded implementation state for a separate Integration stage; report the planned atomic intentions, verified commits or outstanding units without treating a task as a commit. Do not initiate Code Review, Git PR preparation/creation or merge as a side effect of completing this Skill. Report implementation files and affected interfaces, source and design references where available, verification commands and observed results, verified commit SHAs and resulting Git state when authorized and completed, or explicit verified no-change/uncommitted/blocked handoff status; PR-plan status when material; selected test strategy, concrete exception and alternative verification when TDD was skipped; residual risks and readiness. Use `contracts/test-evidence.md` for supported scenario coverage without inventing passed tests.

## Boundary

Only the expressly authorized source and test mutations for the selected slice. A missing or conflicting implementation mutation authorization blocks changes; do not infer it from explicit or implicit Skill activation or a stage name. No implicit requirement approval, unrelated refactoring, push, PR creation, release, deploy, secrets access, destructive external operation, or claims of independent Review.

## Stop Conditions

Block the affected slice on unsupported acceptance semantics, missing material guarantees, unauthorized effects, unsafe repository state, failed/unverified required Git handoff, unproductive retries, or unavailable mandatory verification; preserve independently valid evidence.
