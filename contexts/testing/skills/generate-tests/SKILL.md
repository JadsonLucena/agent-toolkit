---
name: generate-tests
description: "Design, generate, or repair automated tests for specified behavior under test-edit authority. Use for test-only work, not for general production implementation or Review verdicts."
---

# Generate Automated Tests

## Purpose

Use when creating, extending, or modifying automated tests. Generate complete, maintainable tests while applying `contexts/testing/rules/testing.md`.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/testing.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/testing/rules/testing.md`
* Optional input contract: `contracts/test-basis.md`
* Optional technical input: `contracts/design-evidence.md`
* Optional diagnosis: `contracts/debugging-evidence.md`
* Input contract: `contracts/design-plan.md` for test mutation
* Output contract: `contracts/test-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Working State

The workflow progressively establishes and refines:

* Behavioral context, contract, scope, and boundaries.
* Optional portable Scenario Set with stable scenario identities.
* Optional requirement specification, acceptance/fit criteria, business examples, counterexamples, boundaries, failure model, or `contracts/test-basis.md` evidence when supplied.
* Material assumptions and unresolved uncertainty.
* Project testing tooling and conventions.
* Risks, examples, counterexamples, scenario partitions, failure assumptions, and relevant test techniques.
* Success criteria and test strategy.
* Generated or modified tests.
* Scenario-to-automation coverage mapping when stable scenario identities exist.
* Verification evidence and quality-gate outcomes.
* Blockers, uncovered scenarios, orphan tests when relevant, out-of-scope requirements, or unresolved failures.

## Workflow

```mermaid
flowchart TD
    START --> Understand["Scenario Traceability in testing.md"]
    Understand --> Infer["Test Levels, Test Structure and Design, and Specialized Testing in testing.md"]
    Infer --> DefineSuccess["lowest sufficient level and coverage plan"]
    DefineSuccess --> Review["Testability Signals in testing.md"]

    Review -->|No material issue| PlanGate{"Approved durable plan and active intention verified?"}
    PlanGate -->|Yes| Generate["Test Structure and Design and Test Doubles in testing.md"]
    PlanGate -->|No| Compose["Apply shared read-only execution-plan composition; present or report blocker"]
    Compose --> Stop["Stop pending approval or missing evidence"]
    Review -->|Material issue| DeveloperAlert

    DeveloperAlert -->|Can continue safely| PlanGate
    DeveloperAlert -->|Requires developer decision| Stop

    Generate --> Verify["Determinism and Failure Behavior, Regression and Characterization in testing.md"]

    Verify -->|Success criteria satisfied| Done
    Verify -->|Actionable in-scope failure| Diagnose["authorized test artifacts only"]
    Verify -->|Verification unavailable or blocked| Report
    Verify -->|Required fix out of scope| Report

    Diagnose -->|Test-artifact defect can be fixed| PlanGate
    Diagnose -->|Production or out-of-scope defect| Report
    Diagnose -->|Material blocker or unproductive attempts| Report

    Report --> Stop
```

The diagram is the procedure. Apply the section of `contexts/testing/rules/testing.md` named on each node. Do not restate it.

On direct Skill entry, verify explicit test-edit authorization before `PlanGate` or any file write; when edit permission is absent or unclear (including implicit Skill selection), return a read-only test analysis or proposal without mutating repository files. For a direct authorized test-only mutation without a current approved plan, contribute test strategy, obligations and candidate test intentions to the shared composition in the Design Plan Contract; no new technical Design is needed unless the change raises a material technical decision. Do not edit until explicit approval is verified. For the active intention, retrieve only the applicable quality planning, acceptance, invariants, affected consumers, risk and failure obligations from the approved Design Plan. Treat planned checks as obligations, never results. Select and derive negative, boundary, regression and interaction cases under the Testing Rule's **Test Structure and Design** criteria; apply its independent-oracle and scenario traceability requirements. Material conflicts or new intentions return to their owner before edits. Report plan version/digest, intention and actual test-evidence references.

At DefineSuccess, resolve the [Code Coverage Policy](../../rules/testing.md#code-coverage-policy) and [Differential Mutation Testing](../../rules/testing.md#differential-mutation-testing). At Verify, apply the [test effectiveness reference](references/test-effectiveness.md) for applicable material authorized standalone testing scope; reconcile obligations and Test Evidence before Done. A bounded authoring handoff during TDD returns the actual expected RED evidence to Implementation, not an integrated effectiveness result; the owning Implementation Check performs integrated verification.

For new test files, apply the Testing Rule's Executable Specification File Naming section before selecting their names; preserve applicable discovery and verify actual collection/execution where available.

When applicable, read current source-bound Security Evidence, translate approved properties and design verification obligations into allowed/denied, boundary, negative and relevant temporal/failure scenarios with independently supported expected outcomes. Use synthetic inputs and authorized isolated verification; retain actual Test Evidence, not the assessment’s predicted outcomes as test results.

During test design, apply the [Testing Rule’s property and counterexample derivation](../../rules/testing.md#test-structure-and-design) before selecting techniques. Carry the property, counterexample, independent oracle and prohibited effects into the test basis or evidence as applicable. Record material coverage gaps or justified exclusions; select Security knowledge when the affected decisions warrant it even without existing Security Evidence.

## Conditional technical evidence

Use accepted design decisions and their verification obligations when material; check their source baseline, readiness and applicability rather than treating a proposal as an oracle. For unexplained test failures distinguish the test artifact, environment and production behavior. Diagnose a simple local failure directly; when causal uncertainty requires more investigation, request an authorized bounded Debugging handoff or consume current `contracts/debugging-evidence.md`. Preserve counterevidence and limitations, report production defects to their owner, and never infer production-edit authority. An expected RED alone is not a reason to invoke Debugging.

For material documentary or modeled behavior, apply the Testing Rule's Scenario Traceability section. Consume the relevant accepted sources and approved verification obligations, and preserve observed results versus unexecuted checks in the existing evidence.

## Boundary

This skill may create or modify test artifacts. It may diagnose defects outside testing scope, but must not change production code or other non-test artifacts unless a separate explicit authorization grants that mutation.

## Output


* Start with a brief summary of the test strategy and material risks.
* If a **Developer Alert** is required, present it before the tests.
* Provide complete, copy-pasteable test code in standard Markdown code blocks.
* Report verification commands and outcomes, including failing, skipped, blocked, or unexecuted checks, regression evidence, measurable regressions, and material uncertainty; never imply successful validation when verification is incomplete.
* Apply the [Test Evidence consumer-ready handoff](../../../../contracts/test-evidence.md#consumer-ready-handoff) to supply the observed verification and its scope to downstream consumers, regardless of whether a Scenario Set exists.
* When scenario identities exist, include `contracts/test-evidence.md`-compatible coverage showing which scenarios are automated, partially automated, uncovered, blocked, passed, failed, or not run.
* Keep explanations concise; let test names and assertions describe the behavior.
