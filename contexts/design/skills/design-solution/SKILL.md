---
name: design-solution
description: "Design a bounded implementation slice from supported change intent, evaluating interfaces, alternatives, compatibility, and recovery. Use for technical decisions, not code edits."
---

# Design Solution

## Purpose

Produce enough technical decisions and interface detail to implement the next bounded slice, without re-specifying requirements or editing code.

## Uses

* Rule: `contexts/design/rules/design.md`
* Input contract: `contracts/requirements.md` when available
* Input contract: `contracts/work-item.md` when available
* Output contract: `contracts/design-evidence.md`
* Output contract: `contracts/design-plan.md`

## Working State

Maintain only material source baseline/Change Boundary, candidate slice, constraints, affected owners and interfaces, evidence and unknowns, alternatives and rationale, decision authority, compatibility/recovery needs, and readiness.

## Workflow

```mermaid
flowchart TD
    Start["Identify authorized change and next slice"] --> Sources["Core Principles: validate authoritative sources"]
    Sources --> Drivers["Technical Decision Integrity: investigate drivers and constraints"]
    Drivers --> Options{"Material alternative or unknown?"}
    Options -->|Yes| Compare["Technical Decision Integrity: compare options and gather evidence"]
    Options -->|No| Design
    Compare --> Design["Small, Reversible Design: define interfaces and safe slice"]
    Design --> Verify["Completion and Handoff: reconcile against requirements and constraints"]
    Verify --> Gate{"Material decisions supported?"}
    Gate -->|Yes| Compose["Compose proportional Design Plan and reconcile obligations"]
    Compose --> Persist["Persist exact version and present to developer"]
    Persist --> Approval{"Explicit approval of this version verified?"}
    Approval -->|Yes| Ready["Record approved plan reference and readiness"]
    Approval -->|Pending/rejected/unavailable| Block
    Gate -->|Requirements ambiguity| Clarify["Return to Requirements owner"]
    Gate -->|Correctable technical gap with actionable evidence or changed strategy| Drivers
    Gate -->|Technical decision unavailable, no progress or bounds reached| Block["Record decision-needed and stop affected slice"]
    Clarify --> Block
```

Apply the named sections in `contexts/design/rules/design.md`; do not copy their invariants into this procedure. Analyze independent concerns in parallel only when evidence and contract reconciliation are possible. For an HTTP API contract or behavioral change, load only the relevant sections of [HTTP API design guidance](references/http-api-design.md) before selecting the design; distinguish applicable protocol semantics from optional architecture and provider conventions. For an output boundary, public response shape, field disclosure or sensitive-data transformation, select only the relevant [output contracts and data protection guidance](references/output-contracts-and-data-protection.md), including for non-HTTP interfaces. For a collection-query change involving pagination, sorting, filtering, field projection or related resource expansion, consult [collection query design guidance](references/collection-query-design.md) only for the relevant concerns. For material refactoring or legacy displacement, load `references/refactoring-options.md` as [conditional selection guidance](references/refactoring-options.md); keep the selected strategy, compared alternatives and preservation obligations in the existing `contracts/design-evidence.md` handoff rather than inventing a second design contract.

For a relational schema or derived read-model change, consult the relevant parts of [relational data design guidance](references/relational-data-design.md) only when dependencies, normalization, decompositions, indexing, materialization or denormalization are material to the decision; do not impose relational techniques on unrelated storage. Keep evidence and decisions in the existing `contracts/design-evidence.md` handoff.

Use [design planning guidance](references/design-planning.md) to compose the plan. Standalone read-only design assessment may return decisions without requesting implementation approval; when planning an implementation, return the persisted plan even if pending approval and stop affected mutation.

## Output

Produce `contracts/design-evidence.md`-compatible decisions, alternatives when material, interface/behavior realization, risks, relevant assumptions, source references, verification needs, and explicit readiness for the intended slice. Record unresolved issues rather than manufacturing decisions.

## Boundary

Read-only design reasoning unless a separately authorized operation permits writing design documents. No production/test code edits, Git mutations, requirement approvals, deployment, or claims of successful verification.

## Stop Conditions

Stop the affected design when source authority, shared contract, risk-sensitive guarantee, or required technical decision is materially unresolved; report the next responsible owner and retained evidence.
