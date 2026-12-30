# Test Evidence Contract

## Purpose

Define vendor-neutral evidence that relates behavioral scenarios to automated tests and verification results without making the test implementation the authoritative source of business semantics.

This contract complements `contracts/test-basis.md`. The test basis describes what behavior should be verified; test evidence records how that behavior is covered and what verification actually occurred.

## Context Semantics

Test evidence should preserve, when known:

* `context_id` — the initiative or change context shared with upstream artifacts;
* `subject` — the behavior, change, component, defect, slice, or work item being verified;
* `test_basis_ref` — reference to the test basis or equivalent behavioral evidence used;
* `source_refs` — relevant requirement, rule, use-case, scenario, work-item, implementation, or decision references;
* `verification_commands` — commands or procedures actually executed;
* `verification_environment` — material environment or configuration facts when they affect the result;
* `provenance` — enough evidence to distinguish executed verification from assumptions or unverified claims, including the material inspected revision or workspace identity and attributable result for each relevant verification. Planned or unavailable commands remain separate from executed commands.

For each verification used at a Git boundary, preserve its actual semantic scope (affected scope of that round at the smallest necessary executable unit—individual test cases before classes, files, or suites—or a full-pipeline fallback after a closed invalidation trigger or unbounded impact), selected behavior/modules/test cases, applicable command and configuration/dependency/environment identity, observed result and supporting reference. Record selection rationale and uncovered scope for affected-scope checks. Reuse is governed by `contexts/git/rules/git.md`; a focused result or an aggregation of partial checks is not automatically sufficient verification of the final candidate.

## Scenario Coverage

When a Scenario Set exists, record coverage by preserving its stable scenario identity.

Each scenario coverage entry may include:

* `scenario_id` — the exact stable identifier from the Scenario Set;
* `automation_refs` — references to one or more automated test cases, test symbols, files, suites, or platform test identifiers;
* `automation_status` — `automated`, `partially-automated`, `not-automated`, or `blocked`;
* `verification_status` — `passed`, `failed`, `not-run`, or `blocked`;
* `verification_refs` — result, log, build, report, or execution references when available;
* `notes` — concise explanation for partial coverage, deliberate non-automation, or blockers.

One scenario may map to multiple tests, and one test may provide evidence for multiple related scenarios when the relationship is explicit.

When acceptance/completion conditions are applicable, associate supported stable condition/source identities and revisions with the existing scenario/test and execution evidence, including target revision/environment, observed result and unverified scope. Preserve many-to-many relationships where needed; no new test naming convention or mandatory Scenario Set. A test result is not a Review-owned satisfaction assessment or proof of a different environment or integrated revision.

## Coverage Findings

When traceability is material, identify:

* scenarios with no automation evidence;
* scenarios with only partial automation;
* automated tests whose intended behavior has no scenario or other supported source reference;
* stale automation references;
* conflicts between expected behavior and observed implementation/test behavior;
* verification that was skipped, blocked, or not executed.

An automated test without a Scenario Set reference is not automatically invalid. It may trace directly to another supported behavior source when no Scenario Set exists.

## Integrity

* Preserve scenario identifiers exactly; Testing must not silently replace upstream scenario identity with framework-specific names.
* Do not mark a scenario covered merely because a test file exists.
* Do not mark verification as passed unless relevant checks were actually executed successfully.
* Keep `automation_status` separate from `verification_status`: a scenario can be automated but not yet run, or automated with failing verification.
* Do not infer business correctness from code coverage percentage.
* Do not convert a test implementation detail into new business semantics.
* When a test exposes an ambiguity or contradiction in the Scenario Set, surface the conflict rather than rewriting the scenario to match the implementation.
* Missing automation may be acceptable when automation is not justified by risk or cost, but the disposition should remain explicit when traceability is required.

## Consumer-ready handoff

Use the existing field names when structured or presented as labeled fields:
`context_id`, `subject`, `test_basis_ref`, `source_refs`,
`verification_commands`, `verification_environment`, `provenance`, and the
Scenario Coverage names when applicable. Preserve the exact upstream
`scenario_id` values and actual automation and evidence references; do not
invent an ID when no Scenario Set or work item exists.

Bind each executed command/procedure in `verification_commands` to its own
`provenance`: actual inspected revision or workspace identity, semantic
scope and selected behaviors/modules/tests, applicable configuration and
environment, actual attributable result and supporting evidence reference,
selection rationale and uncovered scope when material. Link each applicable
`verification_refs` to the corresponding execution evidence rather than
requiring the recipient to correlate lists by position or map test names
back to scenario identities. Keep planned, skipped, blocked and unexecuted
checks separate from executed checks. Use existing artifact identities,
not a new universal receipt. Retain approved plan linkage when applicable.

Supply the directly usable material observations to Implementation, Review,
Git or Delivery in one result under this contract. Pass only the authorized
consumer-relevant projection or accessible current evidence reference;
a reference alone is not proof of delivery or execution. Retain source
revision, subject/target, outcome and limitations at the receiving decision.
Do not require search or semantic remapping to reconstruct data already
known by the producer; do not copy test logs or history to every consumer.

Review consumes the same observed verification and scenario relationships
as evidence, then independently investigates the frozen target, behavior
and required coverage under its own Rule. Git consumes those same per-check
observations, correlates actual candidate, required check scope and material
inputs under the Git Rule, and verifies reuse eligibility. Neither consumer
infers a pass or permission from a producer assertion. Direct entry
consumes the same contract without the Coordinator. A stale, conflicting,
inaccessible or incomplete material result must be identified, with only
affected evidence refreshed or the dependent operation blocked. Preserve
valid unaffected checks; never count a verified no-change or unrun check as
a passing test. A missing Scenario Set does not force a new one. Preserve
independent verification, applicable authority and restricted data boundaries.

## Portability

The contract defines semantic relationships rather than a required test framework, file layout, tag format, report format, or serialization.

Adapters may map `scenario_id` and `automation_refs` to Cucumber tags, test annotations, test-case-management identifiers, code symbols, CI reports, or other platform-specific mechanisms while preserving the canonical identity and relationships.

## Approved plan linkage

For work executed under a Design Plan, retain its stable ID, version/digest, relevant intention and verification-obligation references with observed test identity, scope, command and outcome. Do not claim planned verification as executed, or let the plan override accepted behavior. Record uncovered obligations or newly discovered risks explicitly.
