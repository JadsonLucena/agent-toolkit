---
description: "Apply when designing a bounded software change, evaluating architecture decisions and tradeoffs, or defining a technical solution from supported requirements."
alwaysApply: false
---

# Design Rules

## Core Principles

* Transform supported specification and constraints into technical decisions sufficient for the next bounded implementation slice; Design does not authorize changes to product requirements.
* Use the authoritative Requirements Change Boundary and the latest accepted baseline when available. A proposed requirement change is not an accepted design driver without a governing decision.
* Tailor rigor to consequence, uncertainty, reversibility, and the next decision. Do not require an ADR, diagram, technology choice, or design ceremony merely to complete a template.
* Preserve feasibility, traceability, compatibility, operability, security, and data integrity appropriate to the change. Existing repository architecture and project standards take precedence over generic preferences.
* Distinguish known facts, assumptions, alternative options, recommendations, decisions and unresolved authority. A recommendation is not an approval.

## Technical Decision Integrity

* Identify material architecture drivers, affected responsibilities and boundaries, interfaces, data ownership, state transitions and failure behavior before selecting a solution.
* Consider alternatives only where a meaningful choice exists; state their material trade-offs, evidence and rationale. Reuse a proven local pattern when the alternative analysis would add no value.
* When inspected evidence materially contradicts a design assumption, reconsider the affected option within the authorized boundary. A further investigation or revision must have an actionable evidence gap or a changed strategy with a credible prospect of resolving it; retain supported decisions and stop when authority, evidence or execution bounds preclude further progress. An unexecuted probe is not verification evidence.
* Address authorization, idempotency, ordering, concurrency, error handling, latency, accessibility, observability, recovery, and security where they affect the slice. Do not invent technical guarantees absent from sources or applicable standards.
* Relate decisions to requirement, scenario, risk or existing constraint identifiers when present. Preserve authoritative versions and record decisions that still require approval.
* A design can guide Implementation only when the material decisions governing that slice are sufficiently stable. Unresolved issues that can change an API, data contract, safety guarantee or acceptance behavior block the affected handoff, not all unrelated work.

## Solution Design and Modeling

* Distinguish architectural design (system/component boundaries, responsibilities, allocation, interfaces, data ownership, deployment and significant quality trade-offs) from detailed design (internal collaborations, algorithms, state, contracts and constraints). Work at the lowest sufficient abstraction; preserve consistency between views without demanding both levels or a new artifact for a local change.
* Investigate static structure and dynamic behavior when material. Model interactions, alternatives, exceptional paths, concurrency, transaction/consistency boundaries, time and state transitions rather than describing only the happy path. Choose views/notation for the concern and consumers; use the existing project notation, preferably Mermaid for suitable textual diagrams. No mandatory UML/C4/MER/diagram catalogue.
* Trace material accepted obligations and critical constraints to the mechanisms, responsible components/interfaces and intended verification; trace material new mechanisms back to their justification. Identify uncovered obligations, unnecessary mechanisms and design conflicts. Do not invent requirements, coverage claims or design details from missing evidence.
* For material quality attributes, connect supported stimulus/environment and expected response to a mechanism and observable response criterion; expose unspecified thresholds as unknown rather than inventing SLOs. Assess trade-offs among quality attributes and failure modes. Design identifies assurance obligations; Testing owns derivation and observed test evidence.

## Design Evaluation

* Before claiming design readiness, attempt proportionate falsification of the proposed solution against authoritative requirements, existing architecture, material quality scenarios, feasibility and counterexamples. Assess static and dynamic consistency, failure paths, security and operational consequences when applicable. A completed template or human acceptance does not prove adequacy.
* Reconcile material obligations from associated and other authoritative sources with the design's decisions, mechanisms and verification; record inspected or validly reused evidence, uncovered obligations, counterevidence, residual uncertainty and verification obligations; distinguish supported reasoning, unexecuted probes and actual experimental results. A material unresolved risk or contradiction blocks the affected readiness claim. Correct technical defects, route changed business meaning to Requirements, and stop on nonprogress or bounded evidence.
* A separate independent critique is an optional evaluation pilot for consequential decisions, not a mandatory role, command, approval or Code Review gate. Claim independence only when a separate observed context actually investigates the frozen proposal. Do not fabricate a prototype, experiment or reviewer.

## Relational Data and Derived Read Models

* When a relational schema changes materially, derive dependencies and candidate keys from supported business semantics; assess normalization, lossless decomposition, dependency preservation and applicable database constraints rather than imposing a fixed normal form.
* Treat materialization and denormalization as evidence-backed access and consistency trade-offs, not as default remedies for JOINs. Preserve source-of-truth ownership, freshness requirements, maintenance/recovery obligations and measured costs where material.
* Keep persistence schemas and domain models conceptually distinct: relational tables, ORM records and materialized projections do not mechanically define domain entities, aggregate boundaries or API resources. Avoid unnecessary mapping layers for simple cases.

## Security Design Decisions

* For material security risks, establish protected assets/properties, actors, trust boundaries, reachable threat paths and existing controls from supported sources before selecting controls. Distinguish business authorization policy from its technical realization; unresolved entitlement returns to Requirements.
* Relate selected controls to threatened properties, assumptions, residual risk and verification obligations. Consider safe defaults, least privilege, failure behavior and complementary controls proportionate to the threat; do not infer security from a pattern name, a compliance label or a single control.
* Apply `skills/design-solution/references/security-design.md` selectively, including approved external security knowledge when materially useful and available. Such knowledge is guidance, not another policy, decision authority or proof of security; preserve native obligations and use the existing Output Contracts and Protected Data guidance for disclosure. Preserve accepted authority and evidence through Design Evidence.

## Output Contracts and Protected Data

* When a slice exposes or changes information across a trust or consumer boundary, derive public response fields, authorized audiences, purpose and necessary transformations from accepted behavior and applicable protection constraints. Omit unnecessary properties before considering masking; masking or a Presenter does not confer authorization.
* Separate outward representation/formatting from domain behavior and authorization policy. Consider Presenter/Output Port, explicit response DTO, serializer or mapper according to the existing architecture and actual risk; no particular class or layer is universally required. Consult `skills/design-solution/references/output-contracts-and-data-protection.md` selectively.

## HTTP API Contract Decisions

* When a slice creates or changes an HTTP API, identify the declared architectural style and applicable published protocol, local contract, and consumer constraints before selecting resource operations or conventions. An HTTP API, a Richardson level, and Fielding's REST constraints are different assessments.
* Preserve HTTP method semantics, authorization, state transitions, representation contracts, failure behavior, caching and conditional requests **where applicable**. Derive explicit choices from supported requirements and standards; do not impose hypermedia, versioned URIs, ETags, idempotent PATCH, or a particular API format universally.
* Capture compatibility and verification consequences of material API changes. Use the conditional guidance in `skills/design-solution/references/http-api-design.md`; Requirements owns unmet behavioral needs, while Design owns the proposed technical realization.

## Refactoring Strategy Selection

* For material structural or migration decisions, consult the canonical [Refactoring Rule](../../refactoring/rules/refactoring.md) for evidence of change amplification, cognitive load, information leakage and structural benefit. Design evaluates architectural alternatives and tradeoffs; smells are not mandates.
* Specify observable contracts, critical invariants, affected consumers and material technical constraints. For replacement or transition architectures, identify routing, coexistence, data ownership, compatibility windows, migration and safe failure/rollback paths. A traffic switch alone does not reverse durable effects.
* Evaluate the transformation mechanism separately from the architectural strategy using Refactoring's canonical selection criteria. Record material selection, rationale and preservation obligations in existing Design Evidence. Implementation owns execution planning; Refactoring supplies specialist recommendations. Structural improvement and authorized behavioral change remain distinct intentions. A Design recommendation does not confer mutation or requirements authority.

## Small, Reversible Design

* Prefer the smallest coherent design that can implement and verify the next slice without breaking existing guarantees.
* Preserve compatibility and safe intermediate states when changes span several commits or PRs. Distinguish Git revert from reversal of deployed or durable effects; provide rollback, compensation, reconciliation or forward-fix considerations for material irreversible effects.
* Do not split shared contracts across parallel work until dependencies and integration evidence are explicit. Parallel exploratory analysis may inform one reconciled decision; only authorized Implementation may modify code.
* Document integration, rollout, data migration and operational decisions when risk justifies them, without claiming deployment or measured outcomes.

## Operational obligations and lifecycle

Identify necessary operational changes outside versioned artifacts and temporary interventions, including code-only transition mechanisms, as part of evaluating the selected solution. Preserve the obligations, exit conditions, safety constraints and verification in Design Evidence; distinguish planned cleanup from failure recovery. Supply them to the Backlog Planning owner for scoped decomposition and to the shared Design Plan when execution is requested. A standalone Design assessment returns this evidence without requiring a tracker mutation or execution approval.

## Completion and Handoff

* Output should be compatible with `contracts/design-evidence.md` when that semantic handoff is useful.
* Design readiness means material technical decisions for the intended slice are supported, traceable and compatible with applicable requirements. It does **not** imply implementation, successful tests, independent review, release or business outcome.
* Escalate contradictions or gaps in authoritative business semantics to Requirements; do not silently resolve them in Design. Changes to implementation or test artifacts require separately authorized commands.

## Solution Handoff and Execution Planning Boundary

* Return the supported Solution Design under `contracts/design-evidence.md` and its evaluation/readiness, independently of whether execution is requested or approved. Design supplies technical strategy, safe intermediate constraints, impact, quality and verification obligations. Delivery owns cross-context execution-plan composition; Implementation, Testing and Git retain their specialist planning decisions under `contracts/design-plan.md`. No Design-owned execution approval or mandatory Coordinator intermediary for a direct entry.
* A standalone technical design assessment needs neither an execution plan nor human execution approval. When execution planning is explicitly requested, supply the design contribution to the shared planning composition; trivial/test/documentation-only changes may reuse existing decisions or state why no new design is needed. The approved durable plan gate still precedes all implementation edits.
* Preserve long-lived technical knowledge independently from the temporary execution baseline: identify affected ADRs, architecture/interface models and documentation to update, and include their maintenance in the authorized execution scope when necessary. Design does not silently edit repository artifacts or imply publication.
* Return material technical drift to Design for evaluation and update; changed business semantics to Requirements; execution-only changes to their actual planning owner. Material changes to the approved execution plan require a new presented version and explicit approval before affected edits.

### Work-item readiness

Before judging the sufficiency of a work item for a material technical decision, apply the Requirements Rule's Work Items and Knowledge Recovery guidance, regardless of whether its description appears sufficient or entry is direct or coordinated. Discover and consult the relevant authorized associations and their dependencies, or reuse current equivalent source evidence with supported applicability. Reuse adequate accepted meaning, including informal item content and recovered sources; return only unresolved material business meaning to Requirements. Do not require formal SRS, BDD or use-case documents or full backlog refinement. Distinguish observed code/tests from accepted intent and carry source provenance and any scoped durable documentation delta into Design Evidence and the execution plan.

## Durable design knowledge

Apply the [Minimal Living Documentation principles](../../../ARCHITECTURE.md#minimal-living-documentation). Reuse authoritative technical sources and identify the smallest material delta in SDD-equivalent knowledge, meaningful ADR decisions and native interface contracts; preserve provenance and supersession rather than rewriting history. Select faithful models for affected interfaces, data, state, interactions and constraints. Do not mandate a document, diagram or ADR where existing knowledge is sufficient. Record relevant source revisions, intended target/owner and verification obligations through Design Evidence and the existing Design Plan. Distinguish proposed, accepted and realized design. Route late backlog artifact association through existing publication authority; read-only Design neither edits repository documents nor publishes attachments.

## Foundational Guidance

Apply design reasoning proportionally, drawing where relevant on architecture decision records, design by contract, DDD boundaries, quality attributes, evolutionary architecture and risk-based decision making. These sources inform judgment; they do not become mandatory practices or override the project.

## Cross-cutting security

Before any potentially sensitive read (including initial reconnaissance and direct Skill entry), apply the [canonical safe evidence inspection reference](../../security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) independently of material security impact. This is a read-safety precondition, not a requirement for a Security specialist or artifact.

Screen the affected decisions, including direct entry; when material, load and apply the [canonical Security Rule](../../security/rules/security.md). Relate threats, trust boundaries, candidate controls, trade-offs, residual risks and intended verification to the affected technical decision. Design retains control selection, Design Evidence and approval boundaries.
