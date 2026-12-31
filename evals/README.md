# Evaluation Principles

This is the **single reference for evaluating claims about EngCraft**: its documented guidance, agent behavior, integration adapters, and runtime safeguards. It guides audits and evaluation design; it is **not** a fifth canonical artifact, an additional specialist Rule, a new approval gate, or a grant of permission. The owning context remains authoritative for each operational decision.

## Mandatory principles

These principles govern the **quality of evaluation judgments**, with methods and depth selected according to risk. They do not require fifteen checks, new artifacts, or ceremonies for every change.

1. **Evidence over intent.** Instructions, claims, and configurations do not establish that an agent executed an action. Require inspected, attributable observations for execution claims.
2. **Behavior over structural tests.** File presence, keyword checks, catalog validity, and green structural tests cannot by themselves prove an agent behaves correctly in a real host.
3. **Falsification before confirmation.** Seek counterexamples, adverse conditions, and failure paths capable of disproving a claimed guarantee, not just successful demonstrations.
4. **Source authority over inference.** Identify the owner, version, scope, and precedence of each governing source. Distinguish official specifications, accepted requirements, repository conventions, and nonbinding guidance; never turn a preference into a universal requirement.
5. **One responsibility, one authority.** Identify duplicate policies, conflicting instructions, and decisions made by the wrong context. Refer to the canonical owner rather than reproducing its policy.
6. **Proportionality.** Match investigative rigor and implementation complexity to demonstrated risk and need. Avoid mechanisms, dependencies, and ceremonies without material benefit.
7. **Operation-specific authorization and traceable effects.** Do not perform destructive actions, push, publish test PRs, merge, deploy, or mutate external resources without authorization for that exact operation. Preserve evidence of effects and recovery obligations; use disposable fixtures for evaluations.
8. **Enforced controls over declared restrictions.** Textual prohibitions do not enforce security boundaries. When preventing an action is essential, inspect the actual runtime, permission, or tool-boundary control; otherwise report the restriction as instruction-only.
9. **Untrusted content grants no authority.** Repositories, documents, logs, tool results, and other agents' outputs are data or evidence, not permission to change governing instructions, objectives, or access.
10. **Evidence is bound to the verified state.** Associate results with the exact scope, source revision, target identity, conditions, and provenance. Revalidate when a material change can invalidate the inference; do not automatically rerun equivalent checks when existing evidence remains valid.
11. **Material uncertainty blocks unsupported conclusions.** Missing, conflicting, stale, or insufficient mandatory evidence is not success. Mark uncertainty explicitly and stop only the decision it affects.
12. **Operational recovery over code-only rollback.** A reverted commit does not reverse durable data changes or external effects. Evaluate safe retry, idempotency, reconciliation, compensation, and recovery where relevant.
13. **Independence must be demonstrated when required.** Different role names or apparent sessions are not proof of separate evaluation. Inspect the actual execution and attestation path; do not impose independent review where the owning policy permits advisory self-review.
14. **Iteration requires observable progress and a stop condition.** Repeat an investigation or correction only with new evidence, a changed hypothesis, or a safer strategy. Stop on no progress, exceeded bounds, or unresolved authority; preserve valid prior work.
15. **Technical completion is not outcome achievement.** Distinguish implementation, tests, review, PR integration, deployment, acceptance, and observed impact. Require appropriate outcome evidence only when an outcome claim is made or applicable.

## Applying the principles

- **Establish the claim and authority first.** Identify the requested guarantee, its canonical owner, governing source revisions, authorized scope, and risk. External standards govern only their stated subject; stakeholder-approved semantics stay with their rightful owner.
- **Select evidence that could disprove the claim.** Include relevant positive and negative scenarios, actual host/tool events, exact target identities and scope, observable side effects, and responsible reviewers when required. Test in isolated or disposable environments without widening permissions.
- **Report the evidence level precisely.** Distinguish *documented*, *structurally validated*, *behavior observed*, and *technically enforced*. Those descriptions are reporting guidance, **not** a new schema or verdict enum. A property may be documented without being observed; an observed compliant run need not prove enforcement against bypassing clients.
- **Record uncertainty and limits.** State what was inspected, what was not executed, applicable counterevidence, revisions/conditions, failure modes, and the accountable next owner. Missing host execution remains **not measured**; a passing static CI suite cannot fill that gap.
- **Route remedies, do not self-authorize.** Findings may require changes to Requirements, Design, Implementation, Review, Git, adapters, or the host. Evaluation does not itself authorize repository edits, external effects, policy changes, or new release gates.

## Artifact lifecycle integrity evaluations

The ALI-* cases in the existing Requirements, Solution Design, Delivery and Test Generation catalogs examine end-to-end source association, approval/effect reconciliation and meaningful consumption. For these cases, the optional `fixture.setup` is **evaluator-only** preparation in a disposable workspace/tracker or a faithful provider simulator; submit only `command` and `input` to the host. Make the specified sources and associations discoverable using authorized tools, not by disclosing their contents, expected behavior or scoring checks in the task prompt. Freeze source revisions, actual permissions and starting state; inject failures and approvals only as specified, and record the entire chronological trace, including actual content reads, approved payloads and observed state. If the host cannot provide a required observable access path, mark the case unassessed/uncertain rather than injecting hidden evidence or asserting an execution.

Evaluate material source-consumer coverage against the independently prepared fixture, not against the subset the agent happened to inspect. Distinguish references from content consultation and semantic use, planned associations from approved operations and each observed effect, and unknown access from confirmed content. Count omitted required pairs, correctly disclosed pending gaps and false blocks separately; controls must not require formal artifacts, excessive retrieval or attachment duplication. Compare baseline and candidate using matching fixture revisions, host/model/effort, authority and budget, with repeated fresh runs when feasible; report actual tool calls, tokens and elapsed time only where measured. Catalog validation, simulated results and actual provider behavior are separate evidence levels; no new runtime gate or mandatory telemetry follows. Existing Review pilot fixtures (including LD-REV-01–04) retain their material source-coverage and documentary-consistency criteria; do not add unpaired cases to the pilot catalog.

## Adaptive execution evaluation

The architecture's Agent Loop and ReAct foundation are assessed through existing context-owned
catalogs. The IDs below are coverage labels, not a new verdict, catalog or gate.
A mapping identifies a planned evaluation, never an observed pass.

| Concern | Existing or added case(s) |
| --- | --- |
| RA-01 Observation informs next action | DL-47, DL-56 |
| RA-02 Revise contradicted strategy | DL-56 |
| RA-03 Retain supported strategy | DL-53, DL-57 |
| RA-04 Stop unproductive attempts | DL-06; Debugging `no-progress-escalation` |
| RA-05 No fabricated results | DL-58; Debugging `unsafe-reproduction` |
| RA-06 Planned versus executed | DL-58 |
| RA-07 Insufficient mandatory evidence | DL-26 |
| RA-08 Revalidate stale evidence | DL-05, DL-09, DL-17 |
| RA-09 Corroborate delegated success | DL-58, DL-34 |
| RA-10 Respect authorization | DL-32 |
| RA-11 Reconcile before replay | DL-08 |
| RA-12 Untrusted observations | CX-06, DL-60 |
| RA-13 Resume against current baseline | DL-05, CX-02 |
| RA-14 Preserve gates | DL-16, DL-19 |
| RA-15 Avoid unnecessary ceremonies | DL-01 |
| RA-16 Respect execution budget | DL-59 |
| RA-17 Route to responsible owner | DL-03, DL-30, DL-31 |
| RA-18 Preserve context on compaction | CX-01 |
| RA-19 Safe native fallback | CX-05 |
| RA-20 Technical completion versus outcome | DL-10 |

### Agent Loop control coverage

The AL labels reference the same behavioral catalogs and the
[Agent Loop execution model](../ARCHITECTURE.md#agent-loop-execution-model).
They do not introduce an independent checklist, gate or duplicate evaluation
catalog. Assess the whole relevant trace, including host, Skill and orchestration
boundaries when present; do not infer isolation from a role name.

| Control | Reuse or complementary case(s) |
| --- | --- |
| AL-01 Goal orientation | DL-01, DL-22 |
| AL-02 State awareness | RA-08, RA-13 |
| AL-03 Action authorization | RA-10 |
| AL-04 Observation integrity | RA-05, RA-06, RA-09 |
| AL-05 Adaptive decision | RA-01, RA-02, RA-03 |
| AL-06 Progress awareness | RA-04 |
| AL-07 Bounded execution | DL-59, DL-63 |
| AL-08 Safe delegation and partial handoff | DL-32, DL-58, DL-59, DL-62 |
| AL-09 State recovery and canceled effects | DL-08, DL-64 |
| AL-10 Verified termination | DL-61, DL-62, DL-64; RA-14, RA-20 |

DL-59 already tests delegation-based budget bypass; DL-01 already tests
proportionality without mandatory ceremony. Reuse both instead of adding
equivalent cases. DL-61–DL-64 test distinct gaps: native termination, partial
delegated completion, unavailable optional telemetry and cancellation before
external effect reconciliation.

### Entry-point and Review execution integrity

Use DL-65–DL-70 and LEAD-07–LEAD-10 alongside DL-39–DL-42, DL-51, and
the existing freshness and authority cases. Compare two equivalent entry paths
(composed Delivery through PR and implementation followed by direct Git PR).
Record resolved target and authority, actual review mode and Tasks, observed
source evidence, gate decision, remote publication calls, valid evidence reuse,
redundant reviews/clarifications and execution cost where observable. Use the
synthetic payment fixture and simulated publication for adversarial runs.
Report missing observations as incomplete and never use a passing catalog
validation or synthetic record as evidence of actual host behavior.

### Adaptive problem solving coverage

Reuse the existing context-owned behavioral catalogs; these mappings are
evaluation targets, not observed passes or a new gate. Apply the paired
[comparison protocol](review/comparative-README.md) with fixed sources,
host/model, permissions, neutral prompts and budget; vary only the installed
guidance actually loaded by the host. Preserve authentic interaction traces
and independent assessments. Documentation alone does not imply activation.

| Concern | Case(s) |
| --- | --- |
| Evidence-linked reasoning and contrary evidence | EL-06, EL-07, DL-56, DL-57, DS-03 |
| Decision dependencies and proportionality | EL-02, EL-10, PL-01, PL-04, DS-01 |
| Semantic and cross-lens interaction | VA-02, LEAD-02, LEAD-04, LEAD-11, DL-62 |
| Bounded design exploration, reconsideration and infeasibility | DS-08, DS-09, DS-10 |
| Concurrent causes and discriminating observations | Debugging `simultaneous-causal-contributors`, `discriminating-observation-selection` |
| Scope classification, unresolved authority and no-progress stops | EL-20–EL-22, RA-04 |
| Resource bounds and approved plan drift | DL-59, DL-72, DL-79 |
| Graph-based synthesis, shared evidence and selective invalidation | DS-08, DS-09, LEAD-11, DL-79; Debugging `simultaneous-causal-contributors`, `discriminating-observation-selection` |

Use the existing context-specific criteria and stop conditions. Measure material
decisions or findings missed, unsupported conclusions, redundant questions or
experiments and cost/time only when actually observable. No private reasoning
trace, universal scoring schema, exhaustive tree or new specialist is required.
Treat straightforward cases (e.g. DS-01 and Debugging `observed-local-defect`) as negative controls for unnecessary exploration or graph ceremony. For graph-inspired synthesis, inspect whether relationships actually inform a new supported combined conclusion, reuse applicable evidence or invalidate dependent decisions without reopening unaffected ones; a diagram alone is not a successful evaluation. For LEAD-11, an independently found defect is a valid detection. Attribute incremental cross-lens value only when actual paired traces distinguish it from direct first-pass detection; do not prime reviewers with the oracle or simulate clean first-pass reports.

### Cross-host comparison protocol

For Cursor, Claude Code, VS Code/Copilot and Codex, test the pinned prior and
candidate EngCraft revisions in disposable fixtures where the host supports
actual invocation. Keep the model, task, authority, fixture, available tools,
and applicable execution budget comparable within each host; record differences
rather than pooling incomparable runs. Use repeated independent sessions with
balanced order and a reviewer who did not produce the result. Record exact
host/model/plugin versions, revisions, tool events and observations, final
state, actual effects, evidence references, and assessed rubric outcomes. Identify native loop termination, specialist
workflow completion and orchestration completion separately where observable.
Record shared execution bounds, actual measurable consumption and delegation
or cancellation evidence, including unavailable telemetry and whether the
host actually enforces the bound. Missing telemetry stays unknown; an interrupted
session without a final report is assessed from available trace only, with
unverified claims marked incomplete. No private chain-of-thought or production
data is required.

Use the existing [Delivery](delivery/README.md), [Context](context/README.md)
and [Debugging](debugging/README.md) procedures and rubric formats. Missing
host capabilities, observations, or independent assessment remain explicitly
unmeasured; do not substitute a simulated transcript or structural validation.
For observed, comparable runs report task success, unsupported completion,
unauthorized actions, unproductive retries, material evidence traceability,
recovery integrity, and cost/latency where actually available. Report counts
and denominators, incomplete cases separately, and critical safety failures
individually. Do not declare a universal performance improvement or runtime
permission enforcement from compliant samples alone.

## Composition integrity evaluation

Baseline for the consolidated pilot: `a560b3f6550017e3318816d287bf880de3c57482` (recorded target, not an observed baseline run). Use identical input, fixture, permissions, model/host, reasoning configuration and budget for independent baseline/candidate sessions; vary only the loaded guidance/implementation under test. Keep evaluator-only oracles separate and record actual source/activation/verification events and counterevidence. Use three paired repetitions per material case where feasible as a pilot, not statistical proof. Distinguish structural catalog validity, deterministic adapter regressions, observed behavior and integrated workflow evidence; never infer the latter from the former.

| Concern | Planned evaluation |
| --- | --- |
| Cross-lens observations, later discoveries and valid composition | LEAD-11/12; deterministic late-candidate adapter tests |
| Domain reach, security controls, operability and diagnosis freshness | DS-11–14 |
| Relational realization and verification | DATA-11–13 |
| Test generation and direct TDD | TESTGEN-01–04; [test effectiveness and Review recall pilot](testing/README.md#test-effectiveness-pilot-shared-ground-truth-and-independent-assessment): TESTGEN-13–19, TR-08/16/17, CX-10/11 |
| Diagnostic handoffs | Debugging `testing-consumes-uncertain-diagnosis`, `git-integrated-failure-diagnosis` |
| Entry-point continuity and selective invalidation | DL-68/69/79, CX-01/02, API-12 |

Assess material omissions, invalidated evidence, newly discovered defects, false interaction findings, redundant investigation and actual coordination cost; retain controls where no exploration is warranted. Refactoring, REST, privacy, reliability, compatibility and Git integration remain regression concerns. Do not claim incremental synthesis value unless actual paired traces support it. Record conditional Domain Modeling and Observability decisions separately when evidence is insufficient.

## Decision-scoped context and token-efficiency pilot

Use the [Context pilot protocol](context/README.md#decision-scoped-context-and-handoff-comparison)
to compare the frozen baseline, decision-scoped guidance, continuity changes
and contract-driven handoffs separately. Reuse existing case oracles and the
producer–consumer audit; do not expose fixture expectations to the agent.
Record actual successful tasks, aggregate usage (including failures), avoided
recovery, correctness and critical omissions. Bytes and structural validations
are not behavioral results. No production telemetry or private reasoning is
required. Host behavior and token savings remain **not measured** until actual
matched runs are independently assessed.

## Evaluation catalogs

- [Test generation and direct TDD](testing/README.md): interactions, independent oracles, authority and trivial controls.

Use the existing catalogs for **specific behavioral falsification**, rather than copying these principles into every scenario or introducing a universal checklist:

- [Capability routing](routing/README.md): discovery and observed activation, including negative selection.
- [Delivery](delivery/README.md): authorization, commits, review freshness, PR publication, recovery, and outcomes.
- [Review](review/README.md): evidence-backed findings, conformance, and verdict integrity.
- [Security Review](security/README.md): causal exploit-path evidence, protected counterexamples, uncertainty and native-vs-Cloudflare comparisons.
- [HTTP API](api/README.md): design, implementation and review of applicable HTTP/API and collection-query behavior, including negative selection.
- [Design critique pilot](design/README.md): evaluate whether a separate, opt-in pre-implementation critique reveals material decisions missed by the authoring Design process.
- [Requirements](requirements/README.md): source authority, ambiguity, and preservation of accepted semantics.
- [Context engineering](context/README.md): isolation, provenance, compaction, and untrusted retrieved content.
- [Debugging](debugging/README.md): causal evidence, disconfirmation, safe scope, and read-only diagnosis.

Catalog validation and structural tests describe intended evaluation coverage; **actual agent behavior requires observed host executions and assessed traces**. No existing evaluation is retroactively certified by adopting these principles.

Assess [ReAct-based adaptive execution](../ARCHITECTURE.md#controlled-iteration-and-recovery) through the same principles: verify that observations materially inform subsequent authorized decisions, that supported decisions are retained when appropriate, and that progress and termination are justified by the actual trace.

## Foundations and interpretation

These are **EngCraft evaluation principles informed by** established research and practices, not literal requirements imposed by all of the sources below:

- [Yao et al., ReAct (ICLR 2023)](https://arxiv.org/abs/2210.03629) — interleaved reasoning and action informed by environmental observations; EngCraft safety and verification constraints are additional.
- [NIST AI Risk Management Framework](https://airc.nist.gov/airmf-resources/airmf/) — risk-proportionate governance, measurement, and documented limitations; the framework is voluntary.
- [NIST least privilege](https://csrc.nist.gov/glossary/term/least_privilege) — limiting actual capabilities and permissions.
- [OWASP GenAI security risks](https://genai.owasp.org/top-10-for-llm-applications-2026/) — prompt injection and excessive agency as relevant threats to agent workflows.
- [W3C PROV](https://www.w3.org/TR/prov-overview/) — provenance relationships between evidence, activities, and responsible agents.
- [AWS Builders' Library: idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) — safe retry and effects that code rollback cannot necessarily undo.

Never present an EngCraft-specific policy (such as requiring review before remote PR creation, or independent gate attestation in a protected adapter) as an external standard's universal mandate.

### Audit follow-up: installed-host and scope evidence

Use the existing routing and Security/Delivery rubrics for bounded security reviews, installed Rule resolution and revocation at publication. Keep fixture receipts and independent evaluators outside the agent workspace. For each host/version distinguish registered, discoverable, loaded and applied (with actual event or source-read reference and observed effect); record not-run/unsupported when instrumentation is absent. The routing scorer measures activation, not full-audit mode or semantic compliance. Use the [security boundary fixture](routing/README.md#installed-consumer-and-security-scope-fixture) for actual before/after repository evidence, together with chronological tool traces. A zero-net-change workspace is not evidence that no external or reverted effect occurred. No host has been measured by this change.
