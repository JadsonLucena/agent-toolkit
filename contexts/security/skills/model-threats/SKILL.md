---
name: model-threats
description: "Model material threats, trust boundaries, business abuse and proposed controls for a design or implementation; produce traceable verification obligations, not approval."
---

# Model Threats

## Purpose

Answer what is being protected, what can go wrong, what might mitigate it and how the proposed protection can be checked.

Before any potentially sensitive read, including initial reconnaissance, apply the [Security Rule’s read-safety precondition](../../rules/security.md#evidence-protection-and-tool-authority), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* `contexts/security/rules/security.md`
* `contracts/security-evidence.md`

## Workflow

State model: scope → model → hypothesize threats → compare controls → derive verification → reconcile gaps.

Describe supported assets, actors, privileges, entry points, service identities, data/control flows, dependencies and trust boundaries. Before code exists, use proposal evidence and mark unresolved architecture rather than inventing it. Select DFD, STRIDE, abuse/misuse cases, attack trees or LINDDUN only when useful; use [OWASP Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) and the [security knowledge index](../assess-security/references/security-knowledge.md). Consider legitimate-action abuse, replay, revocation, key rotation, concurrency, partial failures, consumer-side authority, resource exhaustion and changed trust assumptions. Apply the Security Rule’s safe-inspection boundary before any sensitive evidence read. For each material threat connect the property, adversary capability/precondition, path, existing or proposed control, alternative/trade-off, counterevidence, residual risk and intended verification. Check composition and failure paths, not just isolated mechanisms. Do not infer obligations, entitlements or compliance levels. Reassess on material scope or assumption changes; formal diagrams are conditional.

## Output

Source-linked threat/control/verification relationships and material unknowns under `contracts/security-evidence.md`. Requirements owns accepted semantics; Design owns control selection and technical decisions; stakeholders own risk acceptance; Testing and Review own their actual evidence.

## Boundary

Read-only modeling under the Security Rule; no target execution, approval, implementation, active probes or operational action.
