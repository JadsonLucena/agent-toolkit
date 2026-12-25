---
name: backlog-planning
description: "Build or refine traceable backlog items from supported requirements and other work sources. Use to slice work, preserve scope, prioritize, order by dependencies, and assess readiness."
---

# Backlog Planning

## Purpose

Use to transform sufficiently defined requirements and other supported work sources into a structured, traceable backlog with decomposition and slicing proportional to the context, without silently changing source semantics.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Modes

### Build

Create planning items from sufficiently specified source material.

### Refine

Improve an existing backlog while preserving requirement semantics and traceability.

Both modes use the same decomposition and validation workflow. Refinement is not a separate source of requirements. On direct entry without an externally selected mode, choose **Build** when creating items from source specifications with no existing target backlog, or **Refine** when updating existing planning items or a projection; preserve existing item/condition IDs and source semantics, clarify material mode ambiguity, and never infer tracker writes.

## State Model

```mermaid
stateDiagram-v2
    [*] --> InspectSources
    InspectSources --> SourceGate
    state SourceGate <<choice>>
    SourceGate --> EvaluateReadiness: reconciled result sufficient
    SourceGate --> ClassifyWork: material planning gap
    SourceGate --> NeedRequirementsClarification: material semantic gap blocks target
    SourceGate --> Blocked: required evidence unavailable
    ClassifyWork --> ShapeSlices
    ShapeSlices --> Trace
    Trace --> CheckSiblingCoherence
    CheckSiblingCoherence --> AnalyzeDependencies
    AnalyzeDependencies --> PrioritizeAndOrder
    PrioritizeAndOrder --> EvaluateReadiness
    EvaluateReadiness --> Readiness

    state Readiness <<choice>>
    Readiness --> Ready: sufficient for assessed scope and planning horizon
    Readiness --> RevisePlan: decomposition, slicing, or traceability issue
    Readiness --> NeedRequirementsClarification: semantic ambiguity
    Readiness --> Blocked: required source unavailable

    RevisePlan --> ShapeSlices
    NeedRequirementsClarification --> InspectSources: clarified source received
    NeedRequirementsClarification --> [*]: report pending and independent results
    Ready --> [*]
    Blocked --> [*]
```

## Workflow

Follow the State Model for each coherent item or batch. When a source or decision blocks only part of the work, return supported independent results, affected items, unresolved questions and dependencies; do not claim the entire backlog is ready or bypass aggregate scope and publication gates. Resume the affected path when clarification is available. Select horizon and readiness under the Backlog Rule's Planning horizons and Acceptance and Readiness sections.

At InspectSources, consume any existing planning projection under the Work Item Contract's Planning continuity section. Reconcile current source identity, scope, freshness, readiness, dependencies and relevant authorization evidence; retrieve material inaccessible knowledge and return unresolved semantics to their authority. Reuse supported stable item and condition identities, not a reconstructed or duplicate backlog. At SourceGate, if the reconciled result already satisfies the stated target, retain it and evaluate only applicable readiness and aggregate obligations; do not rerun classification or slicing. Process only material planning gaps, or stop the affected path if its necessary meaning or evidence is missing.

At InspectSources, apply the Requirements Rule's Work Items and Knowledge Recovery guidance to any existing work item before ClassifyWork, following the Backlog Rule's Artifact associations section. Retain the existing item, relevant recovered sources and proposed associations; refine only supported material gaps without inferring publication permission.

Apply `contexts/requirements/rules/backlog.md` throughout. During ShapeSlices and scoped refinement of late discoveries, apply Operational work and lifecycle closure and include the resulting items and links before sibling coherence, dependency analysis and prioritization. Apply Sibling Coherence and Coordination at CheckSiblingCoherence, Dependencies and Ordering at AnalyzeDependencies and PrioritizeAndOrder, and Prioritization at PrioritizeAndOrder. Requirement semantics remain owned by `contexts/requirements/rules/requirements.md`.

Apply the Backlog Rule's Artifact associations section at Trace and EvaluateReadiness, including the bidirectional reconciliation of material sources and consumers before Ready. Route correctable omissions to RevisePlan and unresolved material meaning/evidence to the existing clarification or blocked outcomes. At EvaluateReadiness apply Planning Closure for the scope of the readiness claim. When assessing the aggregate backlog, reconcile source dispositions, sibling coherence, dependencies, critical guarantees and coverage across relevant items or batches, including reused results; do not infer aggregate readiness from individually sufficient items. Reuse still-valid verification and route correctable aggregate gaps for scoped revision. Return independently sufficient results and disclose unresolved aggregate gaps without claiming whole-backlog readiness. At EvaluateReadiness apply Acceptance checklist planning, including existing checklist recovery; return applicable checklist identities, required verification scope and pending differences under the Work Item Contract, without treating a missing checklist as missing accepted meaning.

When material, consult applicable Security Evidence and accepted security requirements during decomposition/refinement. Preserve source association to the supported protection condition, threat/control verification, dependencies and external prerequisites/closure within the Work Item Contract and current planning horizon. Future work may retain critical guarantees without premature implementation detail; proposed remediations do not expand accepted scope.

## Output

Return Work Item Contract-compatible items and the Backlog Rule's Planning Closure findings, including the Original-to-Current boundary delta when applicable. Surface supported candidates for learning, trimming, deferral or removal even when not converted to work items; identify them as recommendations for the responsible decision owner, not approved changes. Preserve priority provenance, dependency-feasible ordering, applicable operational and lifecycle work, association coverage, dispositions and unresolved access/freshness gaps.

When continuity is needed, return the consumer-scoped planning projection under the Work Item Contract's Planning continuity section. Use an accessible verified working state or an authorized retained representation according to actual consumer and recovery needs; report when durable recovery is unavailable.

Planning does not mutate an external tracker or upload/link artifacts; route publication to `contexts/requirements/skills/backlog-publication/SKILL.md` when the intended scope is ready for its publication decision.

## Stop Conditions

Stop only the affected planning decision and surface the issue when:

* decomposition or slicing would require inventing or materially changing source semantics or expanding/narrowing the Change Boundary without authority;
* a source conflict or unresolved requirement ambiguity prevents the affected decision for its stated readiness target; preserve supported conditional future work and block implementation where material scope, acceptance, critical guarantees or dependencies remain unresolved;
* a required slice would be unsafe or invalid without a guarantee that has not been defined;
* an apparently required task would prematurely encode an unsupported design decision; keep the supported future outcome conditional instead of inventing the task;
* sibling overlap, containment, or an invalid intermediate state cannot be resolved without changing source semantics or delivery authority;
* required planning evidence is unavailable;
* repeated refinement is not reducing a material traceability, dependency, slicing, or readiness problem.
