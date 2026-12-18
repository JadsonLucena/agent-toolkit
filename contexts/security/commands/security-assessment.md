---
name: security-assessment
description: "Assess a bounded design or existing software for security risks, model threats or investigate a suspected vulnerability read-only; not a code review gate, remediation or operations."
---

# Security Assessment

## Intent

Provide a scoped read-only security assessment, threat model or vulnerability investigation for a proposal or existing implementation.

## Invocation

Resolve the [model preference](../../../contracts/execution-preference.md) at a new root invocation, reusing a verified chat-session choice when applicable; a verified child handoff inherits it without re-prompting while valid. This preference does not authorize operations.

Select the Security Engineer and appropriate procedure by intent. Resolve the scope, available evidence and authorized read access; unknowns remain explicit. No mandatory Delivery Coordinator. A request for a Code Review uses the existing Review entry point instead; remediation needs separate authorized Implementation.

## Uses

* `contexts/security/agents/security-engineer.md`
* `contexts/security/skills/assess-security/SKILL.md`
* `contexts/security/skills/model-threats/SKILL.md`
* `contexts/security/skills/investigate-vulnerability/SKILL.md`
* `contexts/security/rules/security.md`
* `contracts/security-evidence.md`

## Inputs

Goal, target and source identity (proposal, requirements, architecture, repository or revision), relevant properties and constraints, known threats or suspected failure, accepted project policy and authorized read scope. Code is optional for design-stage assessment.

## Output

Source-bound advisory Security Evidence: coverage, relevant protected properties, threats or candidates, controls and alternatives, assumptions, counterevidence, risks, verification obligations and next owner. Distinguish assessed, no-material-concern, incomplete and blocked. No Review verdict, certification or approval.

## Boundary

Read-only; no edits, commits, push, PR, merge, release, deployment, active probes or operational changes. Do not claim tests or control enforcement not observed.
