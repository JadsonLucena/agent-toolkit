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

## Coverage Evidence

When measured coverage or an applicable unresolved coverage obligation is material, expose `coverage_evidence` in the same record. For each applicable scope include:

* `policy_source_ref` (project source or canonical internal policy) and `policy_state` (established, confirmed-absent, or unknown);
* `metric`, `scope`, `threshold` when resolved (established project threshold, or internal reference when `policy_state` is confirmed-absent; the latter is not a mandatory threshold under the [Testing Rule](../contexts/testing/rules/testing.md#code-coverage-policy)); `covered_count`, `eligible_count` and `observed_value` when actually measurable;
* `verification_ref` to the corresponding check/provenance and report, including revision, selection, configuration and material exclusions;
* `disposition` (satisfied, below-target, non-applicable, not-run, blocked, unverified or explicitly excepted), unresolved scope and applicable exception authority/reference. Preserve a below-target internal result as observed; when concluding below the reference, record why further improvement is not justified or feasible and the evidence of material behavioral protection; the disposition is not itself a blocker or an exception to project-required checks.

Do not fabricate counts, use a different scope's ratio, or represent an exception as a measurement. Preserve native report semantics; a zero or unavailable denominator is not a passing percentage. Reuse per-check identity and references rather than duplicating execution facts.

## Mutation Evidence

When relevant mutations were planned or assessed, expose `mutation_evidence` in the same record. Include mode (native or controlled), tool/version or procedure, `baseline_verification_ref`, target/selection, affected tests, limits and scope, counts by status, any native metric and any calculated detection ratio with its actual denominator and unresolved scope. Preserve `verification_ref` links to per-check provenance, not a copy of logs.

For material variants include or reference the accessible current observations: `mutant_id`, precise source/delta anchor, `property_ref` or supported source/scenario identity, expected regression, selected test/automation refs, observed status/result, `verification_ref`, counterevidence and `disposition` (including corrective rerun reference or authorized residual limitation). Distinguish killed, survived, no-coverage, equivalent, invalid, timeout, not-run, blocked and inconclusive; preserve justified exclusion and native tool status separately. Record unassessed properties or a justified non-applicable assessment; never imply an unrun or invalid variant proves effectiveness. Keep the accepted source and existing scenario identity.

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

For a material downstream handoff expose applicable existing names as
explicit fields (labeled Markdown, JSON or native record): `context_id`,
`subject`, `test_basis_ref`, `source_refs`, `verification_commands`,
`verification_environment`, `provenance`, and the Scenario Coverage names.
Include applicable `coverage_evidence` and `mutation_evidence` in this same consumer-ready handoff, with any material gap/limitation and accessible supporting verification references.
Free text supplements these fields. Preserve exact upstream `scenario_id`
and actual automation/evidence references; do not invent a Scenario Set or
work item.

Bind each executed command/procedure in `verification_commands` to its own
`provenance`, including actual inspected revision or workspace identity,
semantic scope, selected behaviors/modules/tests, configuration/environment,
actual attributable result, supporting reference, selection rationale and
uncovered scope when material, as required above for Git. Link
`verification_refs` to the corresponding execution evidence rather than
correlating lists by position or mapping test names to scenarios. Keep
planned, skipped, blocked and unrun checks distinct; retain plan linkage
when applicable.

Supply the material observations to Implementation, Review, Git or Delivery
in one result: the authorized consumer-relevant data or sufficient accessible
current reference. A reference alone is not proof of delivery or execution.
Do not require recovery or remapping of already-known facts, or copy logs.

Review independently investigates the frozen target, behavior and coverage;
Git consumes the same per-check observations and verifies candidate, scope,
material inputs and reuse eligibility under its own Rule. Direct entry uses
the same contract without the Coordinator. Identify stale, conflicting,
inaccessible or incomplete material results; refresh affected evidence or
block only the dependent operation. Preserve valid unaffected checks. No
verified no-change or unrun check is a passing test, and a missing Scenario Set
does not force one. Evidence grants neither verdict nor authority; preserve
independent verification and restricted-data boundaries.

## Portability

The contract defines semantic relationships rather than a required test framework, file layout, tag format, report format, or serialization.

Adapters may map `scenario_id` and `automation_refs` to Cucumber tags, test annotations, test-case-management identifiers, code symbols, CI reports, or other platform-specific mechanisms while preserving the canonical identity and relationships.

## Approved plan linkage

For work executed under a Design Plan, retain its stable ID, version/digest, relevant intention and verification-obligation references with observed test identity, scope, command and outcome. Do not claim planned verification as executed, or let the plan override accepted behavior. Record uncovered obligations or newly discovered risks explicitly.
