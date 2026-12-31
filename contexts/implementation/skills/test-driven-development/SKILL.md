---
name: test-driven-development
description: "Execute RED/GREEN/REFACTOR for authorized testable code changes; preferred when feasible under implement-slice, not standalone test generation or review."
---

# Test-Driven Development

## Purpose

Guide implementation through one small executable behavior at a time with verifiable RED, GREEN and REFACTOR evidence when selected by the owning Implementation workflow. Selection and exceptions are decided by `implement-slice` under the Implementation rule, not by this inner loop. If invoked directly without an authorized outer `implement-slice` intention, recorded start and approved `contracts/design-plan.md`, remain read-only and return blocked rather than self-authorizing RED/edits or simulating a handoff.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/implementation.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

## Uses

* Rule: `contexts/implementation/rules/implementation.md`
* Optional input contract: `contracts/test-basis.md`
* Optional output contract: `contracts/test-evidence.md`
* Optional input contract: `contracts/design-evidence.md`
* Optional diagnosis: `contracts/debugging-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Working State

Preserve the authorized slice, selected behavior and scenario identity when present, test and production change scope, current source revision, commands/results at each phase, newly discovered risks, and unresolved decisions.

## Workflow

```mermaid
flowchart TD
    Select["Test-Driven Execution: choose supported small behavior"] --> Standards["RED: apply Testing test-quality rule to scenario and assertions"]
    Standards --> NeedHelp{"Specialized test authoring needed and authorized?"}
    NeedHelp -->|Yes| Delegate["Testing: optional generate-tests test-authoring handoff"]
    NeedHelp -->|No| Red
    Delegate --> Red["RED: author or adapt and execute focused test"]
    Red --> Why{"Failed for expected behavioral reason?"}
    Why -->|No| Diagnose["Diagnose setup, assumption or mismatch"]
    Diagnose --> Decision{"Valid correction remains in scope?"}
    Decision -->|No| Stop["Record uncertainty and stop"]
    Decision -->|Yes| Red
    Why -->|Yes| Green["GREEN: minimal production change"]
    Green --> Check{"Focused tests and relevant checks pass?"}
    Check -->|No, actionable| Green
    Check -->|No, blocked or unproductive| Stop
    Check -->|Yes| Refactor["REFACTOR: safe structure improvement or explicit no-op"]
    Refactor --> RefactorOutcome{"Applied or justified no-op; obligations reconciled?"}
    RefactorOutcome -->|No, incomplete, blocked or assessment only| Stop
    RefactorOutcome -->|Yes| Verify{"Relevant tests still pass?"}
    Verify -->|No, actionable and authorized| Fix["Diagnose and restore behavior within authorized scope"]
    Fix --> RefactorOutcome
    Verify -->|No, unsafe or no progress| Stop
    Verify -->|Yes| Evidence["Record phase results and test-evidence handoff"]
    Evidence --> Boundary{"Current atomic intention complete?"}
    Boundary -->|Yes| Done["Return to implement-slice for integrated verification and Git handoff"]
    Boundary -->|No, more behavior in same intention| Select
    Boundary -->|New separately revertible outcome; current intention verified| Done
    Boundary -->|Uncertain or blocked| Stop
```

The workflow implements `contexts/implementation/rules/implementation.md` sections **Test-Driven Execution** and **Verification and Feedback**; the rule owns TDD phase invariants. A RED/GREEN/REFACTOR cycle is not automatically a commit boundary: multiple cycles may be needed for one coherent intention **only when they cannot yield separately valid, verifiable/revertible outcomes under Git's separation test**. A task/card is never the default commit boundary; an external `commit per task` cadence is subordinate to `contexts/git/rules/semantic-commit.md`. If a newly discovered behavior is independently reversible, finish and verify the current intention and return to `implement-slice` for its Git handoff before beginning that behavior. Dependencies between valid changes determine ordering, not forced grouping. TDD does not create commits. Apply `contexts/testing/rules/testing.md` as the **canonical test-quality reference** in RED, including relevant observable assertions, test isolation, determinism, scenario traceability and test-level selection, without copying its procedure here.

For unexpected, nontrivial RED/GREEN failures whose causal uncertainty affects the next action, apply the parent `implement-slice` Failure diagnosis boundary. Reuse a current diagnosis or request a bounded authorized investigation; a valid expected RED or evidenced local test setup issue does not require specialist delegation. Do not advance GREEN on an unrelated failing test or derive acceptance from diagnosis.

Where a protected property is material, use accepted requirements/design and applicable Security Evidence to select positive and adversarial negative scenarios for RED/GREEN (including alternate entry, replay, concurrency or failure when relevant). Preserve enforcement points/invariants in REFACTOR. Never use raw secret or customer data, or treat a proposed check as executed.

## REFACTOR Decision

After observed GREEN, inspect the **current authorized intention**, not the whole codebase. Apply the canonical [Refactoring Rule](../../../refactoring/rules/refactoring.md); prefer a verified no-op when no structural benefit is supported. Re-execute focused and affected regression checks after each transformation. A newly uncovered behavior change returns to its responsible owner and is not silently included in REFACTOR. Standalone refactoring with no new testable behavior belongs to the outer implement-slice lifecycle, not an artificial RED cycle. An independently authorized new transformation algorithm may have its own testable behavior and TDD, not a fabricated product RED.

Apply the parent Implementation Rule's Verification and Feedback policy across RED/GREEN/REFACTOR. Preserve the focused expected RED, then verify affected behavior and other applicable checks at the smallest necessary executable unit (individual test cases before whole files or suites). A required full check or uncertain impact still requires broader verification; a focused result is not full pre-PR evidence.

## Composes

* At REFACTOR after observed GREEN, use `contexts/refactoring/skills/apply-refactoring/SKILL.md` for the current approved structural transformation; pass the recorded start, current GREEN baseline, plan/intention and inherited permissions. For a material structural transformation, actually load and apply the canonical Refactoring Rule and apply-refactoring procedure before the transformation; retrieve applicable preservation and automation references. Native application is sufficient for local work; delegate only when materially useful. For an insignificant local cleanup use proportionate guidance; for a justified no-op do not invent an operation. Missing required knowledge blocks the affected action, not unrelated work. Reconcile actual disposition, workspace and affected checks under the Refactoring Evidence contract before advancing TDD. At RefactorOutcome, only a verified applied result or justified no-op with satisfied obligations advances; assessed alone, incomplete, blocked or unresolved effects return to the outer owner even if tests remain green. Diagnose and revalidate scope before any repair; never retry blindly. A REFACTOR no-op preserves legitimate RED/GREEN changes in the whole intention, which still follow the outer integrated verification and Git handoff. The inner procedure cannot restart TDD, the outer lifecycle, or Git. Load the specialized automation reference only when material; new independent intentions return to the outer owner.

For either native RED authoring or the optional Testing handoff, apply the Testing Rule's Executable Specification File Naming section when selecting a new test filename. A test must actually be discovered and fail for the expected behavioral reason to constitute RED.

## RED Test-Authoring Handoff

* **Default:** Implementation authors the smallest supported behavioral test under the Testing rule and executes it. A legitimate RED is an **observed failure for the expected behavioral reason**; an already-passing test, an environmental/setup failure or a weakened assertion is not valid RED evidence.
* **Conditional composition:** when specialized test design or authoring materially helps and the caller's authorized scope and host permit cross-context routing, request `contexts/testing/skills/generate-tests/SKILL.md` through the Testing specialist for **test-artifact design/authoring only**, using `contracts/test-basis.md` or equivalent accepted behavior, scenario IDs, risk boundaries and applicable rules. This is not a mandatory delegation for every TDD cycle.
* **Handoff boundary:** Testing may propose or author **only authorized test files** and report traceability, uncertainty, executed checks and their actual outcomes. The requested behavior is deliberately not implemented yet; communicate that a focused, expected RED is not a defect to fix by relaxing assertions or changing behavior. A standalone Testing workflow may report incomplete/failing verification; do not reinterpret that as a GREEN success or suppress it to satisfy its ordinary completion criteria.
* **Implementation owns the loop:** after optional handoff, Implementation inspects the test against authoritative behavior and Testing quality rules, **executes or verifies RED** and diagnoses the failure before any GREEN production edit. Testing does not own GREEN, REFACTOR, production edits, TDD phase advancement, independent Review or Git actions. If routing is unavailable or would conflict with the intentional RED, follow the native rule-driven path without inventing a specialist invocation.
* Return control to the owning `implement-slice` workflow at each completed atomic intention for integrated verification and atomic Git commit handoff; do not continue merely to satisfy the remaining behaviors of the card. Do not make RED pass by redefining an accepted specification or inventing missing acceptance semantics.

Before RED for a material behavior, apply the [Testing Rule’s property and counterexample derivation](../../../testing/rules/testing.md#test-structure-and-design), including its material acceptance-test design, applicable specialist knowledge, independent expected and prohibited effects, and the smallest risk-representative cases. Preserve material coverage gaps; return to the outer Implementation Check for integrated effectiveness verification rather than running it inside each RED/GREEN cycle.

## Output

Observed RED cause, GREEN passing tests, REFACTOR verification, code/test changes, related scenario identifiers where available, relevant commands and results, incomplete work or blockers. Preserve `contracts/test-evidence.md` semantics using its [consumer-ready handoff](../../../../contracts/test-evidence.md#consumer-ready-handoff); do not label unrun or failed tests passed.

## Boundary

Only test and production edits within the authorized Implementation slice; no upstream requirement approvals, unrelated refactoring, independent Review verdict, Git push, PR publication, deployment or unapproved external side effect.

## Stop Conditions

Stop when the expected behavior is ambiguous, RED cannot be demonstrated for its expected reason, required verification is unavailable, retry has no new progress, or the next fix requires unapproved scope or side effects.

Before RED or any other edit, require the parent Implementation's approved `contracts/design-plan.md` and active intention/start evidence; do not treat the TDD cycle as authority to edit a newly discovered intention. Return material drift to the actual planning owner via the parent before further affected edits; technical design drift returns to Design for evaluation.
