---
name: refine-backlog
description: "Improve existing backlog items, slicing, dependencies, and readiness while preserving source requirements. Use for backlog refinement, not new requirements."
---

# Refine Backlog

## Intent

Refine an existing backlog while preserving requirement semantics and traceability.

## Invocation

This command selects the Backlog Planner and the `refine` mode of the backlog-planning skill. It authorizes planning refinement, not silent requirement change, unsupported scope expansion, or external tracker mutation. Publication requires `/requirements/publish-backlog` or an equivalent separately authorized publication capability.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`

* Agent: `contexts/requirements/agents/backlog-planner.md`
* Skill: `contexts/requirements/skills/backlog-planning/SKILL.md`
* Mode: `refine`
* Rule: `contexts/requirements/rules/backlog.md`
* Contract: `contracts/work-item.md`

## Inputs

* Existing backlog.
* Current requirements, Change Boundary/scope decisions, decisions, and source evidence.
* Existing tracker hierarchy, item taxonomy, or backlog conventions when available.
* Intended planning horizon.
* Optional use-case/journey context, examples, learning objectives, and critical guarantees when available.

## Output

Refined work items plus surfaced traceability, Change Boundary/scope-drift, dependency, ambiguity, closure, and readiness findings.

## Boundary

A material semantic scope change or Change Boundary revision is a requirements concern and must not be hidden or approved as backlog refinement.
