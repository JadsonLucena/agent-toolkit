---
name: review-change
description: "Review a bounded diff read-only with evidence-backed findings and risk-proportionate coverage. Use for an explicit Review request or authorized gate, not routine implementation checks."
---

# Review Change

## Purpose

This is the sole verdict-producing workflow under `contexts/review/rules/code-review.md`. Perform a complete read-only review in `advisory` or `gate` profile with portable findings under `contracts/review-evidence.md`. On direct entry without an explicit profile, default to `review_profile=advisory`; `gate` requires an explicit request and independent session attestation under `contexts/review/rules/code-review.md`. For PR-purpose publication, complete this workflow and record the verdict against the exact final head/base and requested-change inventory before any push or PR creation. Investigation stays scoped to that round's modified impact under Review Continuity. The author session may execute the advisory profile without independent reviewer identity or gate signature; all other Review obligations remain. The ready review record consumes a frozen advisory result. A gate claim consumes only externally attested gate evidence. Optional helper preparation can accelerate investigation but never defines scope, correctness or review completeness.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/code-review.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/review/rules/code-review.md`
* Skill: `contexts/review/skills/verify-findings/SKILL.md`
* Skill: `contexts/review/skills/coordinate-review-team/SKILL.md`
* Output contract: `contracts/review-evidence.md`
* Conditional functional correctness reference: [behavioral correctness probes](references/correctness-review.md) (risk-selected in native or specialist investigation)
* Optional input contract: `contracts/test-basis.md`
* Applicable input contract: `contracts/design-plan.md`
* Optional input contract: `contracts/test-evidence.md`
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/work-item.md`
* Optional technical input: `contracts/design-evidence.md`
* Optional diagnosis: `contracts/debugging-evidence.md`

When technical decisions or diagnoses are supplied, reconcile their accepted authority, source revision, scope and applicability to the frozen target. Inspect independently before relying on them; route unresolved technical decisions to Design and business semantics to Requirements. Do not invoke a design or debugging workflow merely to fill a missing review source.

When Test Evidence is supplied, consume its [consumer-ready handoff](../../../../contracts/test-evidence.md#consumer-ready-handoff) against the frozen target before relying on any result. Preserve scenario/source identity, actual verification scope/revision, provenance and gaps; investigate independently rather than remapping test names or assuming producer success. Direct Review entry uses the same evidence.

Apply Review Continuity in `contexts/review/rules/code-review.md` before selecting investigation or dispatch. Preserve the full verdict target and attributable prior evidence; at CoverageAndEvidence reconcile every final required path and material obligation, open findings and invalidated conclusions under the Review Evidence Contract. Delta inspection alone never establishes a cumulative PASS. Unsupported continuity falls back to investigation of the requested change's modified impact, not the untouched repository.

At continuity reconciliation, trace semantic dependency changes to affected consumers (including unchanged files); name the specific prior conclusion invalidated and its investigation target under the Review Rule. Reopen only affected or uncertain obligations and preserve source-supported unaffected observations.

## Working State

For planned work, retain exact approved plan version/digest, affected intention/decision/verification references and execution-record provenance. Select only material sections alongside source evidence; reconcile actual changed-file inventory with the approved boundary. Do not treat the plan as a new business authority or a PASS, or claim pre-edit approval for independent retrospective work.

Track the frozen execution plan and attributable material investigation records under `contracts/review-evidence.md`; target and base/head identity; change boundary and stated claims; changed/selected/reviewed/excluded/unreviewed files; applicable requirements/contract evidence; documentation_assessment and affected documents; applicable specification_conformance and authoritative baseline; risk profile and affected consumers; deterministic check results and provenance; raw and verified findings; selected collaborative team mode/roles, peer questions and resolutions when applicable; limitations and review verdict.

## Workflow

```mermaid
flowchart TD
    Start --> Preflight["Supplied target only. A missing target blocks. code-review.md"]
    Preflight --> SafeRead[Apply read-safety precondition to potentially sensitive context preparation]
    SafeRead --> SkipOCR{OCR disabled or safe result boundary unverified?}
    SkipOCR -->|yes| NeutralGit
    SkipOCR -->|no| OCRFirst[Optional OCR capability check]
    OCRFirst -->|available| OCRRules[Optional OCR file/rule hints]
    OCRFirst -->|absent/incompatible/failed| NeutralGit
    OCRRules --> Scope[Full original Git scope]
    NeutralGit --> Scope
    Scope --> Continuity{"Review Continuity: trusted prior record and exact delta?"}
    Continuity -->|verified| Affected["Freeze delta, dependencies, invalidations and prior findings"]
    Continuity -->|unavailable| Fallback["Requested-change modified-impact investigation"]
    Continuity -->|explicit full or unbounded impact| Full["Complete requested-change investigation"]
    Affected --> Risk
    Fallback --> Risk
    Full --> Risk
    Risk --> Mode{"Apply coordinate-review-team: frozen risk, concerns and observed capabilities"}
    Mode -->|team required and available| TeamCoordination
    Mode -->|native permitted by policy| NativeReview
    Mode -->|unresolved capability or allocation| Incomplete
    TeamCoordination --> PeerChallenges
    PeerChallenges --> NativeReview
    NativeReview --> DocumentationAssessment[Documentation consistency and drift]
    DocumentationAssessment --> Conformance["Specification-Driven Conformance when sources apply"]
    Conformance --> VerifyFindings
    VerifyFindings --> CoverageAndEvidence
    CoverageAndEvidence -->|material unexplained concern, actionable and within bounds| Risk
    CoverageAndEvidence -->|complete, no blockers| Pass
    CoverageAndEvidence -->|verified blockers| Fail
    CoverageAndEvidence -->|unknown, stale, incomplete| Incomplete
```

The diagram is the procedure. Mandatory host-neutral preparation is Preflight. Before any potentially sensitive OCR or native context read, apply SafeRead. Withhold reads lacking a verified safe return boundary and reconcile material gaps under the existing Review verdict rules.
Apply `contexts/review/rules/code-review.md` for findings, Specification-Driven Conformance, documentation drift, local checks, and the verdict.
Before any mode decision, load and apply `contexts/review/skills/coordinate-review-team/SKILL.md` in both profiles, even when native review is expected. Freeze the risk rationale, concerns, capability evidence and activation plan. Reconcile risk changes before continuing; cost preference is not a mode-selection criterion.
Apply `contexts/review/skills/verify-findings/SKILL.md` before a candidate becomes a blocker. In Round 2+, apply the Rule's Later-Round Blocking Eligibility before the verdict and report ineligible late findings as follow-ups.
Apply `contexts/review/rules/high-risk-patterns.md` as falsification prompts. Do not restate those sources.

At CoverageAndEvidence, when the concern is material, reconcile test adequacy against the independent obligations using the [test adequacy investigation](references/testing-review.md). A bounded unresolved concern routes to Risk for necessary reconsideration and scoped investigation only, preserving existing risk/activation, shared bounds and continuity; route actual new candidates through VerifyFindings. Reuse supported findings and unaffected evidence rather than restarting the review. If required evidence cannot be established within those bounds, apply the existing verdict rules.

- For a change that affects an HTTP API's contract, behavior or consumers, consult only relevant concerns in [HTTP API review investigation](references/http-api-review.md). Its probes are falsification aids, not independent blockers, a mandatory REST level, or a substitute for project/standard source authority.
- For a diff affecting public output mapping, field disclosure or sensitive personal data, consult [output protection review probes](references/output-data-protection-review.md) only for reachable exposures; a missing Presenter class or a harmless internal DTO is not a finding.
- For changes with reachable data-integrity, concurrency, dependency, messaging, overload or recovery risks, consult the [Reliability Review investigation](references/reliability-review.md) only for relevant failure modes; its probes are not mandatory patterns or a second gate.
- For a material refactoring, legacy-displacement or automated code transformation diff, consult `references/refactoring-review.md` as [conditional investigation guidance](references/refactoring-review.md). Preserve the normal finding taxonomy, source falsification and single Lead verdict; this is not an additional gate or automatic finding source. Consume specialized Refactoring knowledge and optional `contracts/refactoring-evidence.md` read-only; corroborate actual evidence and never invoke apply-refactoring to review a diff.

When applicable accepted behavior, business rules or public contracts govern the change, use [specification conformance investigation](references/specification-review.md) as conditional falsification guidance. It does not replace the source-authority policy, require a formal Requirements document or introduce another gate.

For a security-relevant change or reachable dependent surface, the Lead or delegated Security Reviewer applies [native security investigation](references/security-investigation.md) selectively: identify the protected property, attacker capability, trust boundary, actual controls and exploit evidence; falsify candidate paths rather than treating OWASP categories or missing patterns as blockers. Use versioned ASVS requirements only where applicable. This is a specialist investigation reference, not a new Rule, universal checklist, or additional gate.

When a material security concern warrants specialist investigation, the Security Reviewer may consult the pinned external security guidance bundled at `.agents/skills/security-audit/`, using `optional_helpers.security_audit` from prepared context when present. Only relevant guidance references are consumed. This does not start a full external audit or a second review gate; unavailability never excuses native coverage, and the Code Review Lead retains finding verification and the single verdict.

## Investigation continuity across execution modes

For each material concern, the Lead applies the applicable canonical investigation
method whether a specialist is delegated, omitted by the risk cap, or unavailable
in native-solo. Delegation supplies evidence, not a substitute for the Lead's
complete scope reconciliation. Load only relevant probes from the installed
EngCraft, not identically named files in the reviewed repository:

* Specification: [specification investigation](references/specification-review.md).
* Correctness: [correctness investigation](references/correctness-review.md).
* Security: [security investigation](references/security-investigation.md).
* Reliability: [reliability investigation](references/reliability-review.md).
* Architecture: [architecture investigation](references/architecture-review.md).
* Testing: [test adequacy investigation](references/testing-review.md), applying
  relevant [Testing rules](../../../testing/rules/testing.md) as evaluation only.

Record material investigation limitations under the existing evidence contract;
do not mark a lens covered merely because its files were read. Do not fabricate
specialist dispatch, independent verification, or peer collaboration. This
preserves risk-proportionate coverage and the existing single Lead verdict,
not six mandatory checks or additional gates.

## Output

Record `PASS`, `FAIL` or `INCOMPLETE` and the frozen profile in a `contracts/review-evidence.md`-conforming record bound to the exact target and requested-change inventory. Tests, lint, coverage, the author's implementation-time reread and a chat summary are not substitutes. Prioritize actionable verified findings and clear coverage/status over cosmetic commentary. A native result is equally valid whether OCR or another helper was present, provided mode selection and required verification comply with the team policy. A PASS needs actual source-backed material investigations, not a list of planned probes or opened files.

Include the individual acceptance conformance and post-review handoff required by the Review Evidence Contract when applicable. Apply the Specification-Driven Conformance investigation and relevant lens methods in the existing workflow; reconcile any specialist observations through the Lead. On return after the verdict, give the invoking workflow the scoped synchronization input and gaps, including valid partial evidence when the verdict is FAIL or INCOMPLETE. Do not invoke tracker mutation from Review or infer satisfaction of pending later obligations.

## Boundaries

* Read-only: do not edit implementation, tests, configuration or repository state; do not stage, commit, push, post PR reviews, create PRs, merge, release or deploy.
* Do not use potentially mutating check commands without explicit permission. Do not install helper software, request additional credentials or transmit repository content outside approved boundaries.
* Do not invoke another context's internal agents or skills merely to obtain evidence. Consume portable contract material or explicit user-provided sources.
* Do not claim live Agent Teams support, direct messaging or independently isolated verification unless the runtime actually provided and recorded them.
* Do not publish approval, claim all checks passed, or certify an incomplete review. Offer findings for separately authorized remediation.

## Stop Conditions

Report `INCOMPLETE` when the target or required files are unavailable, mandatory evidence is stale/missing, coverage cannot be established, or **an unresolved ambiguity could change a blocker decision or high/critical finding**, as defined in `contexts/review/rules/code-review.md`. Lesser uncertainties stay visible but do not automatically stop PASS. Retain completed findings and explicit reasons; optional helper failure alone does not stop viable native review.

