---
name: backlog-planning
description: "Build or refine traceable backlog items from supported requirements and other work sources. Use to slice work, preserve scope, prioritize, order by dependencies, and assess readiness."
---

# Backlog Planning

## Purpose

Use to transform sufficiently defined requirements and other supported work sources into a structured, traceable backlog with decomposition and slicing proportional to the context, without silently changing source semantics.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`

## Modes

### Build

Create planning items from sufficiently specified source material.

### Refine

Improve an existing backlog while preserving requirement semantics and traceability.

Both modes use the same decomposition and validation workflow. Refinement is not a separate source of requirements.

## State Model

```mermaid
stateDiagram-v2
    [*] --> InspectSources
    InspectSources --> ClassifyWork
    ClassifyWork --> ShapeSlices
    ShapeSlices --> Trace
    Trace --> CheckSiblingCoherence
    CheckSiblingCoherence --> AnalyzeDependencies
    AnalyzeDependencies --> PrioritizeAndOrder
    PrioritizeAndOrder --> EvaluateReadiness
    EvaluateReadiness --> Readiness

    state Readiness <<choice>>
    Readiness --> Ready: sufficient for planning horizon
    Readiness --> RevisePlan: decomposition, slicing, or traceability issue
    Readiness --> NeedRequirementsClarification: semantic ambiguity
    Readiness --> Blocked: required source unavailable

    RevisePlan --> ShapeSlices
    NeedRequirementsClarification --> InspectSources: clarified source received
    Ready --> [*]
    Blocked --> [*]
```

## Workflow

Follow the State Model.

Apply `contexts/requirements/rules/backlog.md` for slicing, traceability, sibling coherence, coordination, and closure. During ShapeSlices and scoped refinement of late discoveries, apply its Operational work and lifecycle closure section; include the resulting items and links before sibling coherence, dependency analysis and prioritization. At PrioritizeAndOrder, apply its Prioritization and Dependencies and Ordering sections. Before readiness, compare sibling items for overlap, containment, inconsistent semantic level, invalid intermediate states, and verification work presented as peer delivery work. Use an explicit work kind or relationship only when it clarifies the plan. Do not change requirement semantics; that authority stays in `contexts/requirements/rules/requirements.md`.

At InspectSources, apply the Requirements Rule's Work Items and Knowledge Recovery guidance to any existing work item before ClassifyWork, following the Backlog Rule's Artifact associations section. Retain the existing item, relevant recovered sources and proposed associations; refine only supported material gaps without inferring publication permission.

Apply the Backlog Rule's Artifact associations section at Trace and EvaluateReadiness, including the bidirectional reconciliation of material sources and consumers before Ready. Route correctable omissions to RevisePlan and unresolved material meaning/evidence to the existing clarification or blocked outcomes. Return association intent, dispositions, source revision, consumer scope and unresolved access or freshness gaps through the existing Work Item Contract; do not upload or link externally during planning.

Before readiness, apply the Backlog Rule's Acceptance checklist planning section to applicable items, including scoped recovery/refinement of externally authored items. Return supported conditions, identity/provenance, required verification scope, existing-equivalent checklist references and pending publication or material meaning gaps under the Work Item Contract. Do not treat a missing checklist as missing accepted meaning by itself.

## Output

Produce `contracts/work-item.md`-compatible items with coherent intent, source traceability, Change Boundary reference when applicable, acceptance evidence, slice/learning context when applicable, use-case or journey context when known, dependencies, risks, assumptions, critical guarantees, and readiness state. Keep work-item readiness distinct from requirements validation, implementation, acceptance, deployment, release, and outcome completion.

Include closure findings and candidates for learning, trimming, deferment, or removal without silently deciding their disposition. When an Original Change Boundary exists, preserve the Original-to-Current boundary delta needed for a later publication review.

This skill does not mutate external trackers. Route publication through `contexts/requirements/skills/backlog-publication/SKILL.md` only after planning is ready.

Return supported priority provenance (established, proposed or unspecified), dependency conditions, feasible order/parallel eligibility, and unresolved constraints under the Work Item Contract. Do not invent priority, estimates, owners, iterations, deadlines, or product decisions.

## Stop Conditions

Stop only the affected planning decision and surface the issue when:

* decomposition or slicing would require inventing or materially changing source semantics or expanding/narrowing the Change Boundary without authority;
* a source conflict or unresolved requirement ambiguity changes item scope, acceptance, critical guarantees, or dependency structure;
* a required slice would be unsafe or invalid without a guarantee that has not been defined;
* an apparently required task would prematurely encode an unsupported design decision;
* sibling overlap, containment, or an invalid intermediate state cannot be resolved without changing source semantics or delivery authority;
* required planning evidence is unavailable;
* repeated refinement is not reducing a material traceability, dependency, slicing, or readiness problem.
