---
name: apply-refactoring
description: "Execute one authorized bounded structural transformation within the human-approved plan and outer Implementation baseline; use direct, native or automated tools with preservation and coverage evidence; not lifecycle or Git orchestration."
---

# Apply Refactoring

## Purpose

Execute a justified structural transformation within the current approved intention (or return a verified no-op). Provide specialized procedure and evidence to the invoking Implementation lifecycle.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/refactoring.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

## Uses

* Rule: `contexts/refactoring/rules/refactoring.md`
* Input contract: `contracts/design-plan.md`
* Output contract: `contracts/refactoring-evidence.md`
* Optional evidence: `contracts/design-evidence.md`, `contracts/test-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Workflow

```mermaid
flowchart TD
    Start["Consume current intention, recorded start, authority and baseline"] --> Gate{"Valid and supported?"}
    Gate -->|No| Stop["Return incomplete/blocked and evidence"]
    Gate -->|Yes| Basis{"Representative preservation evidence adequate?"}
    Basis -->|No| Stop
    Basis -->|Yes| Select["Select smallest suitable transformation or no-op"]
    Select -->|No-op| Return["Return actual transformation evidence"]
    Select -->|Change| Apply["Apply bounded transformation"]
    Apply --> Verify["Inspect actual diff, focused regressions and residuals"]
    Verify -->|Verified| Benefit{"Observed result achieves intended structural benefit within approved intention?"}
    Benefit -->|Yes| Return
    Benefit -->|No, safely reversible within scope| Reverse["Reverse or revise current transformation; verify restored state"]
    Benefit -->|No, unsafe or unresolved| Stop
    Reverse -->|Verified and no further justified change| Return
    Reverse -->|Verified and actionable new evidence| Reconcile
    Reverse -->|Unverified or unsafe| Stop
    Verify -->|Actionable new evidence within same intention| Reconcile["Reconcile partial effects and fresh strategy"]
    Reconcile --> Start
    Verify -->|Unclear, unsafe or scope drift| Stop
```

Consume the outer Implementation lifecycle's current approved plan, pre-edit start, baseline, exact write scope and restrictions; verify they still apply before every write. No fabricated RED for structural-only work. Before the first structural edit, reconcile representative existing tests or authorized characterization/contract tests with the actual callers, contracts and effects to preserve. Explicitly record what the observed baseline covers and does not cover; green status alone is insufficient. If an essential baseline is absent or inadequate, return to outer Implementation for authorized test preparation under Testing's criteria and the existing plan/start gates; do not transform until the material gap is resolved. For noncritical gaps, preserve the justified alternative evidence and limitations. Establish the preservation boundary from [behavior preservation](references/behavior-preservation.md); choose a small reversible transformation (Extract Function, Move Function, Encapsulate Variable), preserve project conventions and re-run affected checks after each material step. Evaluate the actual result against the original structural problem and expected improvement within the current approved intention, not just passing tests. A verified incremental improvement that achieves the bounded intended benefit need not solve the entire larger problem. Do not widen the intention to eliminate unrelated residual structural costs. Remove or safely reverse a newly introduced abstraction that adds indirection without hiding meaningful complexity, within the approved current intention and without erasing unrelated work. Reverify the restored or revised state; a justified no-op is preferable to a net-negative change. If reversal or an alternative is not safe or authorized, stop and return evidence rather than silently retain it. Use [automated code transformation](references/automated-code-transformation.md) for material repeated/structural automation, and consult [strategies](../assess-refactoring/references/refactoring-strategies.md) as needed. Testing owns test criteria and test strategy contributions; do not weaken assertions to hide regressions. A custom algorithm's own new behavior must be planned and executed through the outer Implementation TDD policy, not a recursive TDD or new intention inside this Skill.

Use Debugging's read-only investigation through authorized composition for unexplained failures; stop on missing critical contracts/baseline, failing required checks, scope drift, material unexpected dependencies that invalidate assumptions or may require a technical or execution-plan decision, unverified external effects or no actionable progress. Inspect and route such dependencies to Design or the responsible planning owner; resume only after applicable reconciliation and fresh approval of material plan changes. Reconcile partial writes before retry; route material technical changes to Design and unsupported behavior to Requirements through the caller. Return to caller for integrated checks and the Git handoff; never begin the next intention. Reenter the authority/baseline gate on any retry; select a changed strategy from new evidence and the reconciled workspace rather than repeating blindly.

Use affected verification under `contexts/git/rules/git.md` during transformations and handoff; broaden on uncertain impact and preserve project-required checks. Do not claim a full publication check from partial refactoring evidence.

When applicable, reconcile existing Security Evidence and approved preservation obligations before the transformation. Preserve enforcement points, denial behavior, alternate paths and protected data; verify applicable regression scenarios within the approved outer Implementation lifecycle; never quietly remediate unrelated risks.

## Output

Refactoring evidence bound to actual source and approved intention, changed locations, observed verification, residual scope and disposition. A successful inner transformation is not completed Implementation or Code Review.

## Boundary

Only the current authorized transformation and related in-scope edits. Never invoke implement-slice or TDD as a nested lifecycle, create commits, publish, approve a plan, change business behavior, or issue a Review verdict. If invoked without a valid outer lifecycle, remain read-only and return to the invoking owner for composition. The automation reference can be used by Implementation for authorized behavioral work without invoking this structural-only Skill.
