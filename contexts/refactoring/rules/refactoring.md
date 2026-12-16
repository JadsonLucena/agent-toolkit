---
description: "Apply to evidence-based structural refactoring or material automated code transformations; preserve semantic identity, scope, coverage and verification integrity."
alwaysApply: false
---

# Refactoring Rules

## Structural value and preservation

* Justify improvement by observed change amplification, cognitive load, hidden dependencies, information leakage, coupling, cohesion or test friction; distinguish accidental complexity from domain constraints. Smells and SOLID, GRASP, Clean Code, Object Calisthenics or GoF pattern preferences are investigative signals, not mandates. Prefer deep abstractions that hide volatile knowledge over pass-through layers or speculative generality; an evidenced no-op is valid. Judge the actual result against the original problem; do not retain a new abstraction that adds indirection without hiding meaningful complexity. Apply the bounded procedure for safe reversal or return a blocker.
* Behavior-preserving refactoring retains applicable observable contracts, invariants, consumer compatibility and effects. Distinguish accepted behavior, observed behavior, existing defects and authorized behavioral changes. Do not alter acceptance or silently fix a defect under structural intent. Requirements owns business semantics; Design owns material architectural decisions.
* Use the smallest coherent reversible transformation, within the current approved intention; preparatory work must be needed, authorized and independently verifiable under Git's atomicity policy. Preserve valid intermediate states and unrelated work.

## Automated Transformation Integrity

* Choose a proportionate mechanism separately from architectural strategy: direct editing, native semantic tooling, validated existing automation, custom codemod or hybrid; neither repetition nor a numeric threshold mandates automation. Consider precision, discovery, total effort, verification, compatibility and recovery.
* Establish matching identity, applicability, exclusions and actual source-bound coverage. A syntax match is not proof of semantic identity. Do not automatically mutate unresolved candidates or silently discard failed/uninspected occurrences; distinguish discovery, processing, verification and behavioral coverage.
* Validate mechanisms under Testing's canonical criteria and verify actual diff and product obligations. Inspect bounded preview or equivalent isolated trial when material and feasible. Reconcile writes, residuals, scope, composition/order, failures and recovery. Do not infer coverage from samples or successful processing; use recoverable incremental evidence when actual host bounds apply.
* Apply existing Implementation safety and effect permissions, including third-party provenance/exposure, approved helper/test edits and recovery from partial execution. Automation may also serve authorized behavior changes; it does not reclassify them as refactoring or waive their acceptance obligations.

## Boundaries

Apply the existing Design Plan and Implementation gates before any edit; do not copy or waive them. Testing owns test quality, Debugging causal diagnosis, Git commits and PRs, Review its single verdict, Delivery coordination. Pause affected work when a material unexpected dependency may invalidate an approved assumption, scope or technical decision; return it to the responsible owner. Missing material evidence prevents transformation completion; an unverified preservation claim is not success. No mandatory specialist, tool, new stage or gate.

## Cross-cutting security

Apply the [canonical Security Rule](../../security/rules/security.md) at relevant protected decisions, including direct invocation. Actually load and apply applicable policy and selective security knowledge when material; do not require a specialist or new artifact for trivial work. Treat security properties, enforcement points and trust boundaries as behavior-preservation obligations; investigate changed reachability and avoid silently correcting unrelated vulnerabilities. Use bounded Security assessment only as authorized by the shared architecture; preserve source authority and evidence limits.
