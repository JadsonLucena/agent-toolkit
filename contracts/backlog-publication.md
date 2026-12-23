# Backlog Publication Contract

## Purpose

Define a vendor-neutral semantic handoff for reviewing and authorizing publication of planned work to an external tracker. This contract carries the publication plan and observed effects; it does not grant permission by itself or prescribe a provider API.

## Boundary Reconciliation

When material and known, preserve:

* `context_id` and source backlog/work-item references;
* `original_change_boundary_ref` or concise original boundary semantics;
* `current_change_boundary_ref` or concise current boundary semantics;
* `boundary_delta` — classified material changes with source, rationale, and governing decision;
* `aggregate_boundary_state` — for example `unchanged`, `confirmed`, `needs-confirmation`, or `blocked`.

Incremental approvals of individual discoveries are provenance, not automatic aggregate confirmation.

## Publication Preview

A publication preview may carry:

* `objective`;
* `work_breakdown` — concise hierarchy and counts by meaningful work kind;
* `delivery_footprint` — repositories, services, deployable units, teams/actors, dependencies, sequencing, rollout or rollback constraints when known;
* `target_system` — the external tracker/project or equivalent publication target;
* `mutation_batch` — coherent planned operations with affected item identities when existing, user-visible semantic content, hierarchy/links, comments and state transitions;
* `detail_refs` — optional complete item payloads or source artifacts when the concise preview is not sufficient.

The preview is for aggregate comprehension. It need not expose provider-specific serialization that does not change user-visible meaning.

## Authorization Semantics

When authorization is captured, preserve:

* `authorization_state` — for example `pending`, `approved`, `rejected`, or `stale`;
* the mutation batch identity or equivalent stable reference to the approved semantic payload;
* approving authority/provenance when known;
* any explicitly excluded operations or targets.

A material change to scope, content, hierarchy, affected items, comments, status transitions, cancellation or deletion makes the prior authorization stale for the changed portion. Provider-only serialization changes that preserve the approved semantics do not.

## Effect Evidence

After an authorized mutation, preserve when known:

* actual created or updated external item identifiers;
* applied hierarchy/links and state transitions;
* operation-level success, failure, or unknown outcome;
* partial effects and required reconciliation or compensation;
* the observed tracker state used before any retry when a previous effect was ambiguous.

Do not convert an attempted mutation into successful effect evidence.

## Artifact association and effect semantics

When material, the mutation batch includes artifact link, attachment, inline content, replacement or removal intent; target item, artifact reference/revision or content identity (see [Artifact Reference Contract](artifact-reference.md)), intended representation, audience/exposure, operation and permission constraints. Preserve the planned material associations and their reconciliation with the proposed and approved semantic batch, including equivalent observed associations and explicit exclusions or pending gaps. A scoped artifact-association-only batch may target existing items without a new backlog or PR.

Preserve each association's actual persisted representation, attachment/link identifiers where available, source revision/content identity, destination, observed access or uncertainty and operation-level outcome separately from item creation. Distinguish full requested publication, a fully applied narrower authorized batch, and partial, failed or unknown effects. An item creation success does not establish attachment success. Changed material content, target, exposure or association operation changes the semantic batch; an unknown upload/link effect remains unknown until reconciled.

## Work-item ordering, relationships and PR associations

Include intended priority (with established/proposed provenance), rank where supported, and dependency relationship semantics, planned endpoints and operation in the approved mutation batch. Record actual external item IDs, observed priority/rank/relationships, representation, and operation-level outcome separately. A textual fallback is not evidence of native blocking or enforced rank.

A separately approved association-only batch may link verified existing PRs to identified work items without rebuilding a backlog. For a future PR, the batch may instead bind the immutable approved plan/version/digest and logical PR entry, planned repository/head/base and boundary, exact tracker/project/items, association operation, allowed exposure and exclusions. Only bind the actual remote ID/URL after verified conformance to that entry. For an intended provider-triggered association, the batch also identifies the Git event (branch publication or PR creation), triggering reference, expected external effect and exact destination; approval of a future PR link does not cover a separate branch link, card transition, or broader exposure. The actual effect is verified after the triggering operation, not asserted in advance. A materially changed PR, target, relationship or exposure requires renewed approval; no generic future-link permission is implied. Record actual PR identity and verified association (or pending, failed, unknown or not applicable), and existing-equivalent evidence where applicable, separately from PR creation and task completion.

## Operational and lifecycle work-item effects

For a batch containing operational or lifecycle closure items, preserve their Work Item Contract semantics, originating and intervention/closure references, intended hierarchy or linked follow-up, target environment/resource references permitted for the audience, exit conditions and dependency constraints. Distinguish proposed or reused identities, verified external item identities and observed relationship effects. Record unresolved creation/link effects independently; an existing operational item does not establish that its closure item or link exists. Neither item publication nor batch approval authorizes the underlying operational change.

## Acceptance checklist publication and effects

A ready backlog batch may include checklist creation/complementation, and a scoped checklist-only batch may synchronize attributable individual assessments for existing work items without rebuilding the backlog or requiring a PR. Bind exact tracker/project/item and criterion/source identities, expected current entry identity/content/state and revision or equivalent concurrency evidence, intended representation and per-entry change (create, link, check, uncheck or equivalent), authorized exposure, applicable source/evidence reference and target/scope. For review-based changes bind the actual Review Evidence record and reviewed revision; for later verification bind the competent authority's observation and required scope. Preserve original semantic conditions; a changed condition is a Requirements/refinement decision, not status synchronization. Use the same aggregate reconciliation, preview, explicit semantic-batch approval and effect-integrity gates. Approval of implementation, Review or a PR is not tracker authority.

Record observed item/entry identities, persisted representation and individual state, assessment provenance/reference, operation outcome and any stale, conflicting, unsupported, pending or unknown effect separately from intended state. A successful item update is not proof of each check. Preserve evidence history and distinguish a human/externally asserted check from agent-verified conformance. A checkbox is not acceptance, task closure, integration or a Review verdict.

## Integrity

* The Original Change Boundary is historical scope evidence; the Current Change Boundary is the presently approved scope.
* A ready backlog does not imply a publication authorization.
* A publication authorization applies only to its approved semantic batch.
* Unknown external effects remain unknown until reconciled.
* Adapters may map this contract to an external work tracker without changing its semantics.
