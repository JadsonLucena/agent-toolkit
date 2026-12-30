---
name: backlog-publication
description: "Prepare and safely publish a ready backlog or scoped work-item artifact/PR associations or acceptance checklists after boundary reconciliation, explicit batch approval, and effect verification."
---

# Backlog Publication

## Purpose

Use after backlog planning is ready, or for a scoped artifact-association-only handoff to identified existing work items, an association-only PR handoff with verified PR identity and supported existing work-item references (or a proposed conditional association before PR creation/update), or a scoped acceptance-checklist handoff under the Backlog Publication Contract. Prepare a concise publication review and, only after explicit batch approval, apply the approved operations to an external planning system. An association-only or checklist-only handoff does not require rebuilding the backlog. Direct or implicit Skill selection never approves an aggregate boundary delta or a mutation batch; without explicit preview-bound approval, stop at `PreviewOnly`.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Rule: `contexts/requirements/rules/publication.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`
* Contract: `contracts/backlog-publication.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## State Model

```mermaid
stateDiagram-v2
    [*] --> InspectPlan
    InspectPlan --> ReconcileBoundary
    ReconcileBoundary --> BoundaryGate

    state BoundaryGate <<choice>>
    BoundaryGate --> NeedBoundaryConfirmation: material aggregate delta not confirmed
    BoundaryGate --> PreparePreview: unchanged or aggregate boundary confirmed; no reusable batch
    BoundaryGate --> RevalidateBatch: boundary current and verified original conditional approval and handoff
    NeedBoundaryConfirmation --> ReconcileBoundary: boundary confirmed or revised
    NeedBoundaryConfirmation --> PreviewOnly: confirmation unavailable

    PreparePreview --> Complete: equivalent observed or no proposed material mutation; return dispositions
    PreparePreview --> PresentPreview: proposed mutation requires approval
    PresentPreview --> ApprovalGate

    state ApprovalGate <<choice>>
    ApprovalGate --> PreviewOnly: mutation approval absent or rejected
    ApprovalGate --> RevalidateBatch: presented batch explicitly approved

    RevalidateBatch --> BatchGate
    state BatchGate <<choice>>
    BatchGate --> ReconcileBoundary: material boundary changed or confirmation stale
    BatchGate --> PreparePreview: semantic batch changed only; boundary confirmation current; changed operations only for conditional batch
    BatchGate --> PreviewOnly: required evidence or authority unavailable
    BatchGate --> AwaitPR: conditional batch awaiting approved milestone or verified PR identity
    AwaitPR --> RevalidateBatch: approved milestone and matching PR observed when required
    AwaitPR --> PreviewOnly: milestone or identity unavailable; return pending handoff
    BatchGate --> Complete: no eligible mutation; return observed and pending dispositions
    BatchGate --> ApplyBatch: approved batch, aggregate boundary and required evidence current; PR identity and milestone verified when required; unchanged eligible operations only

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

At InspectPlan, inspect the ready backlog or scoped artifact/PR association or acceptance-checklist handoff, Original and Current Change Boundary when available, source decisions, existing tracker items, target conventions and intended operations.

At ReconcileBoundary and BoundaryGate apply the Publication Rule's Aggregate Boundary Gate and the Requirements Rule's Change Boundary and Scope Drift classifications. Present any required aggregate confirmation before proceeding. At PreparePreview and PresentPreview apply Change Publication Preview, including conditional future work and exact material content where needed. At ApprovalGate and RevalidateBatch apply Mutation Authorization Scope: revalidate the boundary, backlog, actual target state, content, hierarchy, relationships and intended operations immediately before ApplyBatch. At BatchGate and after ReconcileEffects, return material boundary changes or stale aggregate confirmation to ReconcileBoundary before preparing a revised preview; return changes limited to the semantic batch to PreparePreview only when the aggregate boundary decision remains current. Obtain new batch-bound approval for changed material semantics. One explicit decision may cover both the reconciled aggregate boundary and exact presented batch when both are intelligible and explicitly approved; neither decision is implied by the other. If required evidence or authority is unavailable, stop the affected path with its unresolved state rather than applying the batch. Apply only the approved coherent batch (or unchanged eligible conditional subset) using the available provider integration. At VerifyEffects, EffectsGate and ReconcileEffects apply Effect Integrity; report actual external identities, hierarchy, transitions, and unresolved effects; reconcile ambiguous effects before any retry.

At InspectPlan, consume an applicable planning projection under the Work Item Contract's Planning continuity section. Resolve material sources, identities, readiness, boundary and target applicability before preparing the preview; reconcile stale or inaccessible claims with their owners. Revalidate material source and dependency freshness and authorization at RevalidateBatch. The projection does not authorize publication or establish implementation readiness.

For artifact associations, apply the Publication Rule's Artifact association publication section at InspectPlan and PreparePreview to reconcile planned material associations against the proposed batch, then at RevalidateBatch, VerifyEffects and EffectsGate to reconcile authorization and observed association effects. Include material target, representation, content identity, exposure, permissions, disposition and observed outcomes in the same publication handoff. Complete after reconciliation does not mean that all requested associations were published; report any remaining partial, failed or unknown effects. A late design association is a new or amended authorized batch, not a consequence of execution-plan approval.

For priority, dependency and PR associations, apply the Publication Rule's Priority, dependency and delivery associations section through the existing states. Conditional association approval may precede actual PR creation or update only for the separately approved batch; do not enter ApplyBatch for an explicit PR-link mutation until the verified PR identity matches that batch and authorization remains current. For an authorized provider-triggered effect, return the scoped pre-publication decision to Git; Git owns the triggering operation, then returns actual identity/effect evidence for reconciliation. Do not execute a second mutation for a native effect already observed. An existing equivalent relationship is reconciled as observed evidence rather than duplicated. Return the association result to the invoking workflow; Git retains ownership of PR creation and its result.

For planned operational and lifecycle closure items, including scoped late discoveries, apply the Publication Rule's Operational and lifecycle work-item publication section in the existing preview, approval, batch and effect states. Return verified item identities, associations and unresolved effects to the caller; do not execute the underlying operation.

For acceptance-checklist creation or synchronization, apply the Publication Rule's Acceptance checklist publication and synchronization section through the same preview, approval, batch revalidation and effect states, including checklist-only handoffs for existing items. Return verified entry-level effects or explicit pending/conflict/unknown states to the caller; do not infer that a Review verdict, evidence handoff or an earlier batch authorizes a write. No PR identity is required for a pre-PR review or operational-only verification handoff or an explicitly approved non-PR milestone; an advance-approved PR milestone must still be reached before its writes.

For advance-approved check-only or PR-association operations, including preparation of a future batch before Review, use the Contract’s [Conditional delivery batches](../../../../contracts/backlog-publication.md#conditional-delivery-batches) in the same states. At preparation, preview the bound future operations even if their milestone evidence does not yet exist. Return the pending handoff at AwaitPR without polling; when the caller supplies milestone evidence resume at RevalidateBatch with the original approved batch and authority, not a new approval request. For a separately approved non-PR milestone, use its specified evidence instead of a PR identity. Classify each operation independently: reuse equivalent observations (no write), leave unknown or missing entries pending, apply only unchanged eligible mutations, and return only materially changed portions for renewed approval. If none requires mutation, return the reconciled observed/pending effects without ApplyBatch. Preserve the original batch and subset disposition.

When selected source associations include Security Evidence, apply the Security Rule’s safe output boundary in the existing preview and batch authorization. Preserve the approved work-item-to-source relationship, use an authorized access-appropriate reference or separately approved sanitized attachment, and never automatically attach a sensitive assessment to a tracker. Reconcile actual effects under Publication policy.

## Output

Produce a `contracts/backlog-publication.md`-compatible record containing the aggregate boundary state, concise publication preview, authorization state, approved mutation batch when one exists, and observed external effects after mutation.

For conditional or scoped delivery handoffs include per PR/item association and per checklist entry the original batch identity/authorization, milestone, actual target/evidence revision and representation, eligibility, disposition (reused, applied, pending, failed, unknown or not applicable), verified effects and reasons for gaps. A native link or successful item update is not proof of every effect.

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
