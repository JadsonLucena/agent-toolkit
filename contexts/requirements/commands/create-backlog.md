---
name: create-backlog
description: "Create traceable work items and slices from supported requirements or other work sources. Use for new backlog planning, not requirement invention."
---

# Create Backlog

## Intent

Create a structured, traceable backlog from sufficiently defined requirements and other explicit work sources.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command selects the Backlog Planner and the `build` mode of the backlog-planning skill. It does not authorize requirement changes, architecture selection, implementation, repository mutation, or external tracker mutation. Publication requires `/requirements/publish-backlog` or an equivalent separately authorized publication capability.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`

* Agent: `contexts/requirements/agents/backlog-planner.md`
* Skill: `contexts/requirements/skills/backlog-planning/SKILL.md`
* Mode: `build`
* Rule: `contexts/requirements/rules/backlog.md`
* Contract: `contracts/work-item.md`

## Inputs

* Requirement specifications and other explicit work sources, including an applicable planning projection under the Work Item Contract.
* Existing tracker hierarchy, item taxonomy, or backlog conventions when available.
* Intended planning horizon.
* Optional Change Boundary, use-case/journey context, examples, learning objectives, and critical guarantees when available.

## Output

Traceable work items with coherent intent, `change_boundary_ref` when applicable, acceptance evidence, supported priorities, dependency conditions, feasible ordering/parallel eligibility, risks, assumptions, blockers, readiness, and closure findings under the Work Item Contract, including applicable operational subtasks and lifecycle closure items.

When continuity is needed, return the planning projection through Backlog Planning under the Work Item Contract.

## Boundary

If decomposition would require inventing/changing source semantics or expanding/narrowing a Change Boundary, return the issue to requirements clarification or authorized scope decision rather than creating speculative scope.
