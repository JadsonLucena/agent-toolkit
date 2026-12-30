# Design Evidence Contract

## Purpose

Carry technical design decisions across the Requirements-to-Implementation boundary without turning Design into a new requirements authority or imposing a template, format, or tool.

## Context Semantics

When material, preserve:

* `context_id` — shared change identity when supplied;
* `change_boundary_ref` — the governing Change Boundary when one exists;
* `source_baseline_ref` — accepted requirement or design baseline used, never invented;
* `slice_ref` — the intended bounded implementation outcome;
* `source_refs` — requirements, constraints, scenarios, associated work-item artifacts, existing code, ADRs and decisions that justify the design; distinguish actual consultation or supported reuse of applicable current evidence from merely known references, and preserve unresolved material source coverage;
* `decision_refs` — stable technical decisions and their owners/authorization when known;
* `design_status` — `sufficient`, `needs-revision`, `needs-clarification`, or `blocked`, scoped to `readiness_for`.

## Technical Decision Semantics

For each material decision, preserve the concern, supported choice, rationale and relevant alternatives/trade-offs; affected responsibilities, interfaces, data contracts or states; assumptions and unresolved authority; and impact on compatibility, deployment, security, recovery and verification where relevant.

Where an investigation materially changes or sustains a decision, preserve the relevant source identity, actually inspected observation and its relationship to the decision, including counterevidence and unresolved limits. Distinguish an unexecuted probe or proposed verification from its observed result. Use existing decision and source references; no separate execution log is required.

A proposed technical decision must remain distinguishable from an approved one when authority is material. The receiving Implementation capability may not assume an unapproved product or contract decision is binding.

## Solution Design and Evaluation

A Solution Design is the technical realization of the accepted slice, not an execution schedule. Preserve material architectural responsibilities/boundaries and detailed mechanisms, static/dependency and dynamic/interaction/state views as applicable, affected interfaces and data ownership, constraints, alternatives, rationale and quality attribute trade-offs. Choose representations proportionate to uncertainty and consequence. Trace material requirement/constraint/scenario references to decision and mechanism references, affected responsibility and intended verification obligations; identify uncovered obligations and unsupported mechanisms.

For design readiness, retain the scope and source baseline of technical evaluation: examined scenarios and failure/counterexamples, mechanism and supporting or contrary observations, unresolved assumptions, disposition and intended verification. For material quality scenarios preserve supported stimulus, environment, affected boundary, response/observable criterion and mechanism; identify unavailable quantitative targets without inventing them. A proposed experiment is not an observed result. Material contradictions or unknowns block the affected design; design sufficiency is not approval, test success or independent Code Review.

Identify long-lived technical knowledge (e.g. architecture descriptions, ADRs, interface contracts, state/data models), authoritative version/location when available, and planned documentation maintenance. Retain or promote it in the consumer project's authorized durable knowledge source independently from a temporary execution-plan store. Design alone does not authorize repository documentation edits.

## Operational and lifecycle obligations

Carry known required external operational changes and temporary interventions, their technical rationale, affected resources/environments, required transition conditions, verification and intended exit/closure conditions under the Work Item Contract. Preserve unresolved conditions explicitly. Design evidence supplies technical obligations to planning; it is not a backlog publication record, authorization, or proof of external state.

## Durable technical knowledge

Where material, carry [artifact references](artifact-reference.md) for the relevant accepted source revisions, affected architecture/design descriptions, ADRs, native interface/data contracts, and behavioral or structural models. Identify authoritative target, intended knowledge delta, ownership, dependency, and verification obligation. A proposed design is not an observed implementation or deployed state; preserve superseded decisions and rationale when meaningful. Reference existing equivalent knowledge rather than mandating new files.

## Integrity and Handoff

* Preserve source identities and upstream semantics. A design alternative is not a business requirement.
* Do not infer acceptance, implementation, passing tests, independent review, rollout or business outcomes from design readiness.
* When a source baseline changes, re-evaluate affected decisions and consumers instead of silently reusing stale design evidence.
* Material contradictions in business rules, scope or acceptance return to the Requirements owner.
* A separate formal design document remains risk- and decision-proportionate. A standalone design may complete without execution planning or approval. A mutation nevertheless requires the approved durable Design Plan; trivial work may reuse established technical decisions or state why no new design is needed. The execution plan references this evidence rather than owning the long-lived solution.

## Consumer-ready handoff

For a material downstream handoff, expose applicable Context Semantics as
named fields using their existing names (labeled Markdown, JSON or native
record). Free text may supplement, not replace, these fields. Keep
`readiness_for` and `design_status` together. Preserve existing identifiers exactly, including when no work item exists.

Associate each material decision's `decision_refs` (when known) with the
supported choice, constraints, affected responsibility/interface/state,
concrete mechanism, guarantee to preserve, intended verification obligation,
accepted source identity/revision and applicable unresolved assumptions.
Use the Technical Decision Semantics and evaluation above. Supply the
material facts, or accessible current references containing the **same material information**; do not leave the consumer to infer an accepted
choice from alternatives, rename identities or recover already-known facts.
A partial design names the unresolved decision, scope and owner.

Implementation, including direct entry, consumes these same decisions and
obligations under the approved Design Plan. Reconcile source/slice, authority
and applicability. If material facts are unavailable, stale, partial or
contradictory, retain unaffected decisions and return the gap to its owner
before the dependent edit. Design sufficiency is not approval. Independent
inspection, new discoveries and source reconciliation remain legitimate.
No new mandatory Design artifact; do not exceed the recipient's authorized scope.

## Portability

These are neutral semantics, not a mandatory YAML/JSON/Markdown representation, ADR format, architecture notation, tool, or runtime dependency.
