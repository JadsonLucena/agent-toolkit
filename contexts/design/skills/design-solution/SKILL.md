---
name: design-solution
description: "Design a bounded implementation slice from supported change intent, evaluating interfaces, alternatives, compatibility, and recovery. Use for technical decisions, not code edits."
---

# Design Solution

## Purpose

Produce enough technical decisions and interface detail to implement the next bounded slice, without re-specifying requirements or editing code.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/design.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/design/rules/design.md`
* Input contract: `contracts/requirements.md` when available
* Input contract: `contracts/work-item.md` when available
* Optional observed diagnosis: `contracts/debugging-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.
* Output contract: `contracts/design-evidence.md`
* Applicable handoff contract: `contracts/design-plan.md` when execution planning is explicitly requested

## Working State

Maintain only material source baseline/Change Boundary, candidate slice, constraints, affected owners and interfaces, architecture/detail and static/dynamic views where needed, quality scenarios and obligation-to-mechanism references, evidence and unknowns, alternatives and rationale, evaluation dispositions, decision authority, compatibility/recovery and durable-documentation needs, and technical readiness.

## Workflow

```mermaid
flowchart TD
    Start["Identify authorized change and next slice"] --> Sources["Core Principles: validate authoritative sources"]
    Sources --> Drivers["Technical Decision Integrity: investigate drivers and constraints"]
    Drivers --> Options{"Material alternative or unknown?"}
    Options -->|Yes| Compare["Technical Decision Integrity: compare options and gather evidence"]
    Options -->|No| Design
    Compare --> Design["Solution Design and Modeling: define sufficient static/dynamic views and mechanisms"]
    Design --> Evaluate["Design Evaluation: falsify against sources, risks and quality scenarios"]
    Evaluate --> Gate{"Material technical obligations supported?"}
    Gate -->|Yes| Ready["Return Solution Design, evaluation evidence and readiness"]
    Gate -->|Requirements ambiguity| Clarify["Return to Requirements owner"]
    Gate -->|Correctable technical gap with actionable evidence or changed strategy| Drivers
    Gate -->|Technical decision unavailable, no progress or bounds reached| Block["Record decision-needed and stop affected slice"]
    Clarify --> Block
```

Apply the named sections in `contexts/design/rules/design.md`; do not copy their invariants into this procedure. Analyze independent concerns in parallel only when evidence and contract reconciliation are possible. When material choices interact, distinguish hard constraints from trade-offs, investigate viable alternatives and evaluate compatible mechanism combinations using the applicable design evaluation guidance. Retain shared premises, affected obligations and unresolved alternatives in the existing working state; do not create a separate reasoning artifact. For an HTTP API contract or behavioral change, load only the relevant sections of [HTTP API design guidance](references/http-api-design.md) before selecting the design; distinguish applicable protocol semantics from optional architecture and provider conventions. For an output boundary, public response shape, field disclosure or sensitive-data transformation, select only the relevant [output contracts and data protection guidance](references/output-contracts-and-data-protection.md), including for non-HTTP interfaces. For a collection-query change involving pagination, sorting, filtering, field projection or related resource expansion, consult [collection query design guidance](references/collection-query-design.md) only for the relevant concerns. For material refactoring, legacy displacement or selection of an automated code transformation, load `references/refactoring-options.md` as [conditional selection guidance](references/refactoring-options.md); keep the selected strategy, compared alternatives and preservation obligations in the existing `contracts/design-evidence.md` handoff rather than inventing a second design contract.

For a relational schema or derived read-model change, consult the relevant parts of [relational data design guidance](references/relational-data-design.md) only when dependencies, normalization, decompositions, indexing, materialization or denormalization are material to the decision; do not impose relational techniques on unrelated storage. Keep evidence and decisions in the existing `contracts/design-evidence.md` handoff.

For material security risks, reconcile available Security Evidence with current material source/premises and accepted policies; consume actual relevant threat/control/verification content, not merely its link. Map approved choices and residual conditions into Design Evidence; do not infer new accepted requirements. Consult [security design guidance](references/security-design.md) to trace threats to controls and verification obligations. Select applicable approved security-audit references through its existing read-only resolver when useful, following that reference's guidance-only and fallback procedure; a design need not have an implementation diff. Preserve material decisions, assumptions and residual risk in Design Evidence; Review independently investigates realized controls.

Select [design modeling](references/design-modeling.md), [quality attribute scenarios](references/quality-attributes.md) and [design evaluation](references/design-evaluation.md) for material concerns; use the smallest sufficient representation/evaluation for a local change. An observed independent critique may be consumed where explicitly authorized; it is not required for readiness or represented as Code Review.

When an observed technical failure materially drives a decision, consume available Debugging Evidence after checking source/runtime identity, causal scope, counterevidence and limits. If a missing diagnosis could change the decision, request an authorized bounded investigation through the Debugging owner rather than duplicating its procedure. A diagnosis is not a design decision or permission to fix; unsupported business intent returns to Requirements.

This diagram terminates at technical readiness or a technical blocker. Standalone read-only Design neither persists an execution plan nor requests execution approval. For an explicitly requested execution plan, pass the evaluated design to the shared composition in the Design Plan Contract; Delivery owns composition, and direct entry may apply that same read-only planning contract without requiring the Coordinator. Present the completed plan and its approval status only when that separate planning operation was requested. Never infer edit authority.

For durable technical knowledge, apply the Design Rule's Durable design knowledge section in the existing workflow and evaluation. Reference source revisions, affected durable targets, owner and intended deltas when material; carry maintenance and verification obligations into the existing Design Plan when execution planning is authorized.

At Sources, apply the Design Rule's Work-item readiness guidance before judging source sufficiency, including direct design entry. At Evaluate and Gate, apply Design Evaluation to material source and obligation coverage using Design Evidence. Use the existing Requirements owner for material semantic gaps; adequate work items need no additional refinement.

## Output

Return a Solution Design compatible with `contracts/design-evidence.md`: source-bound drivers, supported decisions, architecture/detail and static/dynamic views where needed, rationale/trade-offs, responsibility/contract realization, quality mechanisms, traceability, technical evaluation evidence and residual risks, verification obligations, durable documentation impact, and explicit readiness for the intended slice. Apply the [Design Evidence consumer-ready handoff](../../../../contracts/design-evidence.md#consumer-ready-handoff) to return the material decisions and their guarantees in the existing contract, directly consumable by Implementation or shared planning. Record unresolved issues rather than manufacturing decisions. When execution planning is requested, return the distinct plan reference/version/digest and approval state from the shared planning handoff; do not equate design readiness with plan approval.

## Boundary

Read-only design reasoning unless a separately authorized operation permits writing design documents. No production/test code edits, Git mutations, requirement approvals, deployment, or claims of successful verification.

## Stop Conditions

Stop the affected design when source authority, shared contract, risk-sensitive guarantee, or required technical decision is materially unresolved; report the next responsible owner and retained evidence.
