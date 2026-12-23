# Work Item Contract

## Purpose

Define the neutral semantic handoff for a planning item derived from requirements, defects, risks, decisions, or other explicit work sources. This contract does not impose an issue tracker or delivery framework.

## Context Semantics

Planning handoffs should preserve the surrounding change context when known:

* `context_id` — stable identity for the initiative, change context, or planning scope;
* `sources` — requirements, defects, risks, decisions, or other evidence that justify the work;
* `decisions` — explicit decisions that constrain decomposition or sequencing;
* `assumptions` — material assumptions and confirmation state;
* `open_questions` — unresolved questions that may change item semantics or readiness;
* `conflicts` — unresolved contradictions relevant to the work;
* `status` — semantic state such as `sufficient`, `needs-revision`, `needs-clarification`, or `blocked`;
* `readiness_for` — optional planning horizon or downstream target against which readiness was assessed.

## Required Semantics

A work item should make the following available when material and known:

* stable item identity within its planning scope;
* coherent work intent;
* `work_kind` when the semantic role is material, such as `delivery`, `technical-enabler`, `verification`, `learning`, `migration`, or `operational`; this vocabulary is descriptive and may be extended by the surrounding process;
* parent or coordination relationship when the item is deliberately subordinate to a broader slice or capability;
* verification relationship when an item exists primarily to produce evidence for another work item;
* source references and requirement traceability;
* relevant acceptance evidence;
* dependencies and sequencing constraints;
* risks and blockers;
* explicit assumptions and unresolved questions;
* readiness state for the intended planning horizon, without implying implementation, acceptance, deployment, release, or outcome completion;
* parent goal, use-case, journey, requirement, scenario, Change Boundary, or other semantic context when one exists;
* `change_boundary_ref` when the item belongs to an explicitly modeled Change Boundary;
* `use_case_ref` and the meaningful flow/story/scenario realized by the item when Use-Case 2.0 semantics are available;
* story-map or release-slice context when journey mapping is used;
* `scenario_refs` when the work item realizes or changes explicitly modeled behavioral scenarios;
* slice intent and observable outcome when the item represents an incremental slice;
* learning objective when the item intentionally exists to reduce uncertainty;
* critical guarantees or invariants that the slice must preserve.

## Planning continuity

A planning result may group existing [Requirements](requirements.md) and Work Item handoffs into a portable, consumer-scoped view. This is a projection, not a new authority or mandatory file. Preserve the known `context_id` and available execution identity, objective, Original and Current Change Boundary references, intended horizon, source locations and revisions, governing authority and semantic status, validation/readiness targets, assumptions, risks and unresolved conflicts. Preserve item and requirement identities, associations (including association coverage findings and dispositions under Associated knowledge), dependencies, priority provenance, applicable guarantees, acceptance conditions, evidence and authorization references under their owning contracts. Reference long sources rather than copying them; distinguish absent, unknown, proposed, accepted and superseded knowledge. A planning-ready item is not necessarily implementation-ready.

When continuity across sessions, compaction or agents is needed, the smallest useful view may be serialized in a representation supported by producer and consumer (JSON, YAML, Markdown or an equivalent local format). Durable recovery requires retained, retrievable evidence in an authorized location appropriate for its sensitivity and intended lifetime; an accessible verified working state may otherwise suffice. A reference alone is not proof that its content is accessible, current or authorized. When a formal revision is unavailable, establish source identity and freshness through proportionate current authoritative inspection or direct reconfirmation by its authority; record the basis and time where material. A locally computed digest identifies observed content but does not by itself establish authority or freshness. If reliable identity, freshness or required access cannot be established, the affected claims remain unresolved. No durable store, guaranteed host memory or permission is implied.

Valid reuse or resumption depends on verified identity, scope, source revision or equivalent current-source evidence, semantic status, material dependencies and the relevant approval basis. A material change to a source, boundary, decision or target makes affected claims and dependent items stale or unresolved until reconciled with their owners; retain unaffected claims only when their dependency basis is established. An authorization reference records evidence only for its original bound scope and validity, not a transferable permission. If required current evidence or authorization cannot be established, the affected transition remains blocked. No automatic invalidation or host-enforced validation is implied.

## Progressive planning semantics

For planning across horizons, preserve the supported goal, source/Change Boundary links, known material constraints, critical guarantees, accepted conditions, dependencies, uncertainties and intended outcome for future work under the Backlog Rule's Planning horizons. Record horizon and readiness per item when they differ, including conditions for refinement of future work. The existing readiness state and `readiness_for` are scoped claims, not implementation authority; a conditional future item may be sufficient for its planning purpose while implementation remains unresolved. Unallocated source obligations remain accounted for under Integrity.

For a learning item, preserve the uncertainty, decision to inform, evidence sought, completion condition and affected source/item references when known. A proposed experiment is not observed evidence or an authorized decision. Findings retain identity, traceability and their affected decision basis; unknown impact remains unresolved. Existing local representations may carry these semantics without new fields or item types.

### Illustrative projection

A partial example, not a required schema; the references and revisions are illustrative and must be resolved in an actual execution:

```yaml
context_id: live-ingest
change_boundary_ref: {location: requirements.md#boundary, revision: r1}
horizon: next-experiment
sources:
  - {ref: requirements.md#session-identity, revision: r1, status: accepted}
items:
  - id: LEARN-1
    work_kind: learning
    uncertainty: Whether reconnect events can overlap
    decision: Select session ownership strategy
    evidence_sought: Observed event ordering under reconnect scenarios
    completion_condition: Record observations and limitations
    affects: [FUTURE-1]
    readiness_for: experiment-planning
    status: sufficient
  - id: FUTURE-1
    goal: Maintain exclusive worker ownership
    source_ref: requirements.md#session-identity
    conditional_on: LEARN-1 findings and authorized design decision
    readiness_for: future-planning
    status: sufficient
    implementation_readiness: unresolved
```

This scoped view neither records experiment results nor approves a design, authorizes tracker writes, or proves that a source revision exists. Existing knowledge association, dependency, checklist and integrity semantics still apply.

## Priority and dependency semantics

Record priority when established or reasonably proposed from available evidence: value or rank in the project vocabulary, provenance, and whether it is established or proposed (with rationale for a proposal). Otherwise leave it unspecified. A planned execution position or prerequisite does not establish business priority. Optional project-specific fields may include estimate, owner, iteration, deadline, labels, or implementation notes only when supported by the surrounding process.

For a material dependency, preserve the predecessor and dependent stable identities (external system/project and item identity when known), required predecessor condition and dependent transition (start or completion), whether mandatory or preferred, rationale/source, and observed satisfaction or uncertainty when available. Finish-to-start and finish-to-finish are common relations; start-to-start and start-to-finish are available when they accurately describe the constraint. A condition may be a specific accepted capability, decision, artifact, or integrated revision rather than an entire predecessor's completion. Do not substitute a weaker condition for the required one. Preserve partial order and parallel eligibility separately from priority and tracker rank.

For delivery traceability, preserve supported work-item-to-PR intent and observed associations separately: item identity, logical PR identity when planned, actual hosting repository, remote PR identifier and reference/URL, and association outcome when observed. Multiple PRs per item and multiple coherent items per PR are valid. A PR identity or link is not evidence of task completion or authorization to mutate a tracker.

## Operational work and lifecycle closure

For required operational changes outside versioned artifacts, preserve the operational work item's stable identity and originating work-item references; the authorized target resource, environment and expected state; source/rationale, dependencies and verification evidence; and planned versus observed effects. Use the existing `operational` work kind where useful, not a new mandatory schema. A versioned change (including IaC or a migration script) and its external application have distinct evidence. Do not represent secret values, credentials or restricted resource metadata in a work item or handoff; use permitted references.

For a temporary intervention, including a temporary mechanism implemented in code, preserve its separate lifecycle closure work-item reference, the intervention it closes, intended end state, verifiable exit condition (or explicit unresolved decision), dependent transition, and accountable role/owner when supported. Preserve the closure's planned and observed states independently of the originating delivery. A planned closure is not a contingency rollback, an observed effect, or permission to execute. Use existing parent/coordination and dependency semantics; a lifecycle association alone does not establish a hard completion dependency.

## Acceptance criteria and checklist semantics

Carry the applicable acceptance/completion condition identities and provenance under the Requirements Contract, their work-item association, intended verification scope (reviewed implementation, integrated behavior, operational state or stakeholder acceptance as applicable), and evidence references. Preserve original wording and meaning; distinguish proposed conditions and unresolved material gaps. A checklist is a projection of these conditions, not an additional requirements authority. Keep condition identity distinct from the provider's checklist-entry identity and from an assessment of satisfaction.

For a managed technical-conformance checklist, a check represents a current, attributable satisfied assessment of the particular condition at the stated reviewed target under the Review Evidence Contract; it does not represent integration, deployment, formal acceptance or task completion. Preserve the assessment scope, source revision, evidence and any dependency on subsequent verification. For non-review conditions use attributable observations from the competent verification authority at the required scope; do not invent a Code Review or PR for operational-only work. Preserve previous observations and the latest supported state separately from the actual tracker state, including missing, stale or unsynchronized evidence. A human check without corresponding evidence is not an agent-verified assessment.

## Associated knowledge

When material, preserve item-to-artifact relationships using the [Artifact Reference Contract](artifact-reference.md), including relevant knowledge scope, intended consumer, source revision, authority and planned association (accessible reference, authorized snapshot attachment or concise inline content). Parent and child items may share a reference without duplicating the artifact; record how the child obtains access and any gaps. Preserve the material coverage findings and dispositions from bidirectional source-to-consumer reconciliation, including sources without a relevant consumer, equivalent knowledge, missing associations or unresolved material gaps in the existing planning handoff. Distinguish planned association from existing observed association, publication and permission to publish.

A work item may initially lack attachments or explicit artifact references regardless of its authorship. Preserve supported item scope, recovered source references and their authority/status, material missing knowledge and proposed associations when relevant. Existing equivalent accepted knowledge suffices; a new document, replacement item or publication is not implied.

## Integrity

* Work-item semantics must not silently expand or reinterpret source requirements or the governing Change Boundary.
* A planning item discovered during decomposition is not automatically approved scope; material expansion beyond the Change Boundary requires an explicit requirements/scope decision.
* Missing priority, estimate, owner, or schedule information remains unspecified unless an explicitly identified evidence-based priority proposal is made under the Backlog Rule. A proposal is not an established stakeholder decision.
* One requirement may map to multiple items and one item may trace to multiple related requirements.
* Technical or enabling work must retain an evidenced outcome, requirement, constraint, dependency, risk, or learning objective that justifies it.
* A technical task should normally remain subordinate to a coherent slice or work item when it is only one implementation step of that outcome.
* Incremental slicing must not remove critical financial, security, privacy, compliance, integrity, deduplication, or minimum-observability guarantees that are required from the first usable increment.
* A use-case or actor goal should remain semantically whole even when delivery is split across slices.
* Stable scenario identifiers referenced by planning items must be preserved rather than replaced with tracker-specific item identifiers.
* Material semantic ambiguity must be returned to the requirements source rather than resolved by planning invention.
* Source obligations with no work item must remain explicitly accounted for when they are deferred, rejected, external, out of scope, or intentionally unplanned.
* Work items with no evidenced source or purpose are traceability findings, not automatically valid scope.
* Candidates for deferment, trimming, experimentation, or removal must remain recommendations unless an authorized decision establishes their disposition.

## Portability

The contract defines meaning, not serialization. Platform adapters may map it to issue fields, Markdown, YAML, JSON, or another representation without changing the semantics.
