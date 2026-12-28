---
name: assess-security
description: "Assess security exposure and protection obligations proportionately using source evidence, conditional OWASP guidance and responsible-owner handoffs."
---

# Assess Security

## Purpose

Establish security-relevant properties and actionable gaps for an authorized scope before or after code exists.

Before any potentially sensitive read, including initial reconnaissance, apply the [Security Rule’s read-safety precondition](../../rules/security.md#evidence-protection-and-tool-authority), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* `contexts/security/rules/security.md`
* `contracts/security-evidence.md`
* Skill (conditional): `contexts/security/skills/model-threats/SKILL.md`
* Skill (conditional): `contexts/security/skills/investigate-vulnerability/SKILL.md`

## Workflow

State model: scoped → inventoried/screened → investigated or no-material-concern → reconciled → assessed, no-material-concern, incomplete or blocked. Re-enter an earlier state only when scope, evidence or hypotheses change.

* **Scope:** resolve the real target, goal, source identity/revision (including materially dirty worktree), accepted requirements and authorized read bounds. Apply the Rule's safe inspection boundary before sensitive reconnaissance. Code is optional for design.
* **Inventory and screen:** map material components, actors, entry points, consumers, trust boundaries, control/data flows and operations. In a broad repo assessment inventory surfaces independently of the initial suspects; select what applies, not an exhaustive universal checklist. Consider the categories below and establish coverage. A trivial/narrow scope may use a concise rationale rather than a formal ledger.
* **Investigate:** prioritize properties and credible exposure; select the [security knowledge index](references/security-knowledge.md) by actual risk, record actual consulted sources and missing evidence. Use model-threats for material changed assumptions and investigate-vulnerability for concrete hypotheses; neither is obligatory for trivial work. Trace across relevant components and consumers, compare controls, alternatives, counterevidence, residual risk and verification needs. For an inaccessible dependency, seek its authorized pinned contract/source if material; do not presume protection or absence. No target execution; route needed verification under the Rule.
* **Reconcile and stop:** compare the scoped inventory and all material candidate evidence (including delegated results) against the final report. Deduplicate only demonstrated common root causes; retain material refutations, unresolved conditions and owners. Challenge material high-impact or disputed claims against source again; a separate specialist is conditional on benefit, permission and actual capability; otherwise disclose native/self-verification. Reconfirm changed premises and distinguish unknown coverage from no-material-concern. Stop when agreed scope is sufficiently examined, or material evidence/access/budget bounds prevent further progress; do not repeat without a changed hypothesis or new evidence. Return partial or blocked evidence truthfully; do not widen authority.

### Conditional inventory for broad assessments

| Surface | Examples to screen |
| --- | --- |
| Entry points and consumers | HTTP/RPC, client endpoints, jobs, queues, webhooks, service-to-service calls and alternate paths |
| Identity and authorization | Sessions, service identities, resource/field/tenant boundaries, revocation |
| Data and integrity | Persistence, serializers, cache, exports, logging, business state and temporal/concurrent effects |
| Availability and cost | Resource limits, exceptional paths, retries, worker saturation, shared service recovery and paid downstream operations |
| Dependencies and delivery | Internal and external contracts, installed/locked versions and applicable advisories, source-visible CI/IaC/container permissions |
| Secrets and privacy | Safe inspection of relevant configuration and authorized local history; never implicitly fetch or transmit |
| Other applicable boundaries | Client/native/agent-tool surfaces, external controls, deployment assumptions |

Record each material surface as assessed, partially-assessed, not-assessed or not-applicable, with source/scope and material gap or rationale. Inventory is not proof of complete inspection; no arbitrary code-volume or scanner requirement. A missing external control, dependency or advisory is unknown until attributable evidence. Apply the Rule and Security Evidence decision criteria, not Review verdicts.

## Output

Use `contracts/security-evidence.md`. Preserve actual evidence, recommendations versus obligations, intended versus executed verification and limitations. An assessment is not compliance certification, risk acceptance, an independent review or proof of security.

## Boundary

Read-only assessment under the Security Rule; no target execution, target writes, live probes, operations or publication. Only separately authorized sanitized report delivery is permitted by the Rule.
