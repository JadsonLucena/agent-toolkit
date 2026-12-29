---
name: security-assessment
description: "Assess a bounded design or existing software for security risks, model threats or investigate a suspected vulnerability read-only; not a code review gate, remediation or operations."
---

# Security Assessment

## Intent

Provide a scoped read-only security assessment, threat model or vulnerability investigation for a proposal or existing implementation.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Resolve target, scope, available evidence and authorized read access; unknowns remain explicit. With no arguments, use the unambiguous active authorized repository or proposal, declare a proportional assessment scope and begin safe reconnaissance; ask one focused question only for material ambiguity or missing authority.

Select the Security Engineer role (native or delegated as permitted) and procedure by intent; no mandatory Delivery Coordinator. Examples: `/security-assessment` (scoped assessment), `/security-assessment assess the whole repository` (broader source inventory), `/security-assessment model threats for this design`, `/security-assessment investigate this suspected authorization flaw`. Combine procedures only when useful; these are natural-language intents, not new commands or fixed flags.

A request for Code Review uses its existing entry point; remediation needs separate authorized Implementation. Full repository scope or a report does not authorize Cloudflare's full audit workflow, active probes, target execution, history fetches or external data transfer. Approved external audit references are guidance-only; if the user explicitly requests full external audit, distinguish it from native assessment and surface required separate authority/capability and remaining EngCraft bounds. Apply the Security Rule before reads and output.

## Uses

* `contexts/security/agents/security-engineer.md`
* Skill (by intent): `contexts/security/skills/assess-security/SKILL.md`
* Skill (conditional): `contexts/security/skills/model-threats/SKILL.md`
* Skill (conditional): `contexts/security/skills/investigate-vulnerability/SKILL.md`
* `contexts/security/rules/security.md`
* `contracts/security-evidence.md`

## Inputs

Goal, target and source identity (proposal, requirements, architecture, repository or revision), relevant properties and constraints, known threats or suspected failure, accepted project policy and authorized read scope. Code is optional for design-stage assessment.

## Output

Source-bound advisory Security Evidence: coverage, relevant protected properties, threats or candidates, controls and alternatives, assumptions, counterevidence, risks, verification obligations and next owner. Distinguish assessed, no-material-concern, incomplete and blocked under Security Evidence; reconcile coverage and all material results before delivery. Chat by default; file only under the Rule’s authorized safe-output boundary. Use the interaction/project language and preserve technical identifiers. No Review verdict, certification or approval.

## Boundary

Read-only target; no target execution or edits, commits, push, PR, merge, release, deployment, active probes or operational changes. A separately authorized sanitized report is not target-edit or publication permission. Do not claim tests or control enforcement not observed.
