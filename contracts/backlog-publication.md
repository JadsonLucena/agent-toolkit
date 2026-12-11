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

When material, the mutation batch includes artifact link, attachment, replacement or removal intent; target item, artifact reference/revision or content identity (see [Artifact Reference Contract](artifact-reference.md)), intended audience/exposure, operation and permission constraints. Observed effects may include actual attachment/link identifiers, source revision/content identity, destination, observed access or uncertainty, and operation-level results. An item creation success does not establish attachment success. Changed material content, target or exposure changes the semantic batch; an unknown upload/link effect remains unknown until reconciled.

## Integrity

* The Original Change Boundary is historical scope evidence; the Current Change Boundary is the presently approved scope.
* A ready backlog does not imply a publication authorization.
* A publication authorization applies only to its approved semantic batch.
* Unknown external effects remain unknown until reconciled.
* Adapters may map this contract to an external work tracker without changing its semantics.
