---
name: backlog-refinement
description: "Improve existing backlog items, slicing, dependencies, and readiness while preserving source requirements. Use for backlog refinement, not new requirements."
---

# Backlog Refinement

## Intent

Refine an existing backlog while preserving requirement semantics and traceability.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command selects the Backlog Planner and the `refine` mode of the backlog-planning skill. It authorizes planning refinement, not silent requirement change, unsupported scope expansion, or external tracker mutation. Publication requires `/requirements/publish-backlog` or an equivalent separately authorized publication capability.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`

* Agent: `contexts/requirements/agents/backlog-planner.md`
* Skill: `contexts/requirements/skills/backlog-planning/SKILL.md`
* Mode: `refine`
* Rule: `contexts/requirements/rules/backlog.md`
* Contract: `contracts/work-item.md`

## Inputs

* Existing backlog or planning projection under the Work Item Contract.
* Current requirements, Change Boundary/scope decisions, decisions, and source evidence.
* Existing tracker hierarchy, item taxonomy, or backlog conventions when available.
* Intended planning horizon.
* Optional use-case/journey context, examples, learning objectives, and critical guarantees when available.

## Output

Refined work items, supported priority provenance and dependency-feasible ordering/parallel eligibility, plus surfaced traceability, Change Boundary/scope-drift, dependency, ambiguity, closure, and readiness findings under the Work Item Contract, including applicable operational subtasks and lifecycle closure items.

When continuity is needed, return the planning projection through Backlog Planning under the Work Item Contract.

## Boundary

A material semantic scope change or Change Boundary revision is a requirements concern and must not be hidden or approved as backlog refinement.
