# Security Evidence

## Purpose

Optional provider-neutral handoff for a bounded advisory security assessment, threat model or vulnerability investigation. Not a new mandatory artifact, approval record, security gate, or replacement for existing Requirements, Design, Testing, Review or Work Item evidence. When a Security assessment is performed, its returned evidence follows this contract; a consumer need not manufacture an assessment or artifact.

## Semantics

Preserve scope/goal, target identity/revision or proposal baseline (including material worktree state), applicable accepted source references, actual inspected evidence and consulted reference identities/sections, authorization/read bounds, execution mode (native/delegated, actual independence and verification), coverage and unexamined material surfaces. Use existing [artifact-reference semantics](artifact-reference.md). For broad assessment record applicable surfaces as assessed, partially-assessed, not-assessed or not-applicable, with source/scope and materiality/reason; distinguish unknown external enforcement from absent enforcement. Do not claim coverage, source consultation, execution or control enforcement not observed.

For each material observation preserve a stable local identifier, protected property/asset, supported requirement or hypothesis, actor/capability, trust boundary, triggering path and preconditions, exact source-based evidence and counterevidence, existing versus proposed controls, consequences, uncertainty, relevant alternatives, residual risk, intended verification versus attributable actual observations and responsible next owner. Record material refutations and unresolved conditions; do not force irrelevant fields or fabricate line numbers. A proposed threat/control is not a confirmed defect.

### Observation status and impact

| Status | Meaning |
| --- | --- |
| confirmed | Reachable violation supported by sufficient source evidence in the investigated scope; exploit execution is not required for unequivocal source proof |
| needs-validation | Source-grounded hypothesis with missing decisive preconditions, controls or evidence; state potential consequence and next verification |
| refuted | Counterevidence defeats the specific hypothesis at the current source/revision and conditions |
| observation | Relevant weakness or improvement without a demonstrated reachable violation |

Threat models record potential threats, control alternatives and assumptions without requiring vulnerability classification. For confirmed violations apply [shared impact calibration](../contexts/security/skills/investigate-vulnerability/references/impact-calibration.md) (critical/high/medium/low), likelihood, confidence and exposure-informed priority; prioritize validating high-potential-impact unresolved hypotheses without confirmed severity. No numeric score required. Optional CWE, ASVS version and ID or contextual CVSS only when grounded. Review owns its own classification, blocker dispositions and verdict.

### Overall assessment status

| Status | Decision |
| --- | --- |
| assessed | Agreed scope sufficiently examined to sustain conclusions; may include confirmed findings and explicitly non-material unknowns |
| no-material-concern | Sufficient coverage and rationale establish no material concern in the assessed scope, not absence of all risks |
| incomplete | Meaningful assessment but material unknown/coverage/evidence gaps can change a conclusion; preserve partial findings and conditions |
| blocked | Essential authority/access/capability prevents a meaningful assessment; identify responsible owner/condition |

Reconcile material findings and coverage before deciding; zero findings does not establish completeness. When meaningful work has occurred but material gaps remain, incomplete applies even if confirmed findings exist. A guidance helper or independent specialist being unavailable alone is not incompleteness if sufficient native evidence exists; disclose limitation and actual method. No status is a Review verdict.

## Compact output example (illustrative, not mandatory file or rigid table)

**Scope:** illustrative source-only assessment of the synthetic fixture at `evals/security-engineering/fixtures/source-assessment/src/`, Git source-tree identity `e25c21353af5e04e851a984e6436ad8acccd07f4`. Assumed accepted fixture policy: an authenticated principal may read only its own tenant's resources; route manifest represents the complete assessed authorization boundary. **Coverage:** object read routes and local identity/store assessed; external deployment policy not assessed, no claim about a deployed service. **Execution:** illustrative native source evidence, not an executed test, independent review or proof of host behavior.

| Observation | Source and counterevidence | Outcome and next owner |
| --- | --- | --- |
| SEC-001: tenant isolation; under the stated fixture policy, authenticated principal B can obtain tenant A's resource through the alternate export route | [routes.py:3–7](../evals/security-engineering/fixtures/source-assessment/src/routes.py#L3-L7) registers authenticated export; [service.py:5–6,20–24](../evals/security-engineering/fixtures/source-assessment/src/service.py#L20-L24) reads then returns without tenant guard; [store.py:2–3](../evals/security-engineering/fixtures/source-assessment/src/store.py#L2-L3) returns tenant A independent of requester. Counterevidence: `service.py:8–18` checks tenant in the other routes, not export. | confirmed/high, high confidence in the bounded source and stated preconditions; propose authorization at the resource access boundary; intended positive and cross-tenant negative tests, not executed; route to Design/Implementation/Testing through their authority. If an inaccessible guard could change this conclusion, mark needs-validation instead, without confirmed severity. |

Report general status from the actual coverage decision; include applicable preconditions, controls, alternatives, confidence, risk and references. Keep the same information in the user's/project's language. Reconcile the delivered result against actual candidate evidence (including delegated results and material refutations), coverage and source provenance. Use the Security Rule's [safe evidence inspection](../contexts/security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) and authorized output boundary; do not include secrets or real personal data. Chat by default; a file is not an implicit publication or source edit.

## Handoff and integrity

Preserve proposed, accepted, implemented, tested and independently verified distinctions. A material source or assumption change invalidates affected observations until reconciled. The consumer reads the applicable content, checks source authority/identity/scope and uses its own artifact reference, not a copy of the entire report or an automatic new obligation. Requirements owns accepted obligations; Design owns technical choices and intended verification; Testing owns actual tests; Review owns independent findings and verdict; Work Item owns planning/closure semantics. External prerequisites remain pending until attributable evidence exists. Risk acceptance belongs to authorized stakeholders. Minimize sensitive associations: no automatic attachment or tracker publication. No runtime enforcement, execution, gate or approval semantics implied.
