---
name: example-discovery
description: "Discover traceable scenarios, examples, counterexamples, and boundary cases for requirements or slices. Use before test automation to clarify expected behavior without requiring Gherkin."
---

# Example Discovery

## Purpose

Use when scenarios and concrete examples are needed to refine shared understanding of a requirement, rule, use case, or planned slice before test automation.

This skill supports Example Mapping, Specification by Example, and BDD-oriented behavioral discovery without requiring Gherkin, a BDD framework, or the Testing context.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/tailoring.md`
* Contract: `contracts/requirements.md`
* Optional handoff: `contracts/test-basis.md`

## Working State

Maintain, when relevant:

* source requirement, rule, use case, scenario, or slice;
* a Scenario Set with stable scenario identities;
* domain language and applicable business rules;
* scenario context, preconditions, trigger/action, and expected outcomes;
* concrete examples;
* counterexamples;
* boundary examples;
* open questions revealed by scenarios/examples;
* assumptions and unresolved conflicts;
* traceability to the source behavior.

## Scenario Identity

When scenarios are material:

* assign a stable `scenario_id` within the current scenario set;
* preserve an existing scenario identifier instead of generating a replacement;
* keep identifiers independent from Gherkin line numbers, test names, filenames, classes, methods, or test-framework identifiers;
* do not fabricate identifiers from an external tracker or requirements system;
* when an upstream artifact already owns scenario identity, reuse it exactly.

The identifier exists to preserve semantic traceability across representations, not to prescribe serialization.

Apply the Requirements Rule's Representation and Local Conventions guidance when selecting the output representation. A separate Gherkin `.feature` is optional; a textual scenario set or existing executable specification may suffice. Preserve scenario IDs and distinguish scenario definition from observed automation.

## Workflow

```mermaid
flowchart TD
    Inspect["Source behavior and open questions"] --> Reuse["Reuse a scenario that already represents the behavior"]
    Reuse --> Situations["Keep the scenario distinct from the examples that illustrate it"]
    Situations --> Semantics["Functional Behavior, Use Cases, and Scenarios in requirements.md"]
    Semantics --> Temporal["Temporal Behavior and Formal Assurance when applicable: event traces and boundary instants"]
    Temporal --> Examples["Domain language, counterexamples, and boundaries when they clarify the rule"]
    Examples --> Expose["Surface contradictions; do not invent an answer"]
    Expose --> Trace["Trace each scenario to its source"]
    Trace --> Handoff["Hand off contracts/test-basis.md when automation will follow"]
```

The diagram is the procedure. Apply `contexts/requirements/rules/requirements.md` and `contexts/requirements/rules/tailoring.md`. For temporal behaviors, compare supported event traces **before, at, and after** material boundaries; investigate in-flight actions, reordering, duplicates, and concurrency only when they affect the intended guarantee. Examples are illustrative evidence, not a formal proof or invented business policy. The handoff shape is `contracts/test-basis.md`.

## Output

Produce, when scenarios are material, a `contracts/test-basis.md`-compatible Scenario Set containing:

* stable scenario identities;
* source references;
* behavioral intent and useful dimensions;
* context/preconditions;
* trigger/action;
* expected outcomes;
* applicable rules/invariants;
* examples, counterexamples, and boundaries;
* assumptions, risks, and open questions.

The output may contribute to acceptance evidence or a test basis, but it does not itself authorize creating tests or implementation changes.

## Stop Conditions

Stop only the affected scenario/example decision and surface the issue when:

* scenarios reveal materially different plausible behaviors that require stakeholder authority;
* a threshold, rule, precondition, outcome, or guarantee needed to define the behavior is unsupported;
* examples would require inventing business semantics;
* an existing scenario identity conflicts with another artifact and the authoritative source cannot be determined;
* the source requirement, use case, or slice is too immature to describe coherently.
