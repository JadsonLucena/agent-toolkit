---
name: coordinate-review-team
description: "Select Code Review specialists by risk before investigation. R2/R3 require isolated subagents when available; use team-relayed unless direct peer exchange is observed. Native fallback requires justified capability limits."
---

# Coordinate Review Team

## Purpose

Own the **Code Review Lead**'s risk-proportionate orchestration. Apply the Team Activation table before choosing a mode in either profile.
Use `team-relayed` when the table requires isolated subagents and they are
available; promote to `team-live` only on **observed runtime** direct peer
exchange. R0 and R1 without a distinct concern use native review. Otherwise
`native-solo` requires established unavailability of isolated subagents.
Unknown capability, cost preference or absent peer messaging is not unavailability. Never use consensus
or helper output to manufacture one `PASS`. This is an internal Lead orchestration procedure within `review-change`, not a standalone entry point that can invent an unfrozen target or emit a valid verdict outside `review-change`'s complete diff, conformance, and verification workflow.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/code-review.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

## Uses

* Rule: `contexts/review/rules/code-review.md`
* Skill: `contexts/review/skills/verify-findings/SKILL.md`
* Output contract: `contracts/review-evidence.md`
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/test-basis.md`
* Optional input contract: `contracts/test-evidence.md`

## Parent Handoff Preflight

Before choosing a mode or starting investigation or Task dispatch, require a
verified, active `review-change` parent handoff from the owning Lead workflow.
Reconcile the actual invocation/authority provenance with the current execution
and review identity, repository, frozen base/head (or workspace fingerprint),
requested-change scope and review profile. The parent supplies the frozen target
and read-only boundary after Scope/Continuity and Risk; this helper owns the
subsequent team allocation, not the creation of another Review. A model choice,
caller-supplied target or matching IDs alone do not verify an active parent.
If the parent is missing, stale, mismatched, closed or unverified, stop before
mode selection, investigation or dispatch. Return a blocked/`INCOMPLETE`
handoff status to the invoker, not a standalone Review verdict. Do not synthesize
a root or parent authority.

## Working State

Before any spawn, freeze `review_id`, repository identity, resolved base/head
SHA (or a read-only workspace fingerprint), complete Git changed-file inventory,
cumulative `risk_profile` R0–R3, `round_risk_profile`, `round_concerns`,
separable concerns, selected/omitted specialist roles,
and applicable acceptance/risk questions. Record the source-backed risk rationale,
actual host capability evidence and activation plan before investigation.
Reconcile new material risk against the same target before continuing; activate
newly required lenses and verification, retaining still-valid evidence. Never lower
risk merely to avoid delegation. Stop if required capability remains unresolved. Every specialist **including the
verifier** must receive the same identity and read-only boundary.

For a workspace review, hash HEAD, index, tracked changes and untracked file
content and recheck at the end. A moving target makes evidence `INCOMPLETE`.

## Review Profile

Review team sizing and transport remain independent of the declared review
profile. Follow `contexts/review/rules/code-review.md` for advisory vs gate
independence, requirement authority, finding calibration and stop conditions;
this skill alone owns team-sizing and relay policy.

## Team Activation

Use one isolated subagent per distinct concern, with the actual corresponding
`contexts/review/agents/{role}.md` as its role prompt. Lead is NOT a lens.

| Risk | First-pass specialist N | Finding verifier |
| --- | --- | --- |
| R0 | 0 (native lead) | not required |
| R1 | 0, or 1 with a distinct concern | only if that one identifies a blocker |
| R2 | 2–4, one per separable concern | if there is a material finding |
| R3 | 3–5 relevant roles | **always** an isolated verifier when subagents exist |

**Never** dispatch one all-purpose specialist at R2/R3 because peer messaging
is unavailable; **never** dispatch all seven by default. At most the six
investigation roles plus one `finding-verifier`. R2 with fewer than two
distinct concerns needs scope/risk reconsideration. **R3 with only one or two
genuine concerns is valid:** activate those lenses, record the below-ideal N
and keep the source-inspecting isolated verifier. Never invent concerns.

Round 1 sizes first-pass specialists by the cumulative identity. Round 2+ first-pass specialists follow `round_risk_profile` and `round_concerns`. Do not size later-round first-pass dispatch by cumulative risk. The cumulative R3 PASS still requires the isolated verifier when subagents exist, with Round 2+ inspection scoped to open blocker anchors, the delta, and invalidated paths. If a still-reachable cumulative concern is missing from the round team, activate that lens before PASS. Judge this by the specialists actually dispatched: repeating a concern in `round_concerns` does not cover it when a lower `round_risk_profile` left its specialist out. A ranked cap omission at equal risk needs no activation. When isolated tasks exist, activation means dispatching that specialist; Lead investigation alone is not activation. Without isolated tasks, Lead investigation covers the concern.

Concern mapping:

* accepted business rule / requirement / acceptance scenario / contract / OpenAPI / event semantics / source-backed temporal guarantee → `specification-reviewer`
* correctness / behavior / regression → `correctness-reviewer`
* security / auth / PII / injection → `security-reviewer`
* reliability / consistency / locks / idempotency / partial failure / messaging / overload / dependency availability / recovery → `reliability-reviewer`
* testing / scenario adequacy → `testing-reviewer`
* architecture / domain or module boundaries / structural decisions / quality-attribute trade-offs → `architecture-reviewer`

If the number of genuine concerns exceeds the profile's specialist cap,
require a Lead-supplied evidence-based **rank and rationale per concern**.
The list order alone is not a risk ranking; omit the lower-priority lenses
with their rank/reason recorded in `n_justification`. Do not fabricate
distinct concerns or automatic severity scores. The Lead still establishes
complete coverage of the full changed-file set and affected dependents under
Review Continuity in `contexts/review/rules/code-review.md`; specialists receive
both the full verdict identity and current required investigation scope.

Record each omission and why it was not relevant. R3 with a runtime that has
no isolated verifier may use the lead's documented native falsification pass,
but must label it `native-second-pass` (never independent agent verification).
If the implementation author is the lead, switching roles does not establish
independence. Advisory self-review remains valid with the same risk-based
activation and verification obligations. Only a `gate` PASS additionally
requires a genuinely independent lead/session and external attestation.

## Mode Selection — Strict Precedence

```mermaid
flowchart TD
    Start --> Activation{"Team Activation table requires delegation?"}
    Activation -->|no| Solo["native-solo"]
    Activation -->|yes| Subagents{"Isolated subagents available?"}
    Subagents -->|unknown| Block["Resolve capability or report INCOMPLETE"]
    Subagents -->|no, evidenced| Solo
    Subagents -->|yes| Relayed["team-relayed"]
    Relayed --> Live{"Audit observes direct peer-to-peer question/challenge and response?"}
    Live -->|yes| TeamLive["team-live"]
    Live -->|no| Stay["Retain team-relayed"]
```

`team-live` requires observed delivery. A capability flag, shared memory, ordinary parallel Task calls, or an in-process queue does not qualify. Where sibling tasks do not communicate, resuming the existing subagent stays lead-mediated and remains `team-relayed`. If resuming is unsupported, create a new isolated Task with the narrow question and the original immutable target. Do not invent a prior conversation. No platform-specific API is canonical.

## Dispatch and Result Contract

Use `contexts/review/templates/specialist-dispatch.md` for neutral first-pass
assignments and `contracts/review-specialist-evidence.md` for specialist and
verifier outputs. Supply frozen facts, **not the Lead's hypotheses**, to
first-pass investigators. Every reply must be self-contained with a verified
target, inspected files, source-backed findings, actual runtime task identity,
and requests for other lenses. Never reference an unseen previous message.

## Collaboration Protocol

All messages are bounded, read-only, evidence-linked and anchored to the
same snapshot:

* `review_id`, `target_head_sha` (or workspace fingerprint), `message_id`,
  `thread_id`, `sender_role`, `recipient_role`, `kind`, `subject`,
  `evidence_refs`, `requested_action`, `response_to`, `status`.
* Kinds: `observation`, `question`, `challenge`, `response`,
  `escalation`, `resolution`.
* Evidence must identify file:line or bounded source, expected versus observed
  behavior, and provenance; never forward whole transcripts, irrelevant
  context or secrets.

Retain optional `material_observations` from any lens under the Specialist
Evidence Contract, bound to its role, Task and frozen target. Respect each
specialist's initial priority order, then reassess relevance across lenses:
an initially secondary observation may become critical through an interaction.
Consume the most consequential evidence first when a real constraint applies;
retrieve deferred material evidence only through an available authorized
mechanism, retaining unresolved transfer gaps under the existing verdict policy.
Do not discard material observations because of their initial rank or low
confidence. Preserve limitations and independently inspect material claims;
a missing optional array does not establish that no relevant observations exist.

When material obligations span concerns, relate source-backed observations
(including positive observations and assessed obligations with no candidate)
from the same frozen target. Investigate whether their interaction introduces
a reachable defect or invalidates an assumed guarantee. Reuse only applicable
evidence; an individually clean result or agreement does not establish global
adequacy. Route new material questions or candidate findings through this
protocol and required source verification before the sole Lead verdict. In
native mode apply the same investigation without inventing peer exchanges.
Do not enumerate every pair of lenses, spawn outside the activation policy,
or supply the Lead's hypotheses to first-pass investigators.

A material question/challenge/escalation opens a thread, the recipient replies
with inspected evidence and the original requester resolves it. Merely
responded threads are not resolved. Failed Task, missing replies, stale target
or material disagreement remain open and prevent a clean verdict.

## Workflow

```mermaid
flowchart TD
    Handoff{"Verified active review-change parent and frozen target?"}
    Handoff -->|no| Blocked["Return blocked / INCOMPLETE handoff status; no standalone verdict"]
    Handoff -->|yes| Freeze["Reconcile the frozen snapshot before any spawn"]
    Freeze --> Mode["Mode Selection and the Team Activation table"]
    Mode -->|team required and available| First["One simultaneous Task batch; specialists do not issue one PASS"]
    Mode -->|native permitted| Native["Lead performs native investigation and required second pass"]
    Mode -->|unresolved| Incomplete["INCOMPLETE: missing mandatory preflight or allocation"]
    Native --> Reconcile
    First --> Relay["Collaboration Protocol"]
    Relay --> Reconcile["Every original changed file, material observation and raw candidate"]
    Reconcile --> Interaction{"Material gap or new candidate?"}
    Interaction -->|Actionable and within bounds| Targeted["Bounded source investigation; preserve provenance"]
    Targeted --> Reconcile
    Interaction -->|None or unresolved limitation recorded| Verifier["Verify current inventory as required by Team Activation"]
    Verifier --> Final["Lead reconciles dispositions and actual verification coverage"]
    Final -->|New evidence warrants bounded investigation| Reconcile
    Final -->|Sufficient or material blocker/limit| ReturnEvidence["Return evidence to review-change; the outer Lead alone issues one PASS, FAIL, or INCOMPLETE"]
```

The diagram is the procedure. Team size and relay policy stay in Team Activation, Mode Selection, and Collaboration Protocol above. Preserve independent first-pass neutrality. Reconcile risk/concerns before further dispatch; a changed risk requires the existing frozen-plan reconciliation, not ad hoc extra roles. Register all late candidates with discovery provenance before verification. Reuse only same-target, same-candidate evidence; a new or materially revised claim needs the applicable source verification, even after a previous verifier completed. Stop when no actionable progress or shared bounds remain; unresolved material obligations cannot support PASS. An observed Lead-confirmed blocker still supports FAIL under the Review Rule. Apply `contexts/review/rules/code-review.md` for advisory versus gate independence.

## Output

Report the complete Review Execution Evidence and Material Investigation Evidence
under `contracts/review-evidence.md`, including `execution_mode`, `risk_profile`, `team_members` (role, concern
reason, actual subagent ID), `coordination` (actual direct audit vs
`Task+resume`/narrow Task/no bus), `peer_threads` (bounded relayed
questions/challenges, not full chats), `independent_verification`
(isolated-agent vs native-second-pass), complete file inventory/coverage,
and `n_justification` (concerns, selected/omitted roles and N).

`adapters/review/team_orchestration.py` is a provider-neutral reference
implementation whose host-supplied `TaskRuntime` protocol requires an actual
isolated Task batch, resume and optional direct-message audit. It never
spawns an AI model itself; `run_review.py` freezes the plan for that host.
Each host integrates the abstract task-batch, continuation and optional
peer-audit capabilities through an adapter; no vendor-specific API or
execution environment is required by the canonical workflow.

## Boundaries

* All roles are **read-only**; no edits, code generation, staging, commits,
  pushes, PR creation, reviews, approvals, merges or external distribution.
* No installation, OCR requirement, prohibited provider or extra permissions.
* No false `team-live`, fake Task IDs, fabricated dialogue, all-role
  fan-out, one all-purpose R2/R3 Task, or PASS by consensus.
* Never replace independence with a different role in the implementer's session.

## Stop Conditions

Stop with a blocked/`INCOMPLETE` handoff status if Parent Handoff Preflight fails; never start work or emit a standalone Review verdict. Reconcile the active parent before further dispatch; if it becomes stale, stop affected work. Within an authorized parent, report `INCOMPLETE` evidence when the target changes, required files or Task
evidence are missing, R2/R3 allocation cannot satisfy distinct concerns,
material threads remain unresolved, an R3 verifier with available subagents
cannot be established, or independence required by the `gate` profile cannot be established.
An evidenced unavailable team runtime alone does not invalidate complete native
review with required verification and profile-specific independence. Failed
required Tasks do not establish initial unavailability; reconcile against the
frozen plan and stop if mandatory coverage or verification is missing.

## Optional Lean R2 Profile

For an ordinary R2 change with exactly two independent concerns, activate
those two isolated specialists. The verifier is needed only for material
findings, and challenges are relayed only when a real cross-lens dependency
requires resolution. This is cost guidance, not a relaxed quality gate.
