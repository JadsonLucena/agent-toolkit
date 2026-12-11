---
name: backlog-publication
description: "Prepare and safely publish a ready backlog to an external tracker after aggregate boundary reconciliation, structured preview, explicit batch approval, and effect verification."
---

# Backlog Publication

## Purpose

Use after backlog planning is ready to prepare a concise publication review and, only after explicit approval of that review, apply the approved batch to an external planning system.

## Uses

* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Rule: `contexts/requirements/rules/publication.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`
* Contract: `contracts/backlog-publication.md`

## State Model

```mermaid
stateDiagram-v2
    [*] --> InspectPlan
    InspectPlan --> ReconcileBoundary
    ReconcileBoundary --> BoundaryGate

    state BoundaryGate <<choice>>
    BoundaryGate --> NeedBoundaryConfirmation: material aggregate delta not confirmed
    BoundaryGate --> PreparePreview: unchanged or aggregate boundary confirmed
    NeedBoundaryConfirmation --> ReconcileBoundary: boundary confirmed or revised
    NeedBoundaryConfirmation --> PreviewOnly: confirmation unavailable

    PreparePreview --> PresentPreview
    PresentPreview --> ApprovalGate

    state ApprovalGate <<choice>>
    ApprovalGate --> PreviewOnly: mutation approval absent or rejected
    ApprovalGate --> RevalidateBatch: presented batch explicitly approved

    RevalidateBatch --> BatchGate
    state BatchGate <<choice>>
    BatchGate --> PreparePreview: boundary or semantic batch changed
    BatchGate --> ApplyBatch: approved batch still current

    ApplyBatch --> VerifyEffects
    VerifyEffects --> EffectsGate

    state EffectsGate <<choice>>
    EffectsGate --> Complete: effects match approved batch
    EffectsGate --> ReconcileEffects: partial, failed, or ambiguous effects
    ReconcileEffects --> Complete: reconciled without new mutation
    ReconcileEffects --> PreparePreview: a new or changed mutation batch is required

    PreviewOnly --> [*]
    Complete --> [*]
```

## Workflow

Follow the State Model.

1. Inspect the ready backlog, Original and Current Change Boundary when available, source decisions, existing tracker items, target tracker conventions, and intended mutation operations.
2. Reconcile the Current Change Boundary against the Original Change Boundary. Use the classifications in `requirements.md`. Treat accumulated scope as material when it changes the change's overall meaning, affected parties/systems, delivery path, cost/risk/coordination footprint, or when the original objective no longer summarizes the planned work accurately.
3. If material accumulated scope lacks aggregate confirmation, present the boundary delta and stop before mutation. Do not treat earlier item-by-item approvals as standing aggregate approval.
4. Prepare a concise **Change Publication Preview** using `publication.md`: Objective, Boundary Delta, Work Breakdown, Delivery / Coordination Footprint, External Mutation Summary, and Approval. Prefer a hierarchical whole-change view over a full dump of every item.
5. Present enough exact item content to make material overwrites, acceptance semantics, comments, status changes, cancellation or deletion understandable. Keep provider-only serialization out of the approval surface unless it changes meaning.
6. Wait for explicit approval of the presented semantic mutation batch. An earlier request to create or edit tracker items is not sufficient after the preview has materially changed.
7. Immediately before mutation, revalidate that the Current Change Boundary, backlog, target items, user-visible content, hierarchy and intended operations still match the approved batch. If they changed materially, invalidate the approval and prepare a new preview.
8. Apply only the approved coherent batch through the available provider integration. Do not add adjacent cleanups or discovered tracker edits.
9. Verify actual external effects. Report created/updated identifiers, hierarchy, transitions, failures and unknown outcomes. Reconcile ambiguous effects before any retry.

For artifact associations, apply the Publication Rule's Artifact association publication section in the existing preview, approval, batch gate and effect reconciliation states. Include material target, content identity, exposure, permissions and observed attachment/link outcomes in the same publication handoff. A late design association is a new or amended authorized batch, not a consequence of execution-plan approval.

## Output

Produce a `contracts/backlog-publication.md`-compatible record containing the aggregate boundary state, concise publication preview, authorization state, approved mutation batch when one exists, and observed external effects after mutation.

When mutation is not approved or no provider integration is available, return the preview and blocked/pending state without claiming publication.

## Stop Conditions

Stop the affected publication path when:

* the Current Change Boundary materially diverged from the Original Change Boundary and aggregate confirmation is missing;
* the backlog is not ready enough to describe the intended publication truthfully;
* the preview cannot make a material overwrite, hierarchy change, status transition, cancellation or deletion understandable;
* explicit approval of the presented semantic batch is absent, rejected, or stale;
* the provider target or existing item state changed so that the approved batch is no longer accurate;
* an external effect is partial or ambiguous and retry would risk duplicate or unintended mutation;
* completing publication would require an operation outside the approved batch.
