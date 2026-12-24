---
name: validate-requirements
description: "Assess an existing requirements specification read-only for quality, ambiguity, and readiness. Use before a downstream decision; do not edit requirements."
---

# Validate Requirements

## Intent

Evaluate requirement quality and readiness for the requested downstream use.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command selects the Requirements Specifier and validation workflow. It authorizes analysis and evidence-backed revision recommendations only; it does not authorize modifying the specification.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`

* Agent: `contexts/requirements/agents/requirements-specifier.md`
* Skill: `contexts/requirements/skills/requirements-validation/SKILL.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Contract: `contracts/requirements.md`

## Inputs

* Requirement specification.
* Supporting evidence and decisions.
* Intended readiness target.
* Change Boundary and supporting scope decisions when one governs the specification.

## Output

Rigor assessment when material, validation findings with type and severity, Change Boundary/scope-drift findings when applicable, cross-artifact consistency findings, missing knowledge, evidence-backed revision recommendations, unresolved questions, and a readiness state tied to an explicit downstream target.

## Boundary

Material ambiguity, gaps, or conflicts requiring stakeholder or developer authority must be surfaced rather than silently resolved. Applying a recommended revision requires separate explicit authorization.
