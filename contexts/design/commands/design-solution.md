---
name: design-solution
description: "Design the next bounded technical slice from supported requirements and constraints. Use for architecture and interface decisions, not code or Git mutations."
---

# Design Solution

## Intent

Design the next bounded implementation slice from supported requirements, decisions, constraints, and repository evidence.

## Invocation

Select the Design Engineer and design-solution procedure. Authorizes technical analysis and a proposed design, not approval of business requirements or mutation of production/test code or Git state.

## Uses

* Agent: `contexts/design/agents/design-engineer.md`
* Skill: `contexts/design/skills/design-solution/SKILL.md`
* Rule: `contexts/design/rules/design.md`
* Output contract: `contracts/design-evidence.md`
* Output contract: `contracts/design-plan.md`
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/work-item.md`

## Inputs

* Authorized change objective and intended implementation slice.
* Applicable accepted requirements, scenarios and Change Boundary when present.
* Existing architecture, interface, project conventions and risk evidence.
* Decisions, unknowns, compatibility and operational constraints when known.

## Output

An evidence-backed design for the next slice, including affected boundaries and interface decisions, trade-offs as justified, recovery considerations, risks, traceable decisions, unresolved authority and explicit readiness. For intended implementation, present the durable Design Plan before any edit and report its exact version, digest, approval status and next action; plan-store writes require applicable local persistence authority.

## Boundary

No requirement semantic changes or silent approvals. No source/test code mutation, Git operations, deployments or invented acceptance results. Escalate material source ambiguity to Requirements and implementation work to a separately authorized capability.
