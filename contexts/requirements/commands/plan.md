---
name: plan
description: "Route only the needed Requirements discovery, specification, validation, and backlog steps. Use for an end-to-end planning handoff, not technical design or implementation."
---

# Plan

## Intent

Specify and plan a feature, defect, correction, migration, regulatory change, operational improvement, or other bounded change using only the Requirements work needed for a validated planning handoff.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This is an optional composite Requirements entry point. It conditionally routes the existing elicitation, definition, read-only validation, and backlog-planning capabilities according to the evidence already available.

Invocation does not authorize architecture selection, implementation, automated-test generation, repository mutation, or Git operations.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Agent: `contexts/requirements/agents/requirements-elicitor.md`
* Agent: `contexts/requirements/agents/requirements-specifier.md`
* Agent: `contexts/requirements/agents/backlog-planner.md`
* Skill: `contexts/requirements/skills/requirements-elicitation/SKILL.md`
* Skill: `contexts/requirements/skills/requirements-definition/SKILL.md`
* Skill: `contexts/requirements/skills/requirements-validation/SKILL.md`
* Skill: `contexts/requirements/skills/backlog-planning/SKILL.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`

## Inputs

* The requested change or problem context.
* Available stakeholder, product, domain, project, or existing-system evidence.
* Existing elicitation or requirement artifacts when present.
* Existing backlog or planning projection under the Work Item Contract when resuming/refining rather than starting anew.
* Intended planning horizon or next material decision when known.
* Existing Change Boundary, scope decisions, or applicable local requirements representation when present.
* Optional known security, privacy, compliance, migration, financial, or assurance constraints.

### Routing

The diagram selects existing capabilities. Each specialist keeps its own procedure. This command does not reimplement it.

```mermaid
flowchart TD
    Inspect["Identify the next necessary transition"] --> Entry{"What is still necessary?"}
    Entry -->|reconciled planning target already reached| Done[Return supported result]
    Entry -->|intent, scope, or Change Boundary missing| Elicitation
    Entry -->|formal semantics still missing| Definition
    Entry -->|not validated for planning| Validation
    Entry -->|requirements sufficient; backlog work still needed| Plan{"Backlog exists?"}
    Entry -->|authority or evidence missing| Stop["Stop the affected path"]
    Elicitation --> Recheck
    Definition --> Recheck
    Validation -->|needs-clarification| Elicitation
    Validation -->|needs-revision| Definition
    Validation -->|sufficient| Recheck
    Plan -->|no| Build
    Plan -->|yes| Refine
    Build --> Recheck
    Refine --> Recheck
    Recheck["Only the next necessary transition"] -->|authority or evidence missing| Stop
    Recheck -->|intended planning target reached| Done
    Recheck -->|another decision remains| Inspect
```

For resumed planning, route only after reconciling the existing projection's material source evidence and readiness target under the Work Item Contract's Planning continuity section. Batch size follows `contexts/requirements/rules/tailoring.md`. Preserve identifiers, provenance, Change Boundary, lifecycle claims, and any known baseline/semantic-change/impact evidence across handoffs, including material artifact references and access gaps under the Requirements Contract for Backlog Planning. Do not treat a proposed requirement revision as an accepted baseline or mark unknown downstream consumers current. Do not repair a specification under validation authority. A material Change Boundary change needs an explicit scope decision.

## Output

Return the smallest useful set of verified existing or newly produced outputs for the requested target, which may include:

* elicitation evidence conforming to `contracts/requirements.md`;
* requirement specification and read-only validation findings;
* explicit lifecycle/readiness state for the intended downstream target;
* `contracts/work-item.md`-compatible backlog items or refinements;
* unresolved questions, assumptions, options, conflicts, blockers, and recommended next evidence.

When continuity is needed, reuse the reconciled projection if sufficient; use the existing Backlog Planning skill to produce or refine it only when necessary under the Work Item Contract. Do not infer durable retention or downstream authority.

Do not manufacture empty intermediate artifacts merely to demonstrate that every stage was visited.

## Boundary

This command routes existing Requirements capabilities at invocation level; it does not redefine their semantics or take ownership of agent-level orchestration.

It must not:

* invent stakeholder intent to keep the pipeline moving;
* bypass a material validation finding;
* silently change requirement semantics or the Change Boundary during planning;
* select architecture or implementation;
* generate or repair production code;
* create automated tests;
* mutate a repository or perform Git operations.

A downstream mutation requires its own explicit command or separate authorization. External tracker publication is not implied by this command; use `/requirements/publish-backlog` or an equivalent publication capability, which must reconcile the aggregate Change Boundary and obtain preview-bound approval before mutation.
