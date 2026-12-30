---
name: create-semantic-commits
description: "Create atomic Git commits for authorized completed intentions; verify staged scope, required checks, and message semantics. Use only with local-commit authority."
---

# Create Semantic Commits

## Purpose

Use for each completed intention during authorized implementation, or to partition an explicitly requested change set into the smallest coherent sequence of atomic commits. The Git-owned separation test, not task or TDD cadence, defines the commit unit.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/git.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/git/rules/git.md`
* Rule: `contexts/git/rules/semantic-commit.md`
* Input contract: `contracts/design-plan.md`
* Optional input contract: `contracts/test-evidence.md`

## Preconditions

* Local commits are permitted by a scoped authorized implementation task, or commit creation is explicitly requested for a defined change set; direct or implicit Skill selection alone grants neither staging nor commit permission.
* The repository is inspectable.
* No unresolved Git operation or conflict makes committing unsafe.
* The authorized change set can be distinguished from unrelated work.

## Workflow

```mermaid
stateDiagram-v2
    [*] --> SelectTrigger
    SelectTrigger --> AwaitCompletedIntention: authorized implementation
    SelectTrigger --> InspectRepository: explicit commit request
    AwaitCompletedIntention --> InspectRepository: current intention complete
    InspectRepository --> IdentifyIntentions

    state IntentEvidence <<choice>>
    IdentifyIntentions --> IntentEvidence
    state "Atomicity in semantic-commit.md" as PartitionChanges
    IntentEvidence --> PartitionChanges: sufficiently supported
    IntentEvidence --> NeedDeveloperInput: materially ambiguous
    NeedDeveloperInput --> IdentifyIntentions: clarification received

    PartitionChanges --> PlanConformance: verify approved version and pre-edit evidence or eligible post-hoc origin
    state PlanConformance <<choice>>
    PlanConformance --> StageUnit: supported
    PlanConformance --> Blocked: missing or inconsistent
    StageUnit --> InspectStagedDiff

    state StagedUnit <<choice>>
    InspectStagedDiff --> StagedUnit
    StagedUnit --> CorrectStaging: incoherent / incomplete / unrelated
    CorrectStaging --> StageUnit
    StagedUnit --> DiscoverQualityGates: coherent atomic unit matching one approved intention or eligible post-hoc partition
    DiscoverQualityGates --> InspectPreCommit
    InspectPreCommit --> DetermineMissingChecks
    DetermineMissingChecks --> VerifyUnit

    state Verification <<choice>>
    VerifyUnit --> Verification
    Verification --> ComposeMessage: all required checks passed or hook-verified
    Verification --> DiagnoseFailure: failed / unavailable / unverified

    DiagnoseFailure --> Blocked: verification failed
    ComposeMessage --> EvaluateCommitSemantics

    state CommitSemantics <<choice>>
    EvaluateCommitSemantics --> CommitSemantics
    CommitSemantics --> CreateCommit: sufficiently supported
    CommitSemantics --> NeedDeveloperInput: materially ambiguous

    CreateCommit --> InspectCommit

    state CommitValid <<choice>>
    InspectCommit --> CommitValid
    CommitValid --> BindCommit: commit matches staged intent
    BindCommit --> RemainingChanges: verified SHA recorded against intention or post-hoc record
    BindCommit --> Blocked: observation unresolved
    CommitValid --> Blocked: resulting state unexpected

    state RemainingChanges <<choice>>
    RemainingChanges --> IdentifyIntentions: explicit request with more authorized units
    RemainingChanges --> Completed: implementation unit committed / none remaining

    Completed --> [*]
    Blocked --> [*]
```

The diagram is the procedure. Apply the shared quality-gate discovery and evidence policy in `contexts/git/rules/git.md` and the **Atomic Intention and Separation Test** in `contexts/git/rules/semantic-commit.md`. Do not restate those rules.

At VerifyUnit, consume supplied [Test Evidence](../../../../contracts/test-evidence.md#consumer-ready-handoff) for applicable observed checks. Reconcile actual staged-intention identity, inputs and scope under the Git Rule; obtain only missing or invalidated checks. A structurally complete handoff is not proof of a check or commit.

At each Implementation handoff, reconcile the staged and unstaged diff with the intention boundaries identified **before the first edit**. Reject a combined staged unit if a separately verifiable/revertible behavior was included for task convenience or because it depends on an earlier valid change. Use patch/hunk staging for overlapping files. For an explicit post-hoc commit request of independently existing work with supported origin, reconstruct the intention partition from the actual changes; do not claim that a pre-edit plan existed. Apply Commit Plan Conformance; agent work without an approved pre-edit plan is not eligible for the post-hoc path. If separation is unsafe, document the precise intermediate-state invariant and block on unresolved ambiguity.

## Boundaries

* Commit authorization permits staging and partitioning the already-authorized changes, but it does not authorize editing production or test implementation to make verification pass.
* Commit authorization does not authorize push, merge, rebase of shared history, tag, release, branch deletion, worktree mutation, or remote-ref mutation.
* Do not bypass hooks, required checks, branch protections, signing requirements, or repository policy.
* Do not install/configure coverage tooling, create coverage thresholds, or change test policy merely to satisfy commit verification unless separately authorized.
* Hook presence alone is not verification evidence; follow the shared evidence-scope and freshness policy in `contexts/git/rules/git.md`.
* Use the smallest necessary affected scope (individual test cases before whole files or suites) at the staged-intention boundary under the shared policy; preserve mandatory broader hooks and full fallback. Publication uses the same affected-scope rule unless Git requires a full-pipeline fallback.
* Do not amend or rewrite published history unless separately authorized and sufficiently verified.

## Output

Report the commits created, the separately verified and revertible purpose of each, any justified indivisible grouping, discovered quality gates, checks satisfied explicitly or by the effective hook, coverage mode used when applicable, remaining changes, and any blocked or unresolved state. Never claim a commit exists without repository evidence.
