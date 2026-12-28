---
name: requirements-validation
description: "Validate existing requirements read-only for ambiguity, conflicts, traceability, and downstream readiness. Use for quality assessment, not authoring or changing requirements."
---

# Requirements Validation

## Purpose

Use as a read-only quality gate for requirements knowledge before a downstream decision. Evaluate whether the available knowledge is sufficiently correct, coherent, traceable, and verifiable for the intended next step at the selected rigor.

Do not judge quality by document count.

When examining proposed editorial restructuring of requirements, compare meaning, identifiers, traceability and known downstream consumers against the accepted baseline; a clearer representation is not authorization to change acceptance semantics. Structural debt found in code is an engineering observation, not automatically a requirements-quality defect: retain evidence and route authorized technical decisions to Design or planning without altering the validated specification.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Contract: `contracts/requirements.md`
* Optional observed-behavior evidence: `contracts/debugging-evidence.md`

A current debugging diagnosis may support an observed-versus-specified behavior comparison, but it does not establish stakeholder authority or independently validate a requirement. Keep the requirements finding taxonomy and readiness decision owned here; do not convert a technical `confirmed` diagnosis into an automatic specification defect.
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## Finding Taxonomy

Classify each material finding by what was discovered:

* `defect` — the specification contradicts supported evidence, its own semantics, or an applicable rule and an evidence-backed revision can be described without inventing stakeholder intent;
* `ambiguity` — multiple materially different interpretations remain plausible;
* `gap` — knowledge required for the intended downstream use is absent;
* `conflict` — supported sources, requirements, rules, or decisions disagree;
* `risk` — the knowledge remains usable but carries material uncertainty, dependency, feasibility concern, or consequence that must stay visible;
* `waste` — representation or process appears duplicative, unused, prematurely detailed, or disproportionate to the decision and risk.

Missing documentation is not automatically a `gap`; first determine whether the required knowledge is represented elsewhere.

## Finding Severity

Classify impact independently from finding type:

* `critical` — substantial risk of building the wrong thing, financial harm, security/privacy/compliance breach, data loss, or a fundamental contradiction;
* `high` — significant risk of major rework, divergent interpretation, unsuitable architecture, lost value, or inability to validate;
* `medium` — important improvement, but work may proceed with the issue visible;
* `low` — clarity or maintainability refinement;
* `info` — observation or future opportunity.

Severity is not a confidence score.

## Workflow Status

Classify the overall result independently from individual findings:

* `sufficient` — no material issue blocks the intended downstream use at the selected rigor;
* `needs-revision` — one or more evidence-backed revisions are required before the intended downstream use;
* `needs-clarification` — stakeholder or developer input is required;
* `blocked` — required evidence or validation capability is unavailable.

Report the downstream target separately as `readiness_for`.

## Workflow

```mermaid
flowchart TD
    Start --> Context["Next decision and rigor: tailoring.md"]
    Context --> Tailor["Validate tailoring: tailoring.md"]
    Tailor --> Frame["Strategic Framing and Change Boundary: requirements.md"]
    Frame --> Semantics["Requirement Quality and applicable semantics: requirements.md"]
    Semantics --> Temporal["Temporal Behavior and Formal Assurance when applicable"]
    Temporal --> UseCases["Functional Behavior, Use Cases, and Scenarios when Use Cases exist"]
    UseCases --> Consistency["Requirements Architecture and Traceability"]
    Consistency --> Reconcile["Requirement Change and Impact when prior semantics exist"]
    Reconcile --> Uncertainty["Ambiguity, Assumptions, Unknowns, and Options"]
    Uncertainty --> Classify["Classify findings; do not mutate the specification"]
    Classify --> Ready["Completion-State Semantics for the actual readiness_for target"]
```

The diagram is the procedure. Apply the named section of `contexts/requirements/rules/requirements.md` or `contexts/requirements/rules/tailoring.md`. Do not restate it.

For the `Quality Requirements` pass, check whether each **material** fit criterion has a supported verification approach, necessary evaluation conditions, and expected acceptance evidence as defined by the canonical rule. Where their absence affects `readiness_for`, report a `gap` or `needs-clarification` with its consequence; do not invent the missing method, demand an arbitrary testing tool, or block unrelated decisions.

For material durable requirements knowledge, apply the Requirements Rule's Durable Requirements Knowledge section. Preserve relevant authoritative source revisions, identities and dependencies, distinguish proposed and accepted semantics, and report documentary impact and unresolved conflicts through the existing requirements handoff. No repository or tracker mutation is inferred.

For work-item inputs, apply the Requirements Rule's Work Items and Knowledge Recovery section before judging source sufficiency. Use supported knowledge and target only material unresolved meaning within the existing scope and handoff.

When material Security Evidence exists, inspect applicable content and source revision; validate accepted invariant and verification traceability, not agreement with an unaccepted recommendation. Report missing semantic decisions using this validation workflow’s existing disposition, not a Security verdict.

## Output

Produce a concise validation report containing:

* selected or assessed rigor and rationale when material;
* overall `status` and `readiness_for`;
* applicable concerns evaluated;
* findings with type, severity, affected identifiers, evidence, impact, and remediation;
* cross-artifact contradictions, drift, duplication, orphan relationships, and material Change Boundary mismatches when present;
* for known semantic changes, baseline comparison, authorization state, confirmed/possible/unaffected/uninspectable dependent references, and the specific owner or evidence needed for reconciliation;
* missing **knowledge**, not merely missing documents;
* for material temporal properties: ambiguous event/clock/boundary semantics, model assumptions, and whether any formal finding is supported by executed tool evidence rather than prose alone;
* premature solution decisions and implicit assumptions when present;
* evidence-backed revision recommendations;
* unresolved questions/decisions and evidence needed to resolve them;
* prioritized actions, distinguishing blockers from improvements that can proceed incrementally.

## Boundary

Validation is read-only unless a separate command or explicit authorization permits modifying the specification or another artifact. Reconcile only from observed old/new semantics and known links; lack of an authoritative baseline or access to downstream consumers cannot be reported as a successful impact audit. A model-checker or FRET adapter is not a prerequisite: when absent, report formal analysis as not executed rather than calling a semantic review a proof. This skill may describe an evidence-backed revision but must not apply it silently.

## Stop Conditions

Stop only the affected validation decision and surface the issue when:

* a material ambiguity, gap, or conflict requires authority not available to the validator;
* required source evidence cannot be obtained or inspected;
* validation would require inventing expected semantics;
* the selected rigor cannot be justified and that uncertainty changes readiness;
* repeated validation cycles are not reducing the material findings;
* a downstream-readiness conclusion cannot be supported by evidence.
