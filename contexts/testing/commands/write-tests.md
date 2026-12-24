---
name: write-tests
description: "Design and write automated tests for a specified behavior or risk within test-edit scope. Use for test generation, not unrelated production implementation."
---

# Write Tests

## Intent

Create, extend, or modify automated tests for an explicitly identified behavior, change, risk, defect, or implementation scope.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command selects the Test Engineer and test-generation workflow. It authorizes testing work only; Requirements-derived evidence is optional and does not create a dependency on Requirements agents or skills.

## Uses

* Agent: `contexts/testing/agents/test-engineer.md`
* Skill: `contexts/testing/skills/generate-tests/SKILL.md`
* Rule: `contexts/testing/rules/testing.md`
* Optional input contract: `contracts/test-basis.md`
* Output contract: `contracts/test-evidence.md`

## Inputs

* Target behavior, change, component, defect, or work item.
* Relevant project and repository context.
* Optional requirement specification, acceptance/fit criteria, rules, portable Scenario Set, examples, counterexamples, boundaries, failure model, or test basis.
* Verification constraints and established testing conventions.

## Output

Production-ready tests, test strategy, traceability to supported behavior, and `contracts/test-evidence.md`-compatible scenario coverage when stable scenario identities exist, plus regression/verification evidence, material gaps, blockers, and unresolved ambiguity.

Before any test-artifact edit, apply the approved-plan gate under `contracts/design-plan.md`; direct test-only work may use a minimal plan composed under the shared read-only procedure without artificial technical design or a mandatory Coordinator. Analysis or running existing tests remains read-only with respect to implementation.

## Boundary

Do not invent expected behavior when evidence supports multiple materially different interpretations. Preserve supplied scenario identities; this command may map them to tests but must not redefine their business semantics. This command does not authorize unrelated production refactoring or Git mutation.
