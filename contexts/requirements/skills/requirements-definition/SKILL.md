---
name: requirements-definition
description: "Define traceable functional, quality, and temporal requirements from supported stakeholder evidence. Use after elicitation, not to validate existing specifications or plan backlog."
---

# Requirements Definition

## Purpose

Use to transform sufficiently understood needs and evidence into precise, verifiable, traceable requirements with rigor proportional to the context and without inventing missing stakeholder intent.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Skill (conditional): `contexts/requirements/skills/example-discovery/SKILL.md`
* Contract: `contracts/requirements.md`
* Optional handoff: `contracts/test-basis.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## State Model

```mermaid
stateDiagram-v2
    [*] --> InspectEvidence
    InspectEvidence --> ComparePriorSemantics
    ComparePriorSemantics --> DetermineApplicableSemantics
    DetermineApplicableSemantics --> AssessTemporalProperties
    AssessTemporalProperties --> DeriveRequirements
    DeriveRequirements --> DefineRequirements
    DefineRequirements --> VerifyDefinition

    state DefinitionResult <<choice>>
    VerifyDefinition --> DefinitionResult
    DefinitionResult --> Complete: quality and evidence sufficient for selected rigor
    DefinitionResult --> Revise: correctable definition issue
    DefinitionResult --> NeedClarification: material semantic ambiguity
    DefinitionResult --> Blocked: required evidence unavailable

    Revise --> DefineRequirements
    NeedClarification --> InspectEvidence: clarification received
    Complete --> [*]
    Blocked --> [*]
```

## Workflow

Follow the State Model.

ComparePriorSemantics applies **Requirement Change and Impact** when a previous authoritative specification is available: retain old/new meaning and governing scope decisions, and do not overwrite the baseline for a proposed change. Apply Requirement Quality and the applicable semantics sections in `contexts/requirements/rules/requirements.md`. When time, state, or event ordering can change expected behavior, AssessTemporalProperties applies **Temporal Behavior and Formal Assurance** in that same rule; surface missing boundaries instead of assuming them. Apply `contexts/requirements/rules/tailoring.md` when rigor is unset. When scenarios need dedicated exploration, use `contexts/requirements/skills/example-discovery/SKILL.md`. Do not restate those sources.

For material durable requirements knowledge, apply the Requirements Rule's Durable Requirements Knowledge section. Preserve relevant authoritative source revisions, identities and dependencies, distinguish proposed and accepted semantics, and report documentary impact and unresolved conflicts through the existing requirements handoff. No repository or tracker mutation is inferred.

For work-item inputs, apply the Requirements Rule's Work Items and Knowledge Recovery section before judging source sufficiency. Use supported knowledge and target only material unresolved meaning within the existing scope and handoff.

Before committing requirement meaning, use material current Security Evidence as input: identify accepted protection conditions separately from proposed controls, threats and unresolved entitlement/authority. Link the supported security source and verification conditions to the Requirements output; route unsupported semantics to the owner.

## Output

Produce a `contracts/requirements.md`-compatible specification containing the applicable strategic traceability, Change Boundary and supported boundary revisions when used, requirements, rules, constraints, acceptance/fit evidence, scenarios, assumptions, options, dependencies, conflicts, local representation convention when applicable, and unresolved questions. When a portable Scenario Set is useful for downstream behavioral verification, expose it through `contracts/test-basis.md` while preserving the same scenario identities.

Do not create fields merely to satisfy a schema when the corresponding knowledge is not relevant. When revisions are material, include the known baseline reference, proposed/authorized semantic changes and impacted references from `contracts/requirements.md`; unknown downstream effects remain explicit. Preserve optional temporal-property semantics and any genuinely executed formal-analysis evidence through `contracts/requirements.md`; a structured wording is not proof of verification.

## Stop Conditions

Stop the affected definition decision and surface the issue when:

* evidence supports multiple materially different requirement interpretations;
* a required threshold, actor, policy, boundary, security obligation, data semantic, or acceptance meaning is unsupported;
* source conflicts require stakeholder or developer authority to resolve;
* a material scope change cannot be reconciled with the current Change Boundary without additional authority;
* continuing would require converting a design preference into stakeholder intent;
* required evidence is unavailable and the affected requirement cannot be meaningfully defined without it.
