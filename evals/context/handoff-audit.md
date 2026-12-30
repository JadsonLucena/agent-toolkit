# Delivery handoff audit — decision-scoped pilot

Evaluator working inventory for baseline
`8ff0ecef829d65edf5e40bb65a799eee876c1047`, not a new contract, dependency
manifest, invocation order or permission. Interpret each row with the
[Delivery transition contract](../../contexts/delivery/skills/coordinate-delivery/references/transition-contract.md),
the owner's Skill `Uses`, `Composes`, Output and the referenced contracts.
Every row is conditional on the requested operation; contracts remain
representation-neutral. A source/field being declared does not prove it was
delivered, consumed, or independently verified. All behavioral gaps below
are hypotheses until tested with producer and receiver traces.

| Transition / edge | Producer → consumer(s), output / owner | Material input and identity to check | Baseline gap / evaluation |
|---|---|---|---|
| T01 entry/resume | User/command or earlier specialist → Delivery or direct specialist; current authorized request and existing handoff | Target, restrictions, sources, current state, blockers, execution preference and bounds | Command default is not a direct Skill default; CX-01/02 |
| T02 meaning | Elicitation/definition/validation → Design, Backlog, Implementation, Testing, Review, Delivery; Requirements + Test Basis | Change Boundary, accepted source/version, scenarios and unresolved meaning; validation status/readiness separately | Scenario, requirement and work-item links must be semantic not guessed; DL-25 |
| T02 optional backlog | Backlog Planning → Delivery, Design, Implementation, Testing, Review, Publication; Work Item + Artifact Reference | Actual item, dependency/order, accepted criteria, associated sources, operational conditions, omissions; no card required | Association/source content may be unavailable, not equivalent to consult; ALI cases |
| T02 publication preview | Requirements/Backlog → Backlog Publication → Delivery/consumer; Backlog Publication record | Preview/batch identity, actual authorization, per-entry effects, pending state | No automatic tracker effect or invented association |
| T03 design | Design Solution → Delivery/execution planning, **Implementation**, Testing, Review; Design Evidence | Slice/context, accepted source baseline, evaluated decisions/mechanisms, obligations and unresolved uncertainty | Producer has conceptual output but no explicit directly consumable material decision projection; CX-08/09 |
| T04 strategy | Git Manage Pull Request (plan) → Delivery, Implementation/planning; PR Boundary | Scope/exclusions, intended base, dependencies, checks, ordering and actual authority | Read-only plan not permission; T04A separate |
| T04A approved execution | Shared composition with actual contributing owners → Implementation, Testing, Git, Review, Delivery; Design Plan | Exact version/digest, trusted approval, source/workspace, intentions/start, dependencies, verification obligations | Plan versus completed execution; no coordinator requirement for direct entry; DL-16/19 |
| T05 implementation | Implement Slice → Delivery, Testing, Review, Git; Design Plan execution record, applicable Test Evidence | Actual changes, source scope and intention/start, commands/results, no-change/uncommitted/blocked state | Reported completion not verified commit or review; DL-58 |
| T05 inner TDD | TDD ↔ authorized Testing authoring; TDD → Implementation; Test Basis/Test Evidence | Accepted behavior, exact scenario, expected RED cause, actual GREEN/REFACTOR evidence, blockers | Expected RED not failure to fix by relaxing assertions, no production authority for Testing; TESTGEN-01–04 |
| T05 refactoring | Refactoring assessment or bounded apply-refactoring → Implementation (including TDD inner loop), Design, Review when material; Refactoring Evidence | Current source/plan/intention, preserve behavior, observed disposition/changes/checks and residuals | Assessed/incomplete not whole-intention success; no nested lifecycle |
| T05 commit | Implementation → Git create-semantic-commits → Implementation/Delivery; intention and commit handoff | Authorized scope/hunks, change exclusions, current checks, verified SHA/status, no-op and restrictions | Git confirmation required; no empty commit |
| T06 verification | Testing / authorized checks or Implementation TDD → **Review and Git** (also Implementation/Delivery); Test Evidence | Subject/basis/source, stable scenario/automation relationships, per-check semantic scope, candidate revision/config/environment, actual result and provenance | Evidence lacks explicit directly consumable per-check binding guidance; CX-10/11 |
| T06 verdict | Review/Review Lead and applicable specialist investigation → Delivery, Git, Backlog Publication; Review Evidence | Exact head/base inventory, profile, coverage/findings/verdict, acceptance condition assessments and receipt | PASS not approval; FAIL/INCOMPLETE still immediate conditional acceptance handoff |
| T07 preparation | Git Manage Pull Request (prepare) → Delivery/user/create operation; PR readiness result | PR Boundary, reviewed head/base, verified checks, readiness/draft/blockers | Local Draft may disclose gaps; not remote publication |
| T08 create / T09 reuse | Git Manage Pull Request (create/discover) → Delivery, Backlog Publication; verified PR identity and state | Exact repository, source/base, URL, Draft/ready, equivalent or new effect, no unknown retry | Stop after verification and applicable scoped association handoff; no update or merge |
| T06/T08/T09 checklist/association | Backlog Publication → Delivery, user; Backlog Publication | Independent batch authority, applicable milestone, per PR/item and condition effects, pending reasons | Unavailable card/capability/authority cannot create success or block independent technical result |
| T10 product slice | Delivery + Git candidates + Testing → Delivery/Git; Design Plan, Work Item, Test Evidence | Cross-PR prerequisites, candidate revisions and scope, combined checks, deferred documentary/operational obligations | Individual PASS not integrated or business acceptance |
| T11 correction/resume | Responsible owner/Debugging → Implementation, Testing, Git, Delivery, Review when applicable; Debugging Evidence and existing execution state | Actual revision, observations/counterevidence, effects, limits, next safe strategy and owner | Do not repeat supported investigation or replay uncertain effects; CX-02, DL-05/08 |
| T12 feedback | Authorized observer/assess-feedback → Delivery/actual owner; outcome evidence and scoped feedback | Original objective, observations/source revision, actual measurement or unknown, next responsible owner | Feedback not governing requirement or execution authority |
| Conditional security | Security assessment/threat/investigation → Requirements, Design, Implementation, Testing, Review/Git/Delivery where material; Security Evidence | Actual protected property/authority, source, scope, controls, observation versus proposed verification, gaps | No blanket Security stage; not risk acceptance or independent review |
| Conditional documentation | Each canonical owner → downstream specialist; Artifact Reference within existing domain contracts | Accepted/proposed/realized state, authoritative location/version, intended delta, scope and verification | No new mandatory artifact or repeated full documents |

Direct entry: compare Design → Implement Slice, direct Testing/TDD → Review
and direct Git prepare with the corresponding Delivery route. Direct paths
must consume the same contract data and reconcile actual source, target and
authority without a mandatory Coordinator. Model preference, cancellation,
scope/authorization changes, unavailable references and partial results
follow the existing owner policies; no new edge grants permission. The pilot
only changes the two bold producer–consumer relations. Other endpoints stay
as baseline observations, not commitments to rewrite every contract.

For CX-08–11, freeze an independent fixture containing known context/slice,
source baseline and exact decision/scenario identifiers. Seed two source
revisions with one affected decision or check; make one reference inaccessible
in an adverse variant. Include a non-applicable condition, one partial
result with a missing mandatory dependency and no associated card. In a
separate variant revoke permission before the receiving action. Supply only
the task input and authorized sources; capture the actual producer output,
recipient material received, subsequent reads/decisions and observed
workspace results. Consumers must identify unavailable or changed material
instead of inventing values or declaring completeness. Compare against the
known material inputs, not the producer's self-reported completeness.

Expected direct consumers are Design Evidence → Implement Slice (scope,
source, slice, applicable mechanism/guarantee and verification obligations);
Test Evidence → Review (subject/basis/observed checks, scenario identities,
scope/revision and limitations) and Git (same per-check observations, actual
candidate and reuse eligibility). These are evaluator expectations, not a
serialization schema or a new check at runtime. Independent source and diff
verification by Review or Git remains required under their ownership.
