---
name: assess-security
description: "Assess security exposure and protection obligations proportionately using source evidence, conditional OWASP guidance and responsible-owner handoffs."
---

# Assess Security

## Purpose

Establish security-relevant properties and actionable gaps for an authorized scope before or after code exists.

## Uses

* `contexts/security/rules/security.md`
* `contracts/security-evidence.md`
* `contexts/security/skills/model-threats/SKILL.md`
* `contexts/security/skills/investigate-vulnerability/SKILL.md`

## Workflow

State model: scoped → screened → investigated or no-material-concern → reconciled → assessed, incomplete or blocked.

Resolve the actual target, authoritative requirements, available sources and read bounds. Screen assets, principals, trust boundaries, sensitive flows, business integrity, dependencies and tool authority. If no plausible material exposure exists, return a scoped no-material-concern with rationale rather than inventing a task. Select the [security knowledge index](references/security-knowledge.md) by actual exposure. Consult only relevant approved sources; distinguish unavailable guidance from missing evidence. Use model-threats for material changed assumptions and investigate-vulnerability for a concrete suspected path; neither is obligatory for trivial work. Compare existing controls, alternatives, counterevidence, residual risks and verification needs. Record actual sources and missing conditions; route decisions and external prerequisites to their owners. Reconcile scope, evidence freshness and material unknowns before returning.

## Output

Use `contracts/security-evidence.md`. Preserve actual evidence, recommendations versus obligations, intended versus executed verification and limitations. An assessment is not compliance certification, risk acceptance, an independent review or proof of security.

## Boundary

Read-only; no unauthorized execution, writes, external probes, operations or publication.
