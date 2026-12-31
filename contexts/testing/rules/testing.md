---
description: "Apply when designing, writing, reviewing, or diagnosing automated tests; evaluate behavioral assertions, scenario traceability, determinism, and regression evidence."
alwaysApply: false
---

# Automated Testing Rules

## Core Principles

* Apply FIRST (Fast, Independent, Repeatable, Self-Validating, Timely) when appropriate, while keeping tests clear, focused, deterministic, and maintainable.
* Test intent through observable behavior and stable boundaries. Assertions must protect the relevant contract, rule, invariant, or outcome rather than reproduce implementation details.
* Keep each test focused on one behavior or scenario. Multiple assertions are acceptable when they validate facets of the same outcome.
* For side effects, assert relevant effects that must occur and must not occur.
* Prefer KISS and balance DRY with DAMP (Descriptive and Meaningful Phrases). Accept small duplication when it improves clarity.
* Keep relevant test data explicit and hide irrelevant defaults behind builders, factories, fixtures, or equivalent helpers.
* Use domain-relevant test data without real credentials, secrets, tokens, or PII.
* Test names must describe expected behavior, not implementation.
* Treat the test suite as executable behavioral specification and review evidence: a reviewer should be able to understand the principal path and material alternative, exceptional, boundary, and failure behavior from test names, setup, actions, and assertions without reverse-engineering implementation details. Tests remain verification artifacts and do not replace authoritative requirements, rules, contracts, or scenarios.
* Follow project conventions for language, naming, lint, formatting, and style. If none exist, prefer English.
* Add comments only for non-obvious business rules, formulas, magic values, or complex reasoning.
* Focus on behavior and risk coverage, not coverage percentage alone.

* For every verification round, including Round 1 and publication, select the **smallest necessary set of affected test cases** for that round's changed behavior, relevant dependencies and contract consumers under the scope policy in `contexts/git/rules/git.md`. Prefer project-native case-level selectors over running whole test files or suites; broaden to a test class, file, or broader scope only when the runner cannot select narrower cases or impact cannot be separated safely, and use a full-pipeline fallback only when impact remains unbounded or a closed invalidation trigger fires. Preserve repository-required full suites (such as CI) and distinguish selected test cases from broader or full-pipeline fallbacks in observed evidence, recording the selection rationale and unexecuted scope.

## Executable Specification File Naming

For new test files, discover the applicable project/module/test-level naming conventions, actual runner discovery configuration and CI commands. Preserve established conventions (`.test`, `.spec`, mixed scoped conventions, or framework-native names). When neither naming convention governs and both `.spec` and `.test` forms are supported by actual discovery, prefer `.spec` for the new file (e.g. `subscription.spec.ts`). If the preferred form is unsupported or its support cannot be established, use the supported project/framework-native convention; report any unverified discovery. Do not rename existing tests or alter discovery/configuration solely to impose this preference. Verify collection and execution of the new test with the applicable runner/CI command where available; report missing evidence rather than treating a filename as proof. Preserve behavior-oriented names, independent expected outcomes and scenario identity under the existing rules.

## Scenario Traceability

When a portable Scenario Set or equivalent stable scenario identities are supplied:

* preserve each upstream `scenario_id` exactly;
* map automated tests to the scenarios they verify instead of replacing semantic scenario identity with test-framework naming;
* keep Scenario, Example, and Automated Test as distinct concepts;
* allow one scenario to map to multiple tests and one test to cover multiple related scenarios when the relationship is explicit;
* identify scenarios with no automation, partial automation, blocked automation, or unexecuted verification when traceability is material;
* identify automated tests with no supported behavior source when the project requires behavioral traceability;
* record coverage and verification evidence through `contracts/test-evidence.md` rather than mutating the upstream Scenario Set;
* do not require scenario IDs to appear in test names or source code when project conventions or tooling provide a better traceability mechanism.

A Scenario Set is optional. When it does not exist, tests may trace directly to requirements, rules, defects, work items, contracts, or other supported behavior sources.

Before deriving tests from a work item, apply the shared [representation and retrieval principles](../../../ARCHITECTURE.md#minimal-living-documentation) to discover relevant authorized associated knowledge, including direct entry. When material behavioral knowledge is available in durable requirements, executable scenarios, models or contracts, resolve its authoritative revision and relevant dependencies before deriving tests. Reuse existing scenario identities, not duplicate specifications. Verify native contracts and modeled guards/transition semantics against observable behavior where applicable; syntax/rendering validity alone is not semantic verification. Record only observed results and unverified scope through the existing test evidence contract; contradictions return to the governing owner.

When applicable acceptance/completion condition identities are known, preserve their mappings to scenarios, relevant verification and actual results under the Test Evidence Contract, including unexecuted, failed, partial or blocked checks. A condition may require multiple observations at different levels or environments. Distinguish a test's observed result from a Review assessment of the entire condition, and return contradictions or missing meaning to the governing owner; Testing does not mark technical-conformance checklist entries.

## Test Levels

* Choose the lowest test level that provides sufficient confidence at a reasonable cost. Use the Testing Pyramid as a heuristic, not a mandatory distribution.
* Consider Unit, Component, Integration, Contract, System/E2E, and Acceptance tests when applicable.
* Acceptance describes intent and may be validated at any suitable level.

### Interactions across PRs

Where a material guarantee spans PRs, assess combined behavior against the shared contract on the exact candidate revisions. Choose a focused contract, migration or interaction test that can expose the mismatch even when each side passes alone. For example, verify that an event emitted by the new producer can be consumed exactly once during the planned version transition.

Record the candidate revisions, relevant configuration, scenario, environment, result and limitations through `contracts/test-evidence.md`. Reuse equivalent current evidence. If isolation, authority or inputs are insufficient, return the specific unverified obligation. A temporary combination does not establish a remote merge or replace the full checks for each publication.

## Test Structure and Design

* Use Arrange/Act/Assert for structural clarity and Given/When/Then for narrative workflows when it improves readability; follow project convention when present.
* Prefer a single Act/When phase; use multiple phases only for explicit workflows or state transitions.
* Explore and cover relevant edge cases, risks, invariants, boundaries, decisions, states, and input partitions.
* When material invariants span partitions, events, states or components, relate prerequisites and outcomes; select distinguishing combinations, orderings and failure paths using an applicable technique, rather than redundant Cartesian enumeration. Include negative effects that must not occur. Derive expected outcomes independently of implementation from accepted behavior and technical decisions; retain valid scenario identities. Preserve unresolved or conflicting combined expectations and route them to their owner instead of inventing an oracle. Apply these criteria in both direct TDD and specialized test authoring.
* Select a technique only when the risk needs it: equivalence partitioning, boundary value analysis, decision tables, state transition, use-case paths, path analysis, pairwise, or negative cases. Contract, security, concurrency, resilience, performance, property-based, fuzz, and mutation testing stay in Specialized Testing.
* Use cyclomatic complexity only as a signal for additional path analysis.
* For decisions, defaults, fallbacks, and transformations, assert observable consequences and relevant invariants. For each material property from the accepted source or applicable specialist knowledge, identify a concrete falsifying counterexample and independently derived oracle (required outcome and prohibited effects). Choose the smallest risk-representative cases capable of distinguishing correct behavior from that counterexample; include relevant failure/recovery, transformations or boundaries when they change the property. Select specialist knowledge by actual affected decisions, even without a prior specialist report; avoid universal scenario lists.
* **Acceptance test-driven development (ATDD):** for a material behavioral change, derive observable acceptance tests from the accepted behavior and applicable design obligations before implementation, using the lowest sufficient test level. Preserve the authoritative source/version and independent oracle; when feasible establish the expected acceptance RED within ordinary TDD, without requiring E2E, Gherkin, a new Scenario Set or a parallel lifecycle. A semantic change to an expected result requires the source owner's authority; never change an expectation to make incorrect behavior green. For test-only or behavior-preserving work, verify the accepted behavior or justified characterization, not an invented new requirement.
* Prefer parameterized tests when scenarios share behavior and differ mainly by input and expected outcome, provided readability is preserved.
* Periodically evolve scenarios, test data, assumptions, and techniques to avoid the Pesticide Paradox.

## Test Doubles and Dependencies

Use the smallest appropriate double:
* **Dummy**: required but irrelevant value
* **Stub**: predefined responses
* **Fake**: simplified working implementation
* **Spy**: records interactions for later verification
* **Mock**: verifies an expected interaction or protocol
* Prefer state or output verification when it provides equivalent confidence; verify interactions when the interaction itself is part of the contract.
* Keep unit tests isolated from uncontrolled external services, shared infrastructure, state and nondeterministic I/O. Controlled local resources (such as temporary files) may be appropriate when they are hermetic and necessary for the behavior under test.
* For unit tests, a Fake persistence abstraction (such as an In-Memory Repository) may be useful, but does not establish database-specific transaction, constraint, query or concurrency semantics.
* When persistence-specific behavior matters, use an integration test against an isolated instance of the production database engine.
* In integration tests, use real implementations for the components whose integration is under test; dependencies outside that boundary may use doubles, simulators, emulators, or test servers.
* Tests that mutate persistent or shared resources must define an isolation and cleanup strategy.
* Prefer existing or standard testing tools; introduce new heavy test infrastructure only when requested or already justified by the project.

## Determinism and Failure Behavior

* Control relevant nondeterminism: time, timezone, randomness, UUIDs, network, filesystem, environment, process state, and concurrency scheduling.
* Randomized, fuzz, and property-based tests must preserve the seed or minimized failing input.
* Properly await, join, or resolve asynchronous operations.
* Prefer explicit synchronization, fake clocks, bounded polling, or eventual assertions over arbitrary sleeps.
* Tests must not depend on execution order or shared mutable state unless that dependency is the behavior under test.
* When dependencies fail, verify the observable result: propagation, translation, fallback, retry, compensation, or controlled failure.
* For multi-step operations, test relevant partial failures and verify invariants, rollback, compensation, recovery, or explicitly allowed partial state.
* Test idempotency, retry, replay, and duplicate execution when repeated operations can alter state or produce side effects.
* Cover the same critical risk at multiple levels only when each level provides distinct confidence.

## Specialized Testing

Apply when relevant to system risk:

* **Contract testing**: verify consistent and predictable contracts across APIs, services, SDKs, events, abstractions, and interchangeable implementations. When substitutability applies, implementations must preserve observable semantics, not strengthen declared preconditions, weaken declared postconditions, or violate declared invariants.
* **Security testing**: authentication, authorization, injection, privilege boundaries, and sensitive-data handling.
* **Concurrency testing**: race conditions, synchronization, atomicity, ordering, constraints, and shared-state invariants.
* **Resilience and fault-injection testing**.
* **Performance, load, stress, and scalability testing**.
* **Property-based testing** for invariants and algebraic properties.
* **Fuzz testing** for malformed, unexpected, or adversarial inputs.
* **Mutation testing**: apply the [Differential Mutation Testing](#differential-mutation-testing) policy to assess whether tests detect meaningful behavioral changes.

For UI/component tests:

* Prefer user-observable behavior and interactions over internal component state.
* Prefer accessible queries when supported by the platform.
* Use snapshots as complementary evidence, not as a substitute for behavioral assertions.

Use quality metrics as diagnostic signals, not proof of correctness. Respect applicable project thresholds and the internal [Code Coverage Policy](#code-coverage-policy); no universal target for other metrics.

## Code Coverage Policy

For authorized implementation and test verification, discover the effective **existing applicable** project metric, scope, threshold, exclusions and checks from its accepted documentation/configuration/CI/commands; preserve them, including lower or higher thresholds. Resolve conflicting or unknown policy before claiming compliance. A dependency or missing report does not establish either a threshold or its absence.

* When absence of an applicable threshold is established, aim internally for **at least 60% line coverage of new or changed executable lines** (acceptable), not global coverage of legacy code. This is a risk-proportionate reference, not a blocking threshold. Prefer meaningful additional protection toward 75% (commendable) or 90% (exemplary) when feasible and justified by risk, cost and test value, using the [Google Testing Blog guidelines](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) as orientation, not a mandate. Preserve established project policy in its own scope; clarify material conflict or explicitly global-only policy instead of overriding it. Compute covered eligible lines / eligible lines against the actual diff and instrumentation, with integer counts and no rounding across a policy threshold or reference band. Branch/condition coverage is additional risk evidence when available unless the project defines that metric.
* Changes without added/modified executable production lines (docs, test-only, deletions) have no invented production-diff denominator. Verify affected behavior where material; record non-applicable or unverified scope accurately. Exclude non-executable lines and supported existing exclusions; reconcile renames, untracked authorized files and the actual cumulative candidate. Zero denominator is not a measured 100%. A file, module or global report is not diff coverage.
* When coverage is below the internal reference, investigate uncovered paths, strengthen meaningful tests where feasible and remeasure affected scope. If further improvement is impractical or would add no meaningful protection, record the actual below-target result, remaining scope, reason and evidence of material behavioral protection. Do not block completion or require an exception solely for missing an internal reference band. Missing/inaccessible/insufficient reporting, unsafe tooling, or unknown policy is unverified, not passing or proof the target is absent. All material verification obligations must still be satisfied or explicitly excepted by the user or verifiably delegated decision authority before completion; an exception is not measured coverage, a Review verdict, or a waiver of native checks or publication policy. Established project thresholds remain mandatory.
* Prefer the existing authorized runner and transient supported options. Do not change project thresholds, coverage exclusions, config, CI, hooks, dependencies or install tooling merely to impose or measure this internal reference. No new gate. Use the [conditional verification procedure](../skills/generate-tests/references/test-effectiveness.md#coverage-verification) and existing Test Evidence Contract.
* Code Coverage measures execution, not protection. Apply Goodhart's law: optimize for meaningful regression detection, not the metric. Independently sourced scenarios, meaningful assertions and protection of material behavior remain required even at high coverage. Do not add irrelevant tests, artificially exercise code without discriminating assertions, or manipulate exclusions or denominators solely to increase coverage.

## Differential Mutation Testing

* For a material new or changed behavioral guarantee (decision, boundary, authorization, transformation, state, recovery or side effect), plan and verify relevant discriminating mutations after a healthy original suite, selecting code changed and affected dependents by actual impact. Choose at least one plausible falsifying mutation for each critical property suited to mutation; document any unassessed property/limitation. For material regression fixes, reuse the observed defect witness and assess alternative failures when useful; for test-only changes target the protected behavior. For structural refactors assess preserved guarantees when residual risk warrants it. Do not impose campaigns on trivial/non-behavioral changes or use mutation instead of checking a missing requirement; use a suitable acceptance, contract, concurrency, property or fault-injection witness for guarantees that local mutations cannot express.
* Prefer authorized native tools; otherwise use safe isolated controlled mutations when feasible, never edit the real production tree for a mutation experiment or install tooling to manufacture results. Select relevant operators and cases by risk and bound the time/scope; reuse unaffected current evidence. The [test effectiveness reference](../skills/generate-tests/references/test-effectiveness.md#mutation-verification) owns the procedure.
* A mutation is detected only by observed discriminating behavior; compilation/setup errors, skips, timeouts and unrelated failures are not evidence of a behavioral kill. Distinguish valid survivors, uncovered, invalid, equivalent, indeterminate and unrun cases. Resolve a material surviving non-equivalent mutant with a source-backed test and original/variant checks, or return a residual limitation explicitly excepted by the user or verifiably delegated decision authority; equivalence requires concrete counterevidence. Neither aggregate coverage nor a high mutation score compensates for an unprotected critical guarantee. The obligation is meaningful evidence, not a fixed mutation score. No fabricated execution, expanded authority or unbounded campaign.

## Output Boundary and Protected Data Tests (Conditional)

When outward disclosure or transformation is affected, test permitted and forbidden **properties** for relevant roles, tenants, purposes and projection/expansion paths, not merely whether authentication succeeds. Check the actual serialized response and any reachable error, log, trace, event, cache or export path for sensitive-data leaks; include nested and default-serialization cases where risk warrants them. Use synthetic fixtures, not real personal data. Verify omitted versus intentionally masked values from the approved contract; a UI-only mask must not be mistaken for an API authorization control. Do not require a class named Presenter or a specific framework pattern.

## HTTP API Contract Tests (Conditional)

When the changed behavior concerns an HTTP API, select tests from applicable accepted contracts and risks: method safety/idempotency, status and Problem Details semantics, resource/object/property authorization, cache headers and response selection, conditional requests and lost updates, asynchronous transitions, retries/duplicate effects, compatibility and documented media types. Test actual wire-level semantics at an integration/contract boundary when framework behavior matters; do not assert that a header's presence proves the promised effect.

For approved `If-Match` concurrency contracts, check current, stale and weak validators plus competing writes at the authoritative storage boundary. Assert no lost update; a header or unit mock alone does not establish atomicity. Cache revalidation remains a separate concern.

For collection queries, challenge deterministic sorting under equal keys, correct filter/authorization scope **before** pagination, stable continuation semantics under insertion/deletion/update, token tampering or changed criteria, allowed field projection, expansion depth, empty/end pages and page-size limits. An in-memory test cannot establish production index cost, consistent snapshot isolation or access control at a real database boundary. Apply only tests justified by the selected contract and concrete risks; absence of HATEOAS, keyset or a particular JSON format is not itself a failed test.

## Relational Data and Migration Tests (Conditional)

For material relational or derived-data changes, derive verification from accepted data semantics and design decisions. Inspect and challenge applicable keys, dependencies, constraints and preservation of facts; use representative counterexamples for missing/spurious tuples, duplicate identities, nulls and concurrency. For migrations, cover relevant backfill, mixed-version reads/writes, partial failure, restart/recovery and historical facts; check integrated intermediate states, not just the final schema. For derived data, verify freshness, source-of-truth reconciliation, replay/order and rebuild where promised. Use an isolated instance of the production database engine when database semantics determine the result. A sample or mock does not prove a functional dependency, lossless decomposition, isolation or query cost; combine appropriate analysis with observed verification. Do not require a preferred normal form, migration or database test when unrelated to the change.

## Regression and Characterization

* When fixing a defect, add a regression test that fails before the fix and passes after it whenever practical; confirm the pre-fix failure is caused by the defect, not test setup, configuration, or unrelated errors.
* For legacy or externally constrained code that must be safely changed, consider characterization tests before refactoring.
* Characterization tests capture current observable behavior; they do not legitimize poor design.
* Document the purpose of a characterization test when it is not obvious.
* For behavior-preserving refactoring, establish an observable pre-change baseline and retest the affected contracts after each meaningful transformation. A characterization test may start green and is not evidence of a TDD RED; do not weaken existing assertions to construct an artificial failure.
* When risk warrants it, check preconditions, postconditions, domain invariants, public/API/event/schema compatibility, time/ordering, concurrency, failure behavior and external side effects beyond return values. Differential or shadow comparisons require controlled effects: never replay real payments, messages or other irreversible actions simply to compare implementations.
* Distinguish preserving an existing defect from an explicitly authorized fix. Tests documenting observed behavior do not establish business correctness; changes to accepted behavior require separately grounded regression evidence.

## Automated Code Transformation Tests

When relevant, consume the preservation and matching obligations in the canonical [Refactoring Rule](../../refactoring/rules/refactoring.md) and the supplied refactoring evidence. Testing owns verification quality, not production mutation or structural decisions.

* For material automated transformations, distinguish tests of the transformation mechanism (input fixtures and expected output or non-change) from characterization, contract and regression tests of the transformed product. A passing fixture does not prove product equivalence or discovery coverage.
* Derive transformation tests from actual matching/eligibility criteria and representative source patterns. Include positive, negative, boundary and ambiguous cases as relevant: same-name unrelated symbols, aliases, shadowing, type resolution, previously migrated input, parser or partial execution failure. Assert that ineligible or unresolved inputs are not silently changed and failures remain observable. Exercise applicable formatting/comment preservation, composition order and combined output; test repeat execution when idempotence or safe resumption is promised.
* Apply the existing TDD policy to a new testable transformation algorithm (its own supported input/output behavior can have a real RED). Do not manufacture RED for an otherwise behavior-preserving product refactor. Existing transformations need relevant compatibility and correctness evidence, not an invented test-first history. Reuse product baseline and affected regressions; when a guarantee cannot be verified, record the actual gap instead of substituting transformation tests.

## Testability Signals

Treat testability smells as diagnostic evidence, not universal production-design mandates:

* Construction, lifecycle ownership, or coupling may warrant review **when** they materially obstruct isolation, meaningful assertions, or controlled test setup. Recognize legitimate composition roots, aggregates, value objects, factories, builders, and framework constraints.
* Disproportionate test setup, pervasive mocking for a narrow behavior, or hidden side effects may indicate responsibility or dependency boundaries that deserve review.
* Inconsistent interfaces or complex control flow may increase testing cost or obscure expected behavior; assess observed consequences before suggesting a design change.

Test-only authorization permits reporting these signals, not refactoring production architecture. Legacy, externally constrained, framework-controlled, or compatibility-sensitive code may need characterization tests before any separately authorized redesign.

## Quality Guardrails

* Assertions must provide meaningful evidence that relevant expected behavior, observable effects, and invariants hold under the tested conditions; they do not prove universal correctness.
* Ground expected outcomes in accepted rules, contracts, justified examples or independent properties when available. Avoid circular oracles that calculate expected values with the same disputed implementation or self-confirming test doubles.
* Keep tests free of unrelated scenarios, complex test logic, over-mocking, brittle implementation assertions, hidden environmental dependencies, and irrelevant data.
* Use snapshots or golden files only when they provide meaningful behavioral value.
* Do not add tests that fail to reduce a meaningful, identifiable risk.
* Do not create abstractions solely to remove harmless duplication.
* Do not make verification pass by weakening meaningful assertions, removing relevant coverage, skipping tests, suppressing failures, or changing unrelated behavior. Address the root cause or report the blocker.


## Foundational Guidance

These rules synthesize established guidance on automated-test design, test-driven development, xUnit patterns, executable behavioral specification, and specification by example. Project risk, behavioral evidence, and local tooling remain authoritative for the appropriate test strategy.

Foundational references used to shape this rule include:

* Kent Beck (2002), *Test Driven Development: By Example*.
* Gerard Meszaros (2007), *xUnit Test Patterns: Refactoring Test Code*.
* Steve Freeman and Nat Pryce (2009), *Growing Object-Oriented Software, Guided by Tests*.
* Gojko Adzic (2011), *Specification by Example*.
* Mike Cohn (2009), *Succeeding with Agile: Software Development Using Scrum*.

These references inform test structure, feedback, maintainability, behavior orientation, and test-level heuristics; they do not make TDD, BDD, Gherkin, a specific test pyramid distribution, or a particular framework mandatory.

## Approved Test Mutation

Before creating or changing repository test artifacts, consume the approved durable `contracts/design-plan.md` and active intention, including pre-edit start evidence. Direct test-only work uses a proportional minimal plan under the shared read-only composition, contributing test strategy and candidate intentions. Request Design only for material technical decisions; no mandatory Coordinator intermediary. Missing approval or material drift stops edits. Read-only test analysis and running authorized checks do not require new plan approval. Testing owns test derivation and verification, not business semantics or approval.

## Cross-cutting security

Before any potentially sensitive read (including initial reconnaissance and direct Skill entry), apply the [canonical safe evidence inspection reference](../../security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) independently of material security impact. This is a read-safety precondition, not a requirement for a Security specialist or artifact.

Screen the affected decisions, including direct entry; when material, load and apply the [canonical Security Rule](../../security/rules/security.md). Derive adversarial and negative scenarios from supported protection properties and independent expected outcomes; include relevant boundaries, replay, concurrency and failure behavior. Execute only authorized isolated tests and retain actual Test Evidence.
