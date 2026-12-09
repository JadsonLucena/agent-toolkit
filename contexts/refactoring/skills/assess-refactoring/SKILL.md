---
name: assess-refactoring
description: "Assess structural improvement opportunities read-only using evidence, preservation boundaries and proportionate alternatives; not code review verdicts or code edits."
---

# Assess Refactoring

## Purpose

Identify a justified structural improvement or no-op and supply source-bound evidence to the responsible owner.

## Uses

* Rule: `contexts/refactoring/rules/refactoring.md`
* Output contract: `contracts/refactoring-evidence.md`

## Workflow

```mermaid
flowchart TD
    Scope["Resolve goal, read scope and source identity"] --> Inspect["Inspect actual structure, consumers and supported behavior"]
    Inspect --> Cost["Assess material structural cost and preservation obligations"]
    Cost --> Options["Compare proportionate alternatives, including no-op"]
    Options --> Result["Return evidence, unresolved decisions and next owner"]
```

Inspect actual change propagation, coupling, cohesion, information hiding, cognitive load, duplication of knowledge (not text alone), test friction, abstraction and legacy risk. Consider counterexamples and legitimate domain complexity; use [refactoring strategies](references/refactoring-strategies.md) only when useful. For material preservation questions consult the [preservation guide](../apply-refactoring/references/behavior-preservation.md) as knowledge, not execution. Compare automation opportunity using actual patterns and costs; do not assume a tool is installed. For each material candidate, associate the observed cost and supporting evidence, bounded scope, intended structural benefit, preservation obligations and expected verification; keep unrelated opportunities separate. A simple well-bounded opportunity may need only inline evidence. Route material architectural decisions to Design, unsupported business semantics to Requirements, and causal uncertainty about a failure to Debugging.

## Output

A concise assessed, no-op, incomplete or blocked result under the refactoring-evidence contract, with source identity, problem/evidence, preservation obligations, alternatives, risks and next owner. No approved design, plan, independent review verdict or execution is implied.

## Boundary

Read-only with respect to code, tests, Git, requirements and external systems. No automatic backlog publication or change authority.
