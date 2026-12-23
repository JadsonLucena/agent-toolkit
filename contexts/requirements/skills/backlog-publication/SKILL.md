---
name: backlog-publication
description: "Prepare and safely publish a ready backlog or scoped work-item artifact/PR associations or acceptance checklists after boundary reconciliation, explicit batch approval, and effect verification."
---

# Backlog Publication

## Purpose

Use after backlog planning is ready, or for a scoped artifact-association-only handoff to identified existing work items, an association-only PR handoff with verified PR identity and supported existing work-item references (or a proposed conditional association before PR creation), or a scoped acceptance-checklist handoff under the Backlog Publication Contract. Prepare a concise publication review and, only after explicit batch approval, apply the approved operations to an external planning system. An association-only or checklist-only handoff does not require rebuilding the backlog.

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
    BatchGate --> ReconcileBoundary: material boundary changed or confirmation stale
    BatchGate --> PreparePreview: semantic batch changed only; boundary confirmation current
    BatchGate --> PreviewOnly: required evidence or authority unavailable
    BatchGate --> AwaitPR: conditional association awaiting verified PR identity
    AwaitPR --> RevalidateBatch: matching PR observed
    AwaitPR --> PreviewOnly: identity unavailable
    BatchGate --> ApplyBatch: approved batch, aggregate boundary and required evidence current; PR identity verified when required

    ApplyBatch --> VerifyEffects
    VerifyEffects --> EffectsGate

    state EffectsGate <<choice>>
    EffectsGate --> Complete: effects match approved batch
    EffectsGate --> ReconcileEffects: partial, failed, or ambiguous effects
    ReconcileEffects --> Complete: reconciled without new mutation
    ReconcileEffects --> ReconcileBoundary: material boundary changed or confirmation stale
    ReconcileEffects --> PreparePreview: new or changed batch only; boundary confirmation current
    ReconcileEffects --> PreviewOnly: required evidence or authority unavailable

    PreviewOnly --> [*]
    Complete --> [*]
```

## Workflow

Follow the State Model.

1. Inspect the ready backlog or scoped artifact/PR association or acceptance-checklist handoff, Original and Current Change Boundary when available, source decisions, existing tracker items, target tracker conventions, and intended mutation operations.
2. Reconcile the Current Change Boundary against the Original Change Boundary. Use the classifications in `requirements.md`. Treat accumulated scope as material when it changes the change's overall meaning, affected parties/systems, delivery path, cost/risk/coordination footprint, or when the original objective no longer summarizes the planned work accurately.
3. If material accumulated scope lacks aggregate confirmation, present the boundary delta and stop before mutation. Do not treat earlier item-by-item approvals as standing aggregate approval.
4. Prepare a concise **Change Publication Preview** using `publication.md`: Objective, Boundary Delta, Work Breakdown, Delivery / Coordination Footprint, External Mutation Summary, and Approval. Prefer a hierarchical whole-change view over a full dump of every item. Preserve conditional future work under the Publication Rule's Change Publication Preview.
5. Present enough exact item content to make material overwrites, acceptance semantics, comments, status changes, cancellation or deletion understandable. Keep provider-only serialization out of the approval surface unless it changes meaning.
6. Wait for explicit approval of the presented semantic mutation batch. An earlier request to create or edit tracker items is not sufficient after the preview has materially changed.
7. Immediately before mutation, revalidate that the Current Change Boundary, backlog, target items, user-visible content, hierarchy and intended operations still match the approved batch. If they changed materially, invalidate the approval. Return material boundary changes or stale aggregate confirmation to ReconcileBoundary before preparing a revised preview; return changes limited to the semantic batch to PreparePreview only when the aggregate boundary decision remains current. If required evidence or authority is unavailable, stop the affected path rather than applying the batch.
8. Apply only the approved coherent batch through the available provider integration. Do not add adjacent cleanups or discovered tracker edits.
9. Verify actual external effects. Report created/updated identifiers, hierarchy, transitions, failures and unknown outcomes. Reconcile ambiguous effects before any retry. Apply the same boundary, batch and evidence gates to a new or changed batch after ReconcileEffects.

At InspectPlan, consume an applicable planning projection under the Work Item Contract's Planning continuity section. Resolve material sources, identities, readiness, boundary and target applicability before preparing the preview; reconcile stale or inaccessible claims with their owners. Revalidate material source and dependency freshness and authorization at RevalidateBatch. The projection does not authorize publication or establish implementation readiness.

For artifact associations, apply the Publication Rule's Artifact association publication section at InspectPlan and PreparePreview to reconcile planned material associations against the proposed batch, then at RevalidateBatch, VerifyEffects and EffectsGate to reconcile authorization and observed association effects. Include material target, representation, content identity, exposure, permissions, disposition and observed outcomes in the same publication handoff. Complete after reconciliation does not mean that all requested associations were published; report any remaining partial, failed or unknown effects. A late design association is a new or amended authorized batch, not a consequence of execution-plan approval.

For priority, dependency and PR associations, apply the Publication Rule's Priority, dependency and delivery associations section through the existing states. Conditional association approval may precede actual PR creation only for the separately approved batch; do not enter ApplyBatch for an explicit PR-link mutation until the verified PR identity matches that batch and authorization remains current. For an authorized provider-triggered effect, return the scoped pre-publication decision to Git; Git owns the triggering operation, then returns actual identity/effect evidence for reconciliation. Do not execute a second mutation for a native effect already observed. An existing equivalent relationship is reconciled as observed evidence rather than duplicated. Return the association result to the invoking workflow; Git retains ownership of PR creation and its result.

For planned operational and lifecycle closure items, including scoped late discoveries, apply the Publication Rule's Operational and lifecycle work-item publication section in the existing preview, approval, batch and effect states. Return verified item identities, associations and unresolved effects to the caller; do not execute the underlying operation.

For acceptance-checklist creation or synchronization, apply the Publication Rule's Acceptance checklist publication and synchronization section through the same preview, approval, batch revalidation and effect states, including checklist-only handoffs for existing items. Return verified entry-level effects or explicit pending/conflict/unknown states to the caller; do not infer that a Review verdict, evidence handoff or an earlier batch authorizes a write. No PR identity is required for a pre-PR review or operational-only verification handoff.

## Output

Produce a `contracts/backlog-publication.md`-compatible record containing the aggregate boundary state, concise publication preview, authorization state, approved mutation batch when one exists, and observed external effects after mutation.

When mutation is not approved or no provider integration is available, return the preview and blocked/pending state without claiming publication.

## Stop Conditions

Stop the affected publication path when:

* the Current Change Boundary materially diverged from the Original Change Boundary and aggregate confirmation is missing;
* the backlog or scoped association/checklist handoff is not ready enough to describe the intended publication truthfully;
* the preview cannot make a material overwrite, hierarchy change, status transition, cancellation or deletion understandable;
* explicit approval of the presented semantic batch is absent, rejected, or stale;
* the provider target or existing item state changed so that the approved batch is no longer accurate;
* an external effect is partial or ambiguous and retry would risk duplicate or unintended mutation;
* completing publication would require an operation outside the approved batch.
