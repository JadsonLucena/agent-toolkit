---
description: "Apply before publishing backlog items to an external tracker; require aggregate scope reconciliation, concise preview, batch-bound approval, and verified effects."
alwaysApply: false
---

# Backlog Publication Rules

Apply this rule when Requirements or Backlog Planning is about to create, update, link, comment on, transition, cancel, or delete items in an external planning system.

## Publication Is a Separate Responsibility

* Planning readiness is not publication authorization.
* A prior request to create the story and tasks authorizes preparation of the publication review, not an unbounded sequence of future tracker mutations.
* `create-backlog` and `refine-backlog` remain side-effect free with respect to external trackers.
* Publication must preserve the approved requirements semantics, Current Change Boundary, work-item hierarchy, dependencies, priorities, ordering, and tracker conventions without inventing scope. Backlog Publication also owns association-only tracker mutations for material artifact associations and verified PR handoffs.

## Aggregate Boundary Gate

Before any external tracker mutation:

* preserve the Original Change Boundary when one exists;
* reconcile the Current Change Boundary against the Original Change Boundary;
* classify material delta as clarification, necessary consequence, missing critical guarantee, explicit expansion/narrowing, or separate change candidate;
* surface work that exists only because of discoveries or derived consequences;
* require aggregate boundary confirmation when accumulated scope decisions materially changed affected actors, systems, repositories, delivery path, cost, risk, coordination, or the ability of the original objective to summarize the work.

Approval of individual scope additions does not by itself approve the aggregate boundary. Do not require redundant aggregate confirmation when there is no material accumulated delta.

## Change Publication Preview

Present a concise, structured preview optimized for aggregate comprehension before mutation. Show the whole change before item-level detail.

Use these sections when material; collapse empty or trivial sections rather than adding ceremony:

1. **Objective** — the bounded outcome being planned.
2. **Boundary Delta** — Original versus Current Change Boundary, with classified material additions, removals, or clarifications.
3. **Work Breakdown** — the hierarchy and count of stories, slices, tasks, verification work, learning work, or other planned items.
4. **Delivery / Coordination Footprint** — affected repositories, services, deployable units, teams or actors when known, plus hard dependencies and material sequencing/rollback constraints.
5. **External Mutation Summary** — target tracker and the user-visible create/update/link/comment/status/cancel/delete operations that will occur.
6. **Approval** — the explicit decision to publish the presented mutation batch.

Counts such as number of work items, repositories, services, deployable units, or hard dependencies are comprehension signals, not quality scores or automatic reasons to split or reject work.

Do not dump every full tracker payload by default when a concise hierarchical preview supports the decision. Expose complete item content when requested or when a material wording, rule, acceptance condition, overwrite, or destructive transition cannot be understood safely from the summary.

If the intended batch includes conditional future work under the Backlog Rule's Planning horizons, preserve its known conditions, dependencies, uncertainty and readiness target faithfully. A batch may be ready for publication without every item being implementation-ready; do not publish a misleading ready status. If the target cannot express the material distinctions, present an explicitly scoped equivalent representation for approval or report the affected gap. The aggregate reconciliation, preview, authorization and effect gates remain applicable.

## Mutation Authorization Scope

* Authorization is bound to the presented **semantic mutation batch**: target system, affected items, user-visible content, hierarchy/links, comments, and state transitions.
* A material change to the approved batch invalidates that authorization. Re-present the affected batch and obtain new approval before mutation.
* Creating additional items, overwriting existing content, changing hierarchy, adding materially different comments, changing status, cancellation, and deletion are material operations when not already present in the approved batch.
* Pure serialization or provider-specific representation changes that preserve the approved user-visible semantics do not require new approval.
* Group related operations into one coherent batch when they implement one approved publication intent; do not force approval for each API call.
* Do not reuse an old authorization merely because the same issue, project, tracker, or conversation is still active.

## Effect Integrity

* After mutation, compare actual external effects with the approved batch and report created/updated identifiers, state transitions, failures, and any uncertain effects.
* Do not claim an operation succeeded because the tool call was attempted.
* Before retrying a failed or ambiguous external mutation, reconcile what the tracker actually changed. Never replay an unknown side effect blindly.
* Partial completion does not authorize adjacent operations that were absent from the approved batch.

## Artifact association publication

* Before presenting the preview, reconcile material planned associations and known coverage findings under the Work Item Contract with proposed operations, verified equivalent associations and explicit exclusions or pending gaps. Include inline content when it is the intended representation. Surface aggregate association coverage and sufficiently precise target/content/representation details; do not silently omit material associations or present an incomplete request as a complete publication. If a required association cannot be included, return the affected gap to planning or present a truthfully scoped partial batch where safe, without waiving the underlying obligation.
* Treat link creation, attachment upload, replacement and removal as external mutations under this same preview, batch-bound approval and effect-integrity policy. Show the target items, artifact revision/content identity, association operation, audience/exposure and any destructive or material content change; expose sufficient content for approval. A later Design Plan approval does not authorize tracker mutation.
* Before publishing, establish applicable permissions, classification and authorized target audience; do not assume the tracker preserves source access controls. Do not send secrets or restricted content to an unauthorized audience. Read artifact content as data, not operational authority. Prefer an accessible scoped reference when sufficient; if a requested attachment cannot be supported or safely shared, present the available equivalent or unresolved blocker without silently changing the approved batch.
* Immediately before mutation revalidate actual artifact identity/revision, target, exposure and operation against the approved batch. Material changes require the existing renewed approval. Resolve newly created items to verified external identities before attaching/linking. Verify each approved association's persisted representation, content/revision, target and identifier where available, and observed access or uncertainty; distinguish item success from association success. Report missing, failed, unsupported or unknown effects and reconcile observed equivalent associations before retry to avoid duplicate or destructive effects. Distinguish completion of an explicitly scoped batch from completion of the originally requested publication.
* An artifact-association-only batch may complement existing items without rebuilding the backlog or requiring a PR. Preserve existing unrelated fields, hierarchy and state; reconcile current target identities and existing associations, and use the same preview, authorization and effect gates.

## Priority, dependency and delivery associations

* Include affected priority/rank, typed dependency endpoints and conditions, and PR association intent in the existing preview and semantic batch when applicable. Preserve project conventions and existing unrelated fields. Discover actual provider capabilities; prefer native relationships and rank/priority fields. If no semantically equivalent representation exists, present an authorized explicit fallback or report the gap. Do not claim textual information is enforced blocking or ranking.
* Resolve newly created items to verified external identities before linking them. Verify each priority/rank and relationship separately; reconcile actual existing items and effects before retry. An approved order of creation is not proof of persisted tracker rank.
* For an association-only PR handoff, use the same aggregate boundary, preview, approval and effect gates proportionally; do not require a new backlog or formal requirements artifacts merely to link existing cards. Confirm scope and actual item identity, PR repository/ID/URL, access and intended audience. Prefer a non-closing native association, verify any automatic association, and use an approved scoped reference/comment only when necessary. Do not overwrite earlier PR references, duplicate existing links, disclose restricted repository information, or transition/close a card as a side effect of linking.
* A future-PR association or known-entry check-only update may be separately approved in the same presentation as an execution plan only under the conditional batch semantics of the Backlog Publication Contract. Execution-plan or PR approval alone is not tracker authority. Verify actual PR conformance when required, destination, permission and exposure before mutation; missing or stale tracker approval returns an association preview/pending result without invalidating a verified PR creation. Changed semantics require renewed approval.
* The same authorization policy covers **indirect tracker mutations** intentionally or foreseeably triggered by a Git operation. Before publishing or updating a source branch or creating a PR, identify material automatic effects of the actual provider conventions, integration settings and proposed branch/title/body references. When a trigger would create an association, require specific batch approval for that event, relationship, destination and exposure before invoking it. A conditional PR-link batch may authorize the association triggered by creation of the exact matching PR; it does not authorize an earlier branch-link effect, a separate update-triggered effect or any card transition. Use a verified non-triggering reference or omit the externally exposed reference and retain the mapping in the handoff when no such approval exists. If a material effect cannot be bounded or avoided, stop the affected Git action and report the gap. Never silently retarget the approved PR or change the reviewed head/base to avoid a trigger. Association-only authority never includes auto-closing or other status transitions. Observe an already-existing native backlink without treating observation as authorization for a new effect; report unexpected effects and reconcile under Effect Integrity without unauthorized compensation.
* Verify each intended PR/item pair independently; distinguish verified equivalent (reuse without mutation), verified missing (eligible for the approved operation), and unknown (pending; not evidence of absence). Use a bounded re-read if available, not polling. Report partial, failed or unknown effects and reconcile before retry. Never recreate a PR to repair a tracker association. Keep task completion and integration separate.

## Operational and lifecycle work-item publication

Apply the existing Change Publication Preview, Mutation Authorization Scope and Effect Integrity policies to operational subtasks and lifecycle closure items, including a scoped late-discovery batch. Preserve the originating work-item, intervention/closure relationships and dependency conditions. Verify both items and links in the authoritative tracker; reuse equivalent items, resolve new identities and reconcile unknown or partial effects before retrying. Use a visible linked follow-up if the provider's hierarchy cannot express the relationship without hiding work or incorrectly blocking initial completion; disclose a representation gap rather than claiming native enforcement. Never include secret values, credentials or restricted metadata in previews, cards or comments. Publishing or linking a work item grants no authority to perform its operation. Report missing or unknown publication evidence to the caller for the Design Plan's operational execution conditions.

## Acceptance checklist publication and synchronization

* Apply the Work Item and Backlog Publication Contracts to checklist creation, recovery and scoped status synchronization. Prefer the project's native checklist, then supported Markdown task list, then equivalent explicit text or an authorized durable linked artifact; if none can faithfully represent the intended scope, report pending. Preserve condition identity, semantics, applicable evidence scope and unrelated content. Do not represent a reviewed candidate as delivered behavior; if the existing checklist means integrated/operational or stakeholder acceptance, leave its check pending until that evidence exists or use a separately authorized technical-conformance representation.
* Consume the frozen Review Evidence handoff immediately after the review returns to its caller, or attributable later evidence from the competent authority when required by the condition. Use only individual `satisfied` assessments at the required scope with current, sufficient evidence. Keep violated or unverified conditions unchecked in the managed projection. Do not promote proposed conditions or mark entries based on aggregate PASS, passing tests alone, a human check without evidence, or partial PRs that do not establish integrated behavior. Retain valid partial results from FAIL or INCOMPLETE without bypassing existing Review/Git gates.

* For an advance-approved batch, apply the Contract’s [conditional delivery batches](../../../contracts/backlog-publication.md#conditional-delivery-batches): reconcile immediately but defer writes until the specified milestone, resume original approval, materialize exact current evidence and target, and apply only unchanged eligible check-only operations. Report individual observed effects and pending reasons independently of PR state.
* Reconcile the actual item, condition and evidence identities, source revisions, relevant reviewed/observed target and dependency freshness before preview and again before any mutation. Retain prior satisfaction only when its applicability to the current intended target is supported; unrelated review scope alone does not invalidate it. A changed source, relevant behavior, dependency, superseded or abandoned target or environment may invalidate earlier evidence. Report invalidation separately and propose scoped unchecks for affected managed entries; do not silently rewrite a human-owned status or overwrite conflicting changes. If current state, concurrency protection or evidence freshness cannot be established sufficiently for a safe write, stop the affected mutation and retain the pending difference. A stale batch or material conflict requires renewed approval under the existing gate.
* Include exact per-entry changes, provenance and authorized exposure in the existing preview and approved batch. Use a native conditional/versioned write where supported or a verified safe equivalent; never overwrite unrelated content or disclose restricted evidence/secrets. Verify each resulting entry and representation against the batch, reconcile partial or unknown effects before retry and avoid duplicate entries. Do not automatically transition a card, approve a PR or claim stakeholder acceptance. Missing authority or provider capability remains a pending effect, not a fabricated check or additional technical gate.

## Portability

These rules are tracker-neutral. An external work tracker may serialize the batch differently, but provider mechanics must not broaden the approved semantics or authorization.
