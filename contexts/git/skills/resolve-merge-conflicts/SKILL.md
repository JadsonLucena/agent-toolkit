---
name: resolve-merge-conflicts
description: "Diagnose merge, rebase, cherry-pick, and marker-free interference; when authorized, reconcile intent and verify integrated behavior without implicit continuation or commit."
---

# Resolve Merge Conflicts

## Purpose

Diagnose interfering changes and, when explicitly authorized, apply the smallest evidence-backed resolution preserving valid integrated behavior. This Git capability neither replaces implementation/testing nor claims to perform independent Code Review.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/git.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/git/rules/git.md` (Intent-Preserving Conflict Resolution, Repository State, Conflict and Failure Handling, Shared Quality-Gate Discovery and Evidence).
* Applicable contract: `contracts/design-plan.md`.
* Optional contract: `contracts/requirements.md`.
* Optional contract: `contracts/test-basis.md`.
* Optional contract: `contracts/test-evidence.md`.
* Optional contract: `contracts/work-item.md`.
* Optional technical evidence: `contracts/design-evidence.md`.
* Optional diagnosis: `contracts/debugging-evidence.md`.

## Working State

Track operation type; separately approved diagnose/apply/stage/continue scope; repository refs, worktree/index fingerprint and unrelated changes; base/ours/theirs or missing stages; changed symbols and affected consumers; applicable requirements and source precedence; intended original, per-branch and integrated behavior; risk, invariants, alternatives, decisions, patch scope, checks and outstanding uncertainty.

## Workflow

```mermaid
flowchart TD
    Start --> Preflight["Inspect operation, Git state, refs and authorization"]
    Preflight --> ThreeWay["Reconstruct base, ours and theirs, including missing stages and rebase role semantics"]
    ThreeWay --> Intent["Examine history, valid intent, supersession, contracts, tests and consumers"]
    Intent --> Interference["Detect textual, structural and marker-free semantic interference"]
    Interference --> Decision{"Integrated behavior and precedence established?"}
    Decision -->|no| NeedDecision["DEFER_DECISION: retain evidence; stop"]
    Decision -->|yes| Choose["Compare semantic outcomes under git.md Intent-Preserving Conflict Resolution"]
    Choose --> Permission{"Applying the chosen patch authorized?"}
    Permission -->|no: diagnose| ReportPlan["Report reasoned proposal without mutation"]
    Permission -->|yes| PlanCheck{"Current approved plan or supported integration-only provenance, scope and authority?"}
    PlanCheck -->|Yes| Apply["Modify only approved paths, protect unrelated work"]
    PlanCheck -->|No or material drift| Reconcile["Route to responsible owner; shared planning/reapproval when needed"]
    Reconcile --> Blocked
    Apply --> Verify["Verify exact integrated snapshot, diff, tests, invariants and actual checks"]
    Verify --> Status{"Sufficient evidence and guarantees verified?"}
    Status -->|yes| ReportVerified["Report exact resolution and evidence; no implicit continue/commit/push"]
    Status -->|no: in-scope repair| Revise["Propose revised patch read-only"]
    Revise --> PlanCheck
    Status -->|no: unsafe, unknown or out of scope| Blocked["Report failure, limitations or decision-needed; stop"]
```

The diagram is the procedure. The semantic outcome definitions and risk/safety invariants have one canonical owner in `contexts/git/rules/git.md`. Investigate further context only when it can affect a material integration decision.

For material technical decisions, reconcile accepted Design Evidence with base/ours/theirs and actual consumers. When an integrated snapshot has an unexplained technical failure, reuse a current diagnosis or request a separately authorized bounded Debugging investigation if it can change the integration decision. Do not delegate Git conflict ownership, interpret a diagnosis as permission to repair, or use stale per-branch evidence as proof of integrated behavior.

## Decision Evidence

Report a lightweight, portable record without inventing a new cross-context contract:

* `operation/target`: merge/rebase/cherry-pick, affected files/symbols, verified refs and resolved snapshot/workspace fingerprint.
* `sources`: base/ours/theirs provenance, commits, requirements, decisions, consumers, tests, explicit supersession and unknown sources.
* `behavior`: previously valid behavior, intent per side, required integrated behavior and preserved/superseded invariants.
* `decision`: one justified semantic strategy, rejected alternatives and `decision-needed` questions when applicable.
* `verification`: actual check commands, target identity, scope and `passed` / `failed` / `not-run` / `blocked` / `stale` / justified `not-applicable` outcome, including interaction tests where material.
* `plan_conformance`: applicable version/digest, preserved intentions, scope, reconciliation and updated evidence obligations, or supported independent-work provenance; material changes require reapproval before edits.
* `limitations`: unreviewed effects, remaining Git operation, authorization needed and unresolved risks.

The record is a recommendation or integration result, not a claim of an independent review gate.

## Output

Distinguish `diagnosed`, `patch-applied`, `verified`, `blocked` and `decision-needed`. Clearing markers or staging changes is not verification. State separate next steps and permission requirements.

## Boundaries

* Diagnosis is read-only. Edits and staging have separate explicit permissions and touch approved paths only.
* Do not modify unrelated code, fabricate domain precedence, erase existing work, install helpers, access unapproved services, or silently make business decisions.
* Do not continue an operation, create a commit, push, merge a PR, force-update refs, tag, release or deploy without separate authorization.
* Consume Requirements/Testing evidence through neutral contracts; do not invoke internal agents/skills of another context or claim independent review.
* Native Git/source analysis works without external merge tools. Optional structural merge engines and `rerere` never determine semantic correctness.

## Stop Conditions

Stop on material contradiction without precedence, unavailable essential Git context, unsafe or unauthorized mutation, failed required checks, unacceptable residual risk, or unproductive rework. Preserve the active operation; do not abort it without authorization.

