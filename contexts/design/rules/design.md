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

## Relational Data and Derived Read Models

* When a relational schema changes materially, derive dependencies and candidate keys from supported business semantics; assess normalization, lossless decomposition, dependency preservation and applicable database constraints rather than imposing a fixed normal form.
* Treat materialization and denormalization as evidence-backed access and consistency trade-offs, not as default remedies for JOINs. Preserve source-of-truth ownership, freshness requirements, maintenance/recovery obligations and measured costs where material.
* Keep persistence schemas and domain models conceptually distinct: relational tables, ORM records and materialized projections do not mechanically define domain entities, aggregate boundaries or API resources. Avoid unnecessary mapping layers for simple cases.

## Output Contracts and Protected Data

* When a slice exposes or changes information across a trust or consumer boundary, derive public response fields, authorized audiences, purpose and necessary transformations from accepted behavior and applicable protection constraints. Omit unnecessary properties before considering masking; masking or a Presenter does not confer authorization.
* Separate outward representation/formatting from domain behavior and authorization policy. Consider Presenter/Output Port, explicit response DTO, serializer or mapper according to the existing architecture and actual risk; no particular class or layer is universally required. Consult `skills/design-solution/references/output-contracts-and-data-protection.md` selectively.

## HTTP API Contract Decisions

* When a slice creates or changes an HTTP API, identify the declared architectural style and applicable published protocol, local contract, and consumer constraints before selecting resource operations or conventions. An HTTP API, a Richardson level, and Fielding's REST constraints are different assessments.
* Preserve HTTP method semantics, authorization, state transitions, representation contracts, failure behavior, caching and conditional requests **where applicable**. Derive explicit choices from supported requirements and standards; do not impose hypermedia, versioned URIs, ETags, idempotent PATCH, or a particular API format universally.
* Capture compatibility and verification consequences of material API changes. Use the conditional guidance in `skills/design-solution/references/http-api-design.md`; Requirements owns unmet behavioral needs, while Design owns the proposed technical realization.

## Refactoring Strategy Selection

* For an evidence-backed structural change, distinguish the observed design problem from a preferred pattern. Assess change amplification, cognitive load, obscured dependencies, information leakage, affected consumers and the cost of verification; code smells or style preferences alone are not sufficient reasons to redesign.
* Choose strategy proportional to the boundary: local behavior-preserving transformation, internal substitution behind an abstraction, compatible API/schema evolution, or incremental displacement of a legacy capability. Consider meaningful alternatives when risk or coupling justifies them, without requiring a pattern catalogue for trivial work.
* Prefer abstractions that hide significant volatile knowledge behind stable interfaces; avoid needless pass-through layers, speculative generality and extra indirection merely to satisfy SOLID, GoF or Object Calisthenics.
* Specify the observable contracts and critical invariants that Implementation must preserve. For replacement or transition architectures, identify routing, coexistence, data ownership, compatibility windows, migration and safe failure/rollback paths. A traffic switch alone does not reverse durable effects.
* Structural improvement and an authorized behavior change remain distinct intentions, even when one prepares for the other; a Design recommendation does not confer mutation or requirements authority.

## Small, Reversible Design

* Prefer the smallest coherent design that can implement and verify the next slice without breaking existing guarantees.
* Preserve compatibility and safe intermediate states when changes span several commits or PRs. Distinguish Git revert from reversal of deployed or durable effects; provide rollback, compensation, reconciliation or forward-fix considerations for material irreversible effects.
* Do not split shared contracts across parallel work until dependencies and integration evidence are explicit. Parallel exploratory analysis may inform one reconciled decision; only authorized Implementation may modify code.
* Document integration, rollout, data migration and operational decisions when risk justifies them, without claiming deployment or measured outcomes.

## Completion and Handoff

* Output should be compatible with `contracts/design-evidence.md` when that semantic handoff is useful.
* Design readiness means material technical decisions for the intended slice are supported, traceable and compatible with applicable requirements. It does **not** imply implementation, successful tests, independent review, release or business outcome.
* Escalate contradictions or gaps in authoritative business semantics to Requirements; do not silently resolve them in Design. Changes to implementation or test artifacts require separately authorized commands.

## Design Plan Composition and Approval

* Before implementation mutation, consolidate the six dimensions and atomic intentions/PR strategy under `contracts/design-plan.md`. Formal architecture analysis remains proportional; trivial, documentation-only and test-only changes require a minimal plan.
* Consume accepted sources without rewriting requirements. Apply Git-owned separation and PR-boundary policy (request Git planning for material alternatives); derive verification obligations without taking over Testing or Review. Mark nonapplicable concerns, material unknowns and blocking decisions explicitly.
* Persist the immutable proposed version outside application source or in an authorized host store; present exact version/digest and material decisions, intentions, checks, reversal boundaries, dependency order, valid intermediate states and PR head/base. Obtain explicit human approval after presentation before implementation. A design-ready result can be pending approval; do not infer approval or operation authority.
* Preserve prior versions and execution records. Material drift returns to Design for a revised, presented and reapproved plan (Requirements if scope/meaning changes); internal in-boundary adjustments may be recorded without rewriting the baseline. No retroactive claims of pre-edit planning. Stop when required persistence or authority is unavailable.

## Foundational Guidance

Apply design reasoning proportionally, drawing where relevant on architecture decision records, design by contract, DDD boundaries, quality attributes, evolutionary architecture and risk-based decision making. These sources inform judgment; they do not become mandatory practices or override the project.
