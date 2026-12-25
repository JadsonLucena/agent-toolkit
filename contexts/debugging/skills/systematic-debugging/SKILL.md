---
name: systematic-debugging
description: "Diagnose an observed software failure with bounded evidence, differential investigation and falsifiable causal hypotheses. Use for diagnosis, not code repairs or requirement decisions."
---

# Systematic Debugging

## Purpose

Investigate a specified technical failure and provide source-backed causal evidence for a separate authorized owner to decide the next action.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/debugging.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/debugging/rules/debugging.md`
* Output contract: `contracts/debugging-evidence.md`
* Optional source contracts: `contracts/requirements.md`, `contracts/test-basis.md`, `contracts/test-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Working State

Keep a small investigation state: observed/expected behavior, source authority, inspected revision and environment, safety constraints, relevant events, reproduction status, hypotheses, counterevidence, executed checks, missing information and next owner.

## Workflow

```mermaid
flowchart TD
    Scope["1. Characterize observed deviation, expectation source and authority"] --> Evidence["2. Inspect bounded evidence and reproduction feasibility"]
    Evidence --> Locate["3. Localize divergence and compare working/failing paths"]
    Locate --> Hypothesis["4. Predict observables from falsifiable causal hypotheses"]
    Hypothesis --> Safe{"Authorized, contained experiment available?"}
    Safe -->|Yes| Test["Run minimal discriminating check; record actual evidence"]
    Safe -->|No| Conclusion["5. Assess causal support and uncertainty"]
    Test --> Evaluate{"Information gain sufficient?"}
    Evaluate -->|Yes| Conclusion
    Evaluate -->|No, new viable check| Locate
    Evaluate -->|No progress/unsafe| Conclusion
    Conclusion --> Handoff["6. Return evidence, diagnosis status and responsible next owner"]
```

The diagram governs the loop. Apply `contexts/debugging/rules/debugging.md` for safety, causal claims and scope, and `contracts/debugging-evidence.md` for handoff semantics.

* **Characterize:** check whether expected behavior is authoritative or merely reported, what actually failed, its operational impact and inspected source/environment identity. Unresolved product semantics go back to Requirements rather than being inferred from code.
* **Inspect:** read full relevant errors, bounded logs/traces, recent code/configuration changes, tests and existing telemetry. Prefer controlled reproduction, but retain `not-reproduced` or `not-attempted` without declaring the incident nonexistent.
* **Localize:** compare successful and failing paths, locate the earliest supported divergence and trace incorrect values backward across meaningful component boundaries. A symptom's location is not automatically the defect's source.
* **Hypothesize:** document candidate causes, the predicted observation that could refute each material hypothesis, and competing explanations. Consider simultaneous contributors as well as competing explanations; distinguish independently supported mechanisms from conjectured interactions. Select the smallest authorized, safe observation with material discriminating value relative to its cost and risk. Reuse an inspected observation across hypotheses only where its source, execution identity and applicability support each relation; record remaining ambiguity. Do not stack speculative patches.
* **Experiment:** distinguish passive inspection, isolated test and potentially mutating operation. Without actual scoped permission, record an unexecuted proposal; do not edit source, write tests or deploy instrumentation. Reconsider the method when repeated attempts yield no new information.
* **Conclude and hand off:** emit `confirmed`, `probable`, `inconclusive` or `blocked` with inspected evidence and counterevidence. Assign Implementation, Requirements, Design, Testing, Review or Delivery/operations as next owner according to responsibility; no new authorization is conferred.

Before diagnostic reads apply the Security Rule’s safe evidence inspection when logs, traces, configuration or other sources may be sensitive. If applicable, reconcile the observed causal path with current Security Evidence; send supported symptoms/counterevidence to Security without presuming exploitability or widening diagnostic authority.

## Conditional Techniques

Load only the relevant reference when its trigger is material; these are supplemental investigative procedures, not mandatory sub-skills or new artifact owners:

* [Differential investigation](references/differential-investigation.md) — working/failing comparisons and safe regression isolation.
* [Causal tracing](references/causal-tracing.md) — backward data/event tracing through service boundaries.
* [Async and concurrency](references/async-and-concurrency.md) — races, retry, ordering, flaky tests and condition-based waiting.

The default native evidence-first process remains sufficient when none applies.

## Output

A concise `contracts/debugging-evidence.md`-compatible diagnosis: revision/scope, observations, tested hypotheses, causal assessment, limits, required next evidence and next responsible owner. Trivial cases may remain inline; no persistent artifact is mandatory.

## Boundary

Read-only by default; no code, tests, requirements, Git or infrastructure mutation, side-effecting probe, third-party installation, Review verdict or independent implementation readiness. A host must enforce actual tool permissions; Markdown is not a sandbox.

## Stop Conditions

Stop the affected line when a material expectation is undecided, source/evidence stale or missing, experiment unsafe or unauthorized, or further attempts produce no information. Preserve independently supported findings and mark the actual outcome `blocked` or `inconclusive`.
