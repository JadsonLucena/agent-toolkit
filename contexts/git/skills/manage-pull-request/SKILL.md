---
name: manage-pull-request
description: "Plan or prepare coherent PRs, or create authorized remote PRs with conditional first publication of their exact source branches. Never infer merge or force-push."
---

# Manage Pull Requests

## Purpose

Use to plan, prepare, or create pull requests while applying `contexts/git/rules/pull-request.md` and preserving repository safety, reviewability, traceability, and authorization boundaries.

This skill supports three modes:

* **plan** — decompose a larger change into one or more coherent PR boundaries;
* **prepare** — inspect an implemented change and produce a truthful review-ready title, description, readiness state, and scope findings;
* **create** — create the remote PR after preparation and explicit authorization.

Direct or implicit Skill selection never authorizes `create`, branch push, staging, commits, comment resolution, or merge; without explicit `create` authorization, execute only read-only `plan` (before implementation) or `prepare` (for an existing diff), or clarify an ambiguous mode.

## Authorization boundary before remote tools

- **An explicit PR-creation request can authorize first-time publication of only its necessary source branch**, not arbitrary push. Verify exact head/base, remote, repository policy and caller restrictions. Reuse a matching published ref without a push. For an absent ref, verify push authority and apply the Git Rule's atomic absence condition. Never publish when push was prohibited. An existing divergent remote branch requires separate update authority.
- PR creation itself requires its own authorization, verified remote head/base **after any permitted initial publication**, and Code Review/check evidence required by the Git Rule. Merge, release and deployment remain separate operations.
- Before a `create` decision, **retrieve and apply** the relevant sections of `contexts/git/rules/pull-request.md` and `contexts/git/rules/git.md` if they are not already present and verified. Listing a Rule in `## Uses` is not evidence that the host loaded it. Lack of access blocks only the affected creation decision.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/git.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/git/rules/git.md`
* Rule: `contexts/git/rules/pull-request.md`
* Rule: `contexts/git/rules/gitflow.md` when applicable
* Optional contract: `contracts/work-item.md`
* Applicable input contract: `contracts/design-plan.md`
* Optional contract: `contracts/test-basis.md`
* Optional input contract: `contracts/review-evidence.md`
* Optional contract: `contracts/test-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Working State

Maintain, when relevant:

* mode: `plan`, `prepare`, or `create`;
* PR strategy for a multi-outcome request: the authorized increment, candidate single/independent/stacked boundaries, actual dependencies, and whether the assessment preceded implementation;
* repository and hosting-provider conventions;
* intended head and base;
* branch publication state and freshness when material;
* source requirement, rule, use case, scenario, work item, defect, or decision references;
* Product Slice, use-case slice, Architectural Slice, or other delivery-slice context when supplied;
* PR Boundary:
  * primary objective;
  * included changes;
  * excluded/deferred changes;
  * dependencies and ordering;
  * assigned scenarios, acceptance criteria, rules, invariants, or guarantees;
  * expected verification evidence;
  * compatibility, migration, security, privacy, data-integrity, financial-integrity, rollout, observability, and rollback concerns when material;
  * expected larger-scope state after merge;
* final diff and commit evidence when implemented;
* review-relevant size and complexity signals;
* applicable PR template and contribution instructions;
* per-check quality-gate inventory, effective hooks/CI, code identity, semantic scope, material inputs, observed evidence and missing explicit executions (affected-scope tests, lint, build, type checks, coverage when established, and other mandated checks for the publication round, with full-pipeline fallback only after a closed invalidation trigger or unbounded impact);
* Code Review verdict and profile (`advisory` or `gate`), target identity, coverage, required execution/investigation evidence, and known gaps;
* attributable prior Review evidence and continuity disposition, when available; pass references to the Review owner for reconciliation rather than repeating valid investigations or combining results in Git;
* title and description;
* readiness: `ready`, `draft`, or `blocked`;
* remote PR identity and verified state after creation or discovery, supported work-item mapping and association handoff state under the PR Rule.

For prepare/create, consume applicable [Test Evidence](../../../../contracts/test-evidence.md#consumer-ready-handoff) directly at check reconciliation; verify the actual candidate, evidence scope and reuse eligibility under the Git Rule. Do not use a producer claim as proof of verification or permission.

Before selecting a remote action, reconcile available earlier handoffs (including
Delivery) with the actual current diff, accepted Change/PR Boundary, relevant
requirements and scenarios, head/base, checks, review evidence, outstanding
blockers, restrictions, shared limits and uncertain effects. Retain only current
contract-eligible results and pass applicable source context to Review. An
explicitly prohibited push remains prohibited unless unambiguously superseded
for that exact operation. Missing history does not mandate a Delivery replay;
reconstruct the minimum required evidence under Git policy. Known blockers
remain blockers until resolved by their owner with current evidence. Do not
treat a direct Command as a new authority or bypass.

## Workflow

```mermaid
flowchart TD
    START --> Inspect
    Inspect --> AssessStrategy["Pre-Implementation PR Strategy in pull-request.md"]
    AssessStrategy -->|composite, not yet planned, before implementation| DiscoverChange
    AssessStrategy -->|single coherent, plan already assessed, or implementation exists| SelectMode

    SelectMode -->|plan| DiscoverChange
    DiscoverChange --> BuildBoundaries["PR Boundary, Dependent PR compatibility, Decomposition and Reviewability, Size and Complexity in pull-request.md"]
    BuildBoundaries --> EvaluatePlan
    EvaluatePlan --> PlanResult

    SelectMode -->|prepare| InspectDiff
    InspectDiff --> ReconcileBoundary["PR Boundary, Dependent PR compatibility and Approved Plan Conformance"]
    ReconcileBoundary --> EvaluateScope

    EvaluateScope -->|coherent| Verify["Shared Quality-Gate Discovery and Evidence in git.md"]
    EvaluateScope -->|decomposition recommended| SplitFinding
    EvaluateScope -->|unsafe or materially ambiguous| Blocked

    SplitFinding --> Verify

    Verify --> ReviewCheck{"Code Review PASS with full coverage and contract-eligible execution evidence for exact head/base?"}
    ReviewCheck -->|Yes, current evidence| AcceptanceHandoff
    ReviewCheck -->|Missing or stale| RequestReview["Review: request read-only Review-owned evaluation (advisory)"]
    ReviewCheck -->|FAIL or unresolved INCOMPLETE| AcceptanceHandoff
    RequestReview --> AcceptanceHandoff["Reconcile acceptance handoff: verified, pending, or not applicable"]
    AcceptanceHandoff --> ReviewResult{"Actual Review PASS with complete contract-eligible evidence for final head/base?"}
    ReviewResult -->|Yes| SelectTemplate
    ReviewResult -->|No or unavailable| ReviewGap["Record Review findings and missing evidence"]
    ReviewGap -->|prepare| PreparedDraft
    ReviewGap -->|create| Blocked
    SelectTemplate -->|one applicable template| Describe["Template Precedence and Description Integrity in pull-request.md"]
    SelectTemplate -->|no template| Fallback
    SelectTemplate -->|materially ambiguous| Blocked
    Fallback["Load fallback PR description reference"] --> Describe
    Describe --> Gate["Pre-Creation Quality Gate in pull-request.md"]

    Gate -->|prepare: ready| PreparedReady
    Gate -->|prepare: reviewable but incomplete| PreparedDraft
    Gate -->|create: passed pre-publication checks and Review; ready or authorized Draft| CreationGate
    Gate -->|blocked| Blocked

    SelectMode -->|create| LoadPreparedState
    LoadPreparedState --> VerifyRemoteContext
    VerifyRemoteContext --> ExistingPR

    ExistingPR -->|equivalent PR exists| ReportExisting
    ExistingPR -->|none| InspectDiff
    CreationGate["Remote Creation Safety in pull-request.md"]

    CreationGate -->|blocked| Blocked
    CreationGate -->|authorized and publishable| PrePublishPlanGate{"Current plan/provenance, exact head/base, checks/Review, publication authority and Work-item traceability preflight?"}
    PrePublishPlanGate -->|No| Blocked
    PrePublishPlanGate -->|Yes| EnsureHead{"Exact remote source state and permitted operation?"}
    EnsureHead -->|already at intended SHA| VerifyRemoteHead["Confirm exact remote head/base SHA"]
    EnsureHead -->|absent and guarded creation authorized and available| PublishHead["Conditionally create absent ref at exact candidate SHA"]
    EnsureHead -->|divergent, ambiguous or required write denied or unavailable| Blocked
    PublishHead -->|confirmed| VerifyRemoteHead
    PublishHead -->|rejected or unknown| ReconcilePublication["Re-read exact remote ref and actual effect"]
    ReconcilePublication -->|verified exact intended SHA| VerifyRemoteHead
    ReconcilePublication -->|unresolved or mismatch| Blocked
    VerifyRemoteHead --> FinalPlanGate{"Current plan/provenance, exact remote refs, checks/Review, creation authority and Work-item traceability preflight?"}
    FinalPlanGate -->|Yes| CreateRemotePR
    FinalPlanGate -->|No| Blocked
    CreateRemotePR --> VerifyCreated
    VerifyCreated --> AssociationHandoff["Work-item traceability in pull-request.md"]
    AssociationHandoff --> Done

    PlanResult --> Done
    PreparedReady --> Done
    PreparedDraft --> Done
    ReportExisting --> AssociationHandoff
    Blocked --> Done
```

At Done, report the verified result or the precise uncertainty and stop. No automatic review-thread or CI follow-up. Handle requested feedback separately under the PR Rule.

The diagram is the procedure. Apply the rule section named on each decision node. In both `prepare` and `create` modes, check the final PR diff for existing Code Review evidence; if missing, stale or lacking mandatory execution/investigation metadata, request an authorized read-only Review through its owning `contexts/review/skills/review-change/SKILL.md` (a host-native invocation must execute the same workflow) with `review_profile=advisory`. Git consumes the resulting evidence under the contract's Pre-Pull-Request Consumption conditions and must not claim that its own inspection is Review. The author's tests, lint, coverage and implementation-time diff reread do not satisfy the pre-creation floor; neither does a chat PASS or a to-do/plan line to review and open the PR. Inconsistent mode, missing mandatory investigation evidence or unsupported PASS blocks push and creation; do not fill missing facts on behalf of Review. If Review or required tests/lint fail, `prepare` may return a local Draft, but `create` blocks publication regardless of `--draft`. A confirmed Review `FAIL` or unresolved material `INCOMPLETE` must be routed to its responsible correction owner; do not repeat unchanged Review merely to seek a different verdict. For existing diffs, assess decomposition in `prepare` without claiming that pre-implementation planning occurred. A scoped request for one increment does not authorize implementing the entire roadmap.

For first publication at PublishHead, apply the Git Rule's atomic absence condition to the actual write. Native Git can use an explicit absence lease (`--force-with-lease=<exact-ref>:`) with the pinned `<candidate-sha>:<exact-ref>` refspec when repository policy permits it. This authorizes creation of the absent ref only; never use this empty expected value for maintenance of an existing PR branch. Do not use `--force`, a forced refspec or an unguarded alternative. Reconcile a rejected or unknown result before continuing. If the ref is now verified at the intended SHA, reuse it without another push and complete the same final validation; distinguish verified state from attribution of the write. Otherwise report pending publication and stop.

At BuildBoundaries, identify material interactions and expected verification without executing the plan. At ReconcileBoundary, match the actual candidate revisions to those assumptions. During Verify, include necessary interaction checks under the Testing Rule. At both publication decisions recheck any material prerequisite revisions and the validity of the corresponding evidence.

Apply the PR Rule's Work-item traceability section at PrePublishPlanGate and FinalPlanGate, before any triggering push or create. A pending association is not permission to trigger a tracker mutation; consume the Backlog Publication preflight decision when needed, and verify actual effects in the association handoff.

After verifying the created or equivalent remote PR, resume applicable advance-approved conditional batches through Backlog Publication using actual PR identity/head/base and current evidence. Return individual checklist effects (including pending results from a blocked Review) and per-pair association dispositions under the PR Rule; no tracker mutation from Git.

When this workflow requests or consumes applicable Review evidence, reconcile the acceptance synchronization handoff under the Backlog Publication Rule immediately after Review returns, including a blocked prepare/create result. Route it to the existing Backlog Publication owner or report the pending effect; avoid duplicate synchronization when the caller already reconciled it. This applies to direct PR preparation/creation without Delivery, and does not grant tracker authority, require a remote PR identity, or change the existing technical quality gate. At AcceptanceHandoff, reconcile only applicable current individual assessments; if Review was unavailable, record the missing evidence and pending or non-applicable synchronization without inventing results. Every handoff outcome returns to ReviewResult; it is not a tracker-success decision. ReviewResult evaluates the existing exact-target evidence, not the publication result: a known FAIL or unresolved INCOMPLETE remains blocked for creation and is not retried merely to seek PASS.

Before inspection or inclusion of diffs, history, descriptions and supporting artifacts, apply Git/Security rules for safe evidence inspection and disclosure. If relevant Security Evidence exists, preserve current source-bound obligations and limitations in the appropriate handoff without publishing the report or raw sensitive content. No new publication authority or gate.

## Description template selection

Apply Template Precedence and Description Integrity in the PR Rule. Only when no applicable repository or organization template exists, consult [the fallback PR description](references/pull-request-template.md) and use its relevant sections. Preserve required repository fields and observed validation evidence; a fallback is not an alternative quality gate.

## Decomposition Signals

Apply Decomposition and Reviewability and Size and Complexity in `contexts/git/rules/pull-request.md`.

## Output

### Plan mode

Produce:

* ordered PR boundaries;
* primary objective for each PR;
* included/excluded scope;
* dependencies, intended bases and any material shared assumptions to verify;
* traceability to supplied requirements/rules/scenarios/work items/slices;
* required verification and critical guarantees;
* size/complexity risks or decomposition rationale.

### Prepare mode

Produce:

* preparation state: `ready`, `draft`, or `blocked`;
* reconciled PR Boundary;
* scope/decomposition findings;
* applicable template source or fallback decision;
* proposed title;
* complete PR description;
* observed tests, lint, Code Review verdict/profile, target, coverage, provenance, and limitations;
* individual acceptance checklist handoff dispositions under the PR Rule, including when Review blocked preparation;
* material risks, dependencies, and remaining work.

### Create mode

Produce:

* remote PR identifier and URL/reference;
* supported work-item mappings and per-pair association disposition under the PR Rule, including equivalent existing PRs; individual checklist effects and reasons for any pending/failed/unknown outcomes, even on blocked Review;
* verified head/base;
* verified draft/ready state;
* title and description used;
* preparation/verification summary including evidence origins, exact revision/scope, pre-creation Code Review verdict/profile, tests, lint and established coverage;
* any remaining limitations or follow-up work.

## Boundaries

* Planning does not authorize implementation, branch creation, commits, pushes, or remote PR creation.
* Preparing does not authorize modifying production/test code, creating commits, pushing, creating/updating a remote PR, assigning reviewers, labeling, merging, or releasing.
* Creating requires current, complete Code Review `PASS` and passing required checks **before** any PR-purpose push (including the first non-force push) and before creating any remote PR, including Draft, unless an explicit user-only Draft waiver applies. Missing, stale, `FAIL` or `INCOMPLETE` Review blocks both operations unless that waiver applies; report the blocker. Do not publish first and review afterward. A request to create a PR authorizes the missing read-only Review handoff; a Draft is not a bypass. Creating additionally permits **only the first non-force publication of the specifically intended, absent remote source branch** when needed for the authorized PR and not otherwise prohibited. It does not authorize updates to existing remote branches, force-push, history rewrite, reviewer assignment, labels, milestones, auto-merge, merge, branch deletion, release or deployment.
* This skill may diagnose scope, test, implementation, or architecture defects, but diagnosis does not authorize changing those artifacts.
* Do not alter the final diff merely to make the PR description look coherent unless a separate implementation authorization exists.
* Readiness and what the description may claim are the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md`.
* Do not claim verification, readiness, publication, merge, release, or deployment states without corresponding evidence.

## Stop Conditions

Stop only the affected decision and report the blocker when:

* the intended base or head is materially ambiguous;
* repository instructions conflict and no precedence can be established;
* multiple PR templates are plausible and no selection rule exists;
* the diff cannot be reconciled with one coherent objective;
* integration would expose incomplete behavior without required safety guarantees;
* a ready-for-review request does not satisfy the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md`;
* critical verification required by repository policy is unavailable or failing;
* source intent is materially ambiguous and changes the PR boundary;
* secrets or sensitive data would be exposed;
* remote PR creation is requested but the exact source ref is ambiguous or divergent, or its required initial publication cannot be performed atomically within the limited first-publication authority (for example, the user forbids a needed push, permission is missing or conditional creation is unavailable);
* an equivalent open PR already exists and creating another would be duplicative;
* continuing would require an unauthorized code, branch, history, push, merge, release, or deployment mutation.
