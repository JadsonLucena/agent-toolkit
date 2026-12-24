---
name: design
description: "Design the next bounded technical slice from supported requirements and constraints. Use for architecture and interface decisions, not code or Git mutations."
---

# Design

## Intent

Design the next bounded implementation slice from supported requirements, decisions, constraints, and repository evidence.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Select the Design Engineer and design-solution procedure. Authorizes technical analysis and a proposed design, not approval of business requirements or mutation of production/test code or Git state.

## Uses

* Agent: `contexts/design/agents/design-engineer.md`
* Skill: `contexts/design/skills/design-solution/SKILL.md`
* Rule: `contexts/design/rules/design.md`
* Output contract: `contracts/design-evidence.md`
* Applicable handoff contract: `contracts/design-plan.md` when execution planning is explicitly requested
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/work-item.md`

## Inputs

* Authorized change objective and intended implementation slice.
* Applicable accepted requirements, scenarios and Change Boundary when present.
* Existing architecture, interface, project conventions and risk evidence.
* Decisions, unknowns, compatibility and operational constraints when known.

## Output

An evaluated Solution Design for the next slice, including material architectural/detail decisions, relevant static/dynamic views, quality mechanisms, traceability, trade-offs, recovery, evidence, residual uncertainty, long-lived documentation impact and technical readiness. Standalone design requires no execution approval. If execution planning is explicitly requested, hand off to the shared Design Plan composition; return the durable plan identity/version/digest and approval state separately. Plan-store writes require applicable local persistence authority; implementation still requires approved plan and operation authority.

## Boundary

No requirement semantic changes or silent approvals. No source/test code mutation, Git operations, deployments or invented acceptance results. Escalate material source ambiguity to Requirements and implementation work to a separately authorized capability.
