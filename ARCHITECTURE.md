# Architecture

This document defines the canonical structure and responsibility boundaries of Agent Toolkit.

## Canonical Structure

The directory conventions below describe **where** capabilities belong; they
are not a second file-by-file inventory. The [Artifact Matrix](#artifact-matrix)
is the **exhaustive canonical inventory** of Rules, Skills, Commands, Agents,
and Contracts. `scripts/toolkit_lint.py` reconciles that matrix with the
repository filesystem and checks the optional Cursor manifest against those
canonical sources. Supporting Skill `references/` and Review `templates/`
are intentionally noncanonical and remain under their owning context.

```text
contexts/
  <context>/                       # requirements, design, debugging,
                                   # implementation, delivery, testing, review, git
    rules/<concern>.md              # owns durable policy
    skills/<capability>/SKILL.md    # owns reusable procedure
      references/<detail>.md        # optional, lazy supporting material
    commands/<invocation>.md        # explicit entry points
    agents/<specialist>.md          # role-specific responsibilities
  review/templates/<report>.md      # supporting Review output templates
contracts/<handoff>.md             # provider-neutral evidence interfaces
adapters/<provider-or-capability>/  # optional executable integrations
evals/<area>/                       # provider-neutral evaluation fixtures
```

## Optional Vendor Adapters

Canonical Rules, Skills, Commands, Agents and Contracts remain usable without provider-specific adapters. The optional [Cursor plugin](.cursor-plugin/README.md) and [runtime adapters](adapters/) consume canonical sources; neither defines new authority nor proves host discovery or enforcement.

The [Review](adapters/review/README.md), [OCR](adapters/ocr/README.md), [Agent Teams](adapters/teams/README.md), [GitHub](adapters/github/README.md), [Context](adapters/context/README.md), and [Delivery](adapters/delivery/README.md) guides own integration details and version-specific constraints. Host APIs must actually implement isolation, peer messaging, remote effects and protected policy checks; Markdown cannot do so. Optional hints never reduce required native review coverage. On failure, fall back only when the relevant evidence and operation remain safely verifiable.

Bundled third-party security guidance under `.agents/skills/security-audit/` is an **explicitly approved external skill**, not another canonical agent, rule, or source of policy. Its pinned Skills CLI lock and read-only adapter are described in `adapters/security-audit/README.md`. Design and Review may consume its selected references as conditional knowledge in guidance mode, without invoking the full audit workflow or acquiring new authority. Design owns technical decisions and intended assurance; Review owns independent source investigation and the Code Review Lead retains the verdict. Plugin manifests may expose this single noncanonical skill; availability of guidance does not prove host activation, coverage or verification.

## Responsibility Model

| Artifact kind | Owns | Must not own |
|---|---|---|
| Rule | Durable principles, constraints, invariants, safety and quality standards | Step-by-step workflow, invocation routing, specialist persona |
| Skill | Reusable procedure, operational state, verification loop, task output | Global policy, user entry-point semantics, specialist identity |
| Command | Explicit engineering intent, input selection, authorization policy, thin invocation-level routing, workflow entry point, expected result | Detailed policy or duplicated specialist procedure |
| Agent | Specialist scope, evidence discipline, dynamic specialist orchestration, boundaries, handoffs | Detailed reusable task procedure |
| Contract | Neutral handoff semantics and schema meaning | Policy, workflow, orchestration, specialist behavior |

Contracts are supporting artifact kinds outside the four canonical behavioral artifact types (Rule, Skill, Command, Agent). They carry neutral schemas rather than behavior.

Skill-specific `references/*.md` are noncanonical, linked supporting documents. Keep them under the owning Skill and load them when the corresponding detailed procedure is needed; they never acquire independent policy or invocation authority.

Rules may include an optional `## Foundational Guidance` section when established standards, specifications, books, papers, or engineering practices materially shaped the rule. The section documents conceptual provenance and interpretation; it must not contain reusable procedure or silently override repository, organization, stakeholder, or domain-specific policy. Include only material references, and do not add the section merely for structural symmetry.

## Discovery and Routing Metadata

Metadata is a **discovery hint**, not a policy, procedure, permission grant, or runtime execution guarantee. Author the smallest unambiguous public identity and **front-load the matching task and trigger**, since hosts may expose only metadata or truncate descriptions.

- **Skill:** `name` matches its directory and identifies one reusable operation; `description` states what it does, when it should activate, and a non-applicable adjacent task when ambiguity exists. Use explicit domain-qualified names when a generic term such as `validation` would collide in a shared catalog.
- **Agent:** `name` matches the specialist filename; `description` identifies the delegated investigation or authority, the trigger, and its boundary with the lead or neighboring specialists. Never imply independent spawning solely because the file was registered.
- **Command:** `name` matches the command filename; `description` identifies the explicit operation, required target, and meaningful authorization boundary. The existing `## Intent`, `## Invocation`, and `## Boundary` sections remain authoritative. Frontmatter must not confer additional permission.
- **Rule:** `description` states the applicability condition and governed invariant, including exclusions such as Gitflow-only rules. The optional Cursor `alwaysApply: false` marks Rules as requestable, not as proven contextually loaded.
- **Contract:** is selected by a canonical reference or handoff obligation; it does not acquire an Agent/Skill routing description.

Stable names must be unique within their public capability kind. Renames update every reference, manifest, ownership entry and regression fixture atomically. Avoid keyword stuffing, unverifiable claims (for example \"guarantees correctness\"), duplicated normative instructions, and generic descriptions that fit unrelated tasks. The toolkit linter enforces **50–260 characters** for discovery descriptions as a **repository-specific quality gate**, not a universal Cursor or Agent Skills limit. Preserve accurate triggers and exclusions; do not pad descriptions solely to reach a target.

Host-specific discovery and invocation settings belong in optional integrations. Evaluate selection with positive, negative and adjacent prompts plus **observed host events**; structural lint alone cannot establish activation, correct delegation or permission enforcement.

## Artifact Matrix

| Context | Artifact | Type | Authoritative responsibility |
|---|---|---|---|
| Requirements | `rules/tailoring.md` | Rule | Risk-proportional rigor, applicable-knowledge selection, governance, and anti-bureaucracy invariants |
| Requirements | `rules/requirements.md` | Rule | Strategic framing, requirement semantics, evidence, ambiguity, quality, acceptance, change impact, and traceability invariants |
| Requirements | `rules/backlog.md` | Rule | Backlog integrity, decomposition, readiness, dependency, tracker compatibility, refinement, and closure invariants |
| Requirements | `rules/publication.md` | Rule | External backlog publication preview, aggregate scope reconciliation, batch-bound authorization, and effect-integrity invariants |
| Requirements | `skills/elicitation/SKILL.md` | Skill | Discover and consolidate supported stakeholder needs and unknowns |
| Requirements | `skills/requirements-definition/SKILL.md` | Skill | Transform supported needs into verifiable requirement definitions at the required rigor |
| Requirements | `skills/example-discovery/SKILL.md` | Skill | Discover domain examples, counterexamples, boundaries, and questions before test automation |
| Requirements | `skills/requirements-validation/SKILL.md` | Skill | Read-only, risk-proportional validation and cross-artifact consistency analysis |
| Requirements | `skills/backlog-planning/SKILL.md` | Skill | Build or refine traceable planning items while preserving source semantics |
| Requirements | `skills/backlog-publication/SKILL.md` | Skill | Reconcile aggregate scope, present a concise publication preview, apply only an approved tracker batch, and verify effects |
| Requirements | `commands/specify-and-plan-change.md` | Command | Route the minimum necessary Requirements capabilities toward validated planning; specialist orchestration remains with agents |
| Requirements | `commands/elicit-requirements.md` | Command | Start requirements discovery |
| Requirements | `commands/specify-requirements.md` | Command | Start formal requirement definition |
| Requirements | `commands/validate-requirements.md` | Command | Start the separate requirement-quality gate |
| Requirements | `commands/build-backlog.md` | Command | Build a structured backlog from supported sources |
| Requirements | `commands/refine-backlog.md` | Command | Refine existing planning items without changing source semantics |
| Requirements | `commands/publish-backlog.md` | Command | Preview and explicitly authorize one coherent external tracker mutation batch after aggregate boundary reconciliation |
| Requirements | `agents/requirements-elicitor.md` | Agent | Own discovery scope, provenance, clarification, and elicitation handoff |
| Requirements | `agents/requirements-specifier.md` | Agent | Own formal requirement semantics, evidence discipline, and validation routing |
| Requirements | `agents/backlog-planner.md` | Agent | Own backlog decomposition, traceability, dependencies, tracker alignment, and readiness boundaries |
| Design | `rules/design.md` | Rule | Technical decision, risk, traceability, compatibility and reversible slice invariants |
| Design | `skills/design-solution/SKILL.md` | Skill | Synthesize and evaluate Solution Design for the next bounded slice |
| Design | `commands/design-solution.md` | Command | Start scoped technical design without implementation authority |
| Design | `agents/design-engineer.md` | Agent | Own technical design decisions and handoff integrity |
| Debugging | `rules/debugging.md` | Rule | Evidence-based causal diagnosis, safety and read-only authority |
| Debugging | `skills/systematic-debugging/SKILL.md` | Skill | Progressive localization, falsifiable experiments and diagnosis handoff |
| Debugging | `agents/debugging-investigator.md` | Agent | Technical investigator, uncertainty and responsible-owner routing |
| Debugging | `commands/investigate-defect.md` | Command | Explicit read-only diagnostic invocation |
| Implementation | `rules/implementation.md` | Rule | Authorized slice, verification, reversibility, atomic delivery and recovery invariants |
| Implementation | `skills/implement-slice/SKILL.md` | Skill | Implement and locally verify one bounded increment |
| Implementation | `skills/test-driven-development/SKILL.md` | Skill | Preferred RED/GREEN/REFACTOR inner loop for testable behavior, with evidence and justified exceptions |
| Implementation | `commands/implement-slice.md` | Command | Authorize scoped production/test edits and local implementation |
| Implementation | `agents/implementation-engineer.md` | Agent | Own implementation evidence, scope and safe handoffs |
| Delivery | `rules/delivery.md` | Rule | Cross-context stage, authorization, recovery and handoff integrity |
| Delivery | `skills/coordinate-delivery/SKILL.md` | Skill | Evidence-gated conditional SDD workflow composition |
| Delivery | `skills/assess-feedback/SKILL.md` | Skill | Read-only assessment of operational feedback and observed outcome evidence with owner-routed learning |
| Delivery | `commands/deliver-change.md` | Command | Coordinate a requested stage or end-to-end Requirements-to-PR delivery with operation-specific authorization |
| Delivery | `agents/delivery-coordinator.md` | Agent | Coordinate specialist handoffs and truthful delivery status |
| Testing | `rules/testing.md` | Rule | Automated-testing standards and quality invariants |
| Testing | `skills/generate-tests/SKILL.md` | Skill | Test-design, generation, verification, and diagnosis workflow |
| Testing | `commands/generate-tests.md` | Command | Start automated-test creation or modification |
| Testing | `agents/test-engineer.md` | Agent | Own testing specialization, evidence discipline, and scope boundaries |
| Review | `rules/code-review.md` | Rule | Advisory/gate profiles, calibrated findings, documentation drift and evidence-driven Review policy |
| Review | `rules/high-risk-patterns.md` | Rule | Eight source-grounded risk counterexamples used as investigation heuristics |
| Review | `skills/review-change/SKILL.md` | Skill | Native review of a complete diff with context, coverage, risk, optional helpers, and evidence |
| Review | `skills/coordinate-review-team/SKILL.md` | Skill | Risk-based Agent Team coordination, peer messaging, challenge routing, verification and native fallback |
| Review | `skills/verify-findings/SKILL.md` | Skill | Falsification, verification, deduplication, and triage of candidate findings |
| Review | `commands/review-code.md` | Command | Start read-only Code Review with an explicit advisory or attested gate profile |
| Review | `agents/code-reviewer.md` | Agent | Lead scoped reviews, select specialists, coordinate team exchanges and issue one evidence-backed verdict |
| Review | `agents/specification-reviewer.md` | Agent | Investigate specification and contract compliance |
| Review | `agents/correctness-reviewer.md` | Agent | Investigate behavioral correctness and regressions |
| Review | `agents/security-reviewer.md` | Agent | Investigate security and privacy boundaries |
| Review | `agents/reliability-reviewer.md` | Agent | Investigate data integrity, concurrency and resilience |
| Review | `agents/testing-reviewer.md` | Agent | Investigate assertion and test/CI evidence adequacy |
| Review | `agents/architecture-reviewer.md` | Agent | Investigate architectural decisions, domain/module boundaries, coupling and system-level quality risks |
| Review | `agents/finding-verifier.md` | Agent | Independently falsify candidate findings and challenge peer conclusions |
| Git | `rules/git.md` | Rule | Repository-state, history, synchronization, worktree, composition, remote safety, and commit-safety verification gates |
| Git | `rules/gitflow.md` | Rule | Gitflow applicability and branch-lifecycle invariants |
| Git | `rules/semantic-commit.md` | Rule | Commit semantics, message structure, and atomicity invariants |
| Git | `rules/semantic-version.md` | Rule | Semantic-version compatibility and increment invariants |
| Git | `rules/pull-request.md` | Rule | PR boundary, reviewability, decomposition, template, description, readiness, traceability, and remote-creation invariants |
| Git | `skills/create-semantic-commits/SKILL.md` | Skill | Atomic staging, verification, message derivation, commit creation, and post-check workflow |
| Git | `skills/determine-semantic-version/SKILL.md` | Skill | Compatibility analysis, version-policy evaluation, and evidence-backed semantic-version recommendation |
| Git | `skills/manage-branch-work/SKILL.md` | Skill | Branch, synchronization, integration, and worktree decision and verification workflow |
| Git | `skills/resolve-merge-conflicts/SKILL.md` | Skill | Three-way intent reconstruction, reconciliation, authorized patching and integrated-behavior verification |
| Git | `skills/manage-pull-request/SKILL.md` | Skill | Plan, prepare, and explicitly create coherent pull requests with scoped authorization |
| Git | `commands/commit.md` | Command | Start explicitly requested semantic commit creation |
| Git | `commands/determine-semantic-version.md` | Command | Start semantic-version analysis without release mutation |
| Git | `commands/plan-pull-requests.md` | Command | Plan coherent PR boundaries without repository mutation |
| Git | `commands/prepare-pull-request.md` | Command | Inspect the final change and prepare a truthful PR without remote mutation |
| Git | `commands/resolve-conflicts.md` | Command | Begin read-only conflict diagnosis or explicitly authorized scoped application |
| Git | `commands/create-pull-request.md` | Command | Create an authorized remote PR, including only required first-time non-force publication of its unpublished source branch |
| Git | `agents/git-engineer.md` | Agent | Own Git specialization, evidence discipline, operation routing, and boundaries |
| Cross-context | `contracts/outcome-evidence.md` | Contract | Optional post-delivery outcome observations and feedback |
| Cross-context | `contracts/design-evidence.md` | Contract | Portable technical design decisions and handoff to Implementation |
| Cross-context | `contracts/design-plan.md` | Contract | Durable cross-context execution baseline, composed by Delivery with specialist ownership and human approval |
| Cross-context | `contracts/debugging-evidence.md` | Contract | Portable causal findings, provenance, uncertainty and next owner |
| Cross-context | `contracts/review-evidence.md` | Contract | Portable advisory/gate Code Review evidence and pre-PR eligibility semantics |
| Cross-context | `contracts/review-specialist-evidence.md` | Contract | Self-contained specialist and verifier evidence |
| Cross-context | `contracts/requirements.md` | Contract | Neutral elicitation and requirement-definition handoff semantics |
| Cross-context | `contracts/work-item.md` | Contract | Neutral planning-item handoff semantics |
| Cross-context | `contracts/backlog-publication.md` | Contract | Vendor-neutral publication preview, batch authorization, and observed external tracker effect semantics |
| Cross-context | `contracts/test-basis.md` | Contract | Optional portable Scenario Set and behavioral evidence handoff for Testing |
| Cross-context | `contracts/test-evidence.md` | Contract | Scenario-to-automation coverage and verification evidence |

## Dependency Direction

Within a context, use this direction:

```text
Command ──► Agent ──► Skill ──► Rule
   │          │          │
   └──────────┴──────────┴──► Contract
```

Additional rules:

* Rules may reference other rules in the same context when one rule set refines another.
* Skills may depend on rules and contracts, but not on commands.
* A skill may invoke another skill in the same context when the nested capability is independently reusable, its procedure is not duplicated, and the dependency remains acyclic.
* Agents may depend on rules, skills, and contracts, but not on commands.
* Commands may select agents and skills and reference rules or contracts, but remain thin. A composite command may route between existing capabilities to fulfill its invocation, but does not own their internal workflows.
* Agents own dynamic specialist-level orchestration and handoffs; the command chooses the invoked capability, not the implementation of its procedure.
* Commands define the authorization granted by invocation; authorization does not silently expand to adjacent mutations or downstream operations.
* Contracts must not depend on a context implementation.
* Debugging can investigate observed technical failures for other contexts via neutral evidence; it is not a mandatory SDLC stage and cannot authorize fixes, stakeholder decisions or Review verdicts.
* A context must not invoke another context's internal agent or skill merely to obtain data.
* Cross-context integration should pass semantic evidence through contracts or explicit inputs.
* Cross-context agent or skill composition is allowed only when the invoked workflow explicitly spans those contexts. Data acquisition alone is not sufficient justification for cross-context orchestration.
* Git and Testing must remain independently usable when Requirements artifacts are absent.
* Requirements must remain independently usable when no repository exists.
* Vendor adapters may depend on canonical artifacts; canonical artifacts never depend on a vendor adapter.

## Authorization Policy and Runtime Enforcement

A Command declares **canonical authorization policy** for an invocation. Its Markdown text does not, by itself, enforce a security boundary or prevent an agent from invoking a tool with broader permissions.

Platform adapters and runtimes are responsible for enforcing the declared scope at the actual side-effect boundary, when the platform supports such controls:

* Expose only the tools/capabilities required for the authorized operation, with scoped credentials and resource permissions where possible.
* Apply tool-level policy checks and approvals **before** sensitive or irreversible actions; do not rely only on agent instructions or output checks.
* Treat authority as operation-specific: an explicit request to create a remote PR may include only the necessary first-time non-force publication of its exact unpublished source branch to the verified hosting remote when not prohibited. It does not authorize updating existing remote refs, force-push, changing remote/fork or protected/default branches, merging, auto-merge, release, or deployment. Implementation or a target-stage label alone does not grant publication permission.
* Deny or pause out-of-scope operations rather than inferring authorization from an adjacent action.
* Report which restrictions are technically enforced and which are only instruction-level policy. When enforcement is unavailable, do not represent Markdown instructions as a security control; use an external approval/control or withhold the sensitive capability.

An adapter's inability to enforce a control never expands canonical authorization. Runtime enforcement is a deployment responsibility, not a new canonical artifact type.

### Entry-Point Invariance and Cross-Invocation Continuity

Mandatory guarantees belong to their owning capability, not to the invocation
path. A standalone Command and a composed Delivery workflow apply the same
authorization, verification and publication gates to the same operation.
Delivery is not a required intermediary for independently usable Git operations.

When switching Command, Agent, session or runtime, reconcile relevant available
evidence, source and repository identities, scope, current authorization, prior
restrictions, unresolved blockers, applicable shared bounds and external effects.
Do not discard current evidence or reset a blocker/bound merely because the
entry point changes. A later explicit instruction may resolve a prior restriction
only within its actual scope; changing entry points grants no authority. If
history is unavailable, reconstruct only the evidence necessary for the current
authorized operation, and block any material unknown. No mandatory persistent
session or new global contract is implied.

## Evaluation Methodology

The [evaluation principles](evals/README.md) define how to assess toolkit claims and distinguish documented guidance, structural validation, observed agent behavior, and technically enforced safeguards. They belong to the evaluation layer, **not** to a new canonical Rule, agent responsibility, approval gate, or authority source. Context-owned rules and host permissions remain decisive; behavioral conclusions require actual execution evidence.

## Behavioral Scenario Traceability

When scenarios are first-class behavioral knowledge, preserve semantic identity across contexts:

```text
Requirement / Rule / Use Case / Slice
                │
                ▼
          Scenario Set
                │
        ┌───────┴────────┐
        ▼                ▼
     Examples       Counterexamples
        │                │
        └───────┬────────┘
                ▼
          Test Basis
                │
                ▼
         Automated Tests
                │
                ▼
          Test Evidence
```

`scenario_id` belongs to the semantic Scenario Set. It must not be replaced by a Gherkin title, test method, filename, test-management identifier, or other adapter-specific identity.

`contracts/test-basis.md` carries the portable Scenario Set into Testing. `contracts/test-evidence.md` records scenario-to-automation and verification relationships without mutating upstream requirement semantics.

Scenario, Example, and Automated Test are distinct concepts. The architecture permits one-to-many and many-to-one traceability where the relationship is explicit.

## State Models

Operational state machines belong in skills when they describe how a reusable task progresses.

Agents may contain a routing state model when it represents specialist-level orchestration rather than a reusable task procedure.

Rules remain authoritative for constraints even when a state graph exists.

Iterative or mutating skills should state explicit preconditions and stop conditions when continued execution could otherwise require guessing, unsafe mutation, out-of-scope work, or unproductive retries.

A workflow may diagnose an out-of-scope defect without gaining authority to mutate the affected artifact. Mutation authority comes from the invoked command or separate explicit authorization.

## SDLC Coverage, Reversibility, and Outcome Evidence

Use the software development lifecycle (SDLC) as a **coverage model**, not a mandatory sequential ceremony or a replacement for context ownership. Requirements owns business and specification knowledge; Design and Implementation own their respective future engineering responsibilities; Testing owns test engineering; Review owns the separate assessment and verdict; Git owns repository integration. Deployment, operations, and business-outcome evidence require explicit owners and authorization when those capabilities exist.

Specification validated, design ready, slice implemented, verification passed, review passed, PR ready, deployed, accepted, and outcome demonstrated are **distinct evidence claims**. Do not infer deployment, acceptance, or outcome from a commit, test, review verdict, or PR. An unavailable operational result is pending or unknown, not a successful outcome.

Prefer small, coherent, independently verifiable changes with a feasible reversal strategy. Evaluate reversibility against **runtime effects**, not merely the ability to revert a Git commit. For material effects on external systems, durable data, migrations, financial state, or irreversible actions, identify safe rollback, forward fix, compensation, reconciliation, or recovery as appropriate. Never claim that rewinding code undoes effects already performed. Preserve integration safety after each increment and identify residual risk when direct reversal is impossible.

## Controlled Iteration and Recovery

### Agent Loop Execution Model

Agent Toolkit adopts the Agent Loop as the conceptual model for iterative agent
execution: assess the authorized objective, relevant context and current state;
select a permitted action or a terminal decision; observe actual results;
reconcile evidence; and continue only while justified.

Distinguish three execution responsibilities, not mandatory nested layers:

| Loop | Owner | Responsibility |
| --- | --- | --- |
| Native Agent Loop (L1) | Host/runtime | Model invocation, tool execution, session lifecycle and actual technical limits, isolation and permissions where supported. |
| Specialized Workflow Loop (L2) | Skill | Context-owned engineering procedures, verification, operational state transitions and stopping decisions under the applicable Rules. |
| Agent Orchestration Loop (L3) | Agent | Select and route specialists, coordinate handoffs and reconcile results; concrete coordination procedures remain Skill-owned. |

A focused Skill can execute directly in a native host loop without an
orchestration Agent. Delegation, isolation, persistence and parallel execution
are not universal runtime capabilities. The categories do not prescribe a
particular orchestration topology, API, model or tool protocol.

Rules own invariants; Commands define invocation and operation-specific
authorization; Contracts carry evidence. Hosts enforce actual permissions and
technical budgets where supported. Optional adapters may supply capabilities
such as retrieval, checkpoint persistence and isolated execution; none acquires
authority or becomes a standalone universal loop engine. Semantic completion
remains owned by the applicable engineering context, not the runtime.

### Evidence-Driven Adaptive Execution (ReAct)

Agent Toolkit adopts [ReAct (Reasoning and Acting)](https://arxiv.org/abs/2210.03629)
(Yao et al., ICLR 2023) as a foundational pattern for adaptive agent execution:
interleave decision-making and environment interaction, using actual observations
rather than a fixed plan alone to inform subsequent decisions. The safeguards
below are toolkit-specific engineering constraints, not guarantees of ReAct.

SDLC defines lifecycle coverage; SDD defines conformance to accepted specifications;
PDCA supports control and improvement; TDD supplies a specialized test-feedback
loop. Context engineering supplies relevant, attributable context; loop engineering
controls iteration, progress and recovery. ReAct describes adaptive interaction
within the Agent Loop, not a competing lifecycle or new execution engine.
Completeness by composition does not imply that any one agent owns all decisions.

### Composition Integrity

Completeness and Integrity by Composition means that material concerns are
covered and the combined result is coherent and sufficient for its declared
purpose. The existing owner of each handoff reconciles four dimensions:

* **Capability integrity:** select only relevant capabilities; preserve distinct
  responsibilities, authorized scope, entry-point invariance and bounded work.
* **Knowledge integrity:** select applicable engineering knowledge at the owning
  context; respect source precedence and do not confuse a heuristic with policy.
* **Evidence integrity:** retain traceable source, revision, execution identity,
  applicability, limitations and counterevidence; revalidate dependent claims
  when premises change and preserve unaffected evidence that remains valid.
* **Guarantee integrity:** assess compatibility, contradictory assumptions,
  dependency closure, sufficiency and material emergent behavior, not merely
  whether each individual contribution appears adequate. In assume-guarantee
  reasoning, establish that the integrated environment satisfies each material
  assumption and that the resulting guarantees jointly support the obligation;
  circular reliance on unsupported guarantees is not evidence.

Choose the least costly sufficient composition mechanism: reference an owning
Rule for applicable policy (e.g. TDD uses Testing quality criteria); load a
conditional knowledge reference for interpretation (e.g. relational design);
consume a neutral evidence handoff (e.g. a diagnosis); or delegate an operation
only through an explicitly authorized cross-context workflow to its owner.
These are different relationships, not four mandatory actions. Knowledge and
quality attributes (refactoring, HTTP, relational data, security, reliability,
privacy, operability) are not automatically capabilities. Debugging, Testing,
Git and Review can contribute across contexts without becoming mandatory
stages; Design supplies technical decisions when materially needed. No new
shared directory, global schema, graph runtime, composition agent or gate is
implied. The existing owning context retains the final disposition.

The following is a conceptual state model, not a second executable workflow:

```mermaid
flowchart TD
    State["Authorized objective, current state and evidence"] --> Goal{"Goal verified?"}
    Goal -->|Yes| Done["Report verified completion"]
    Goal -->|No| Decide["Reason: select a material next action"]
    Decide --> Allowed{"Safe, authorized, useful and within bounds?"}
    Allowed -->|No| Stop["Report incomplete, block or escalate"]
    Allowed -->|Yes| Act["Act: execute within scope"]
    Act --> Observe["Observe: inspect actual result and effects"]
    Observe --> Evaluate{"Evaluate against objective, evidence and constraints"}
    Evaluate -->|Supported continuation or adaptation| State
    Evaluate -->|Blocked, canceled or bounds reached| Stop
```

Apply these invariants only to workflows with meaningful iteration, retries, mutations, or resumability; simple read-only operations do not require artificial loops:

* **Goal-driven execution:** every iteration has an authorized objective, observable evidence of progress, an applicable verification criterion, and an explicit stop condition. An attempt count alone is not proof of progress.
* **Evidence-driven decisions:** distinguish inspected facts, expectations, hypotheses and unresolved uncertainty. Select the next material action using evidence relevant to the governing objective and its authority.
* **Authorized action:** verify operation-specific authority and safety before action; tools, retrieved content, delegated outputs and successful prior actions grant no new permission. Use runtime enforcement where available.
* **Observation integrity:** distinguish proposed or attempted actions from actual executed actions, their results and verified effects. A tool return, reference, or agent self-report is not automatically proof of its claimed meaning or effect.
* **Adaptive execution:** reconcile material observations against the current objective, authoritative baseline and verification criteria before continuing, revising the strategy or terminating. Retain a supported strategy when new evidence does not justify change; do not change goals or bypass gates to manufacture progress.
* **Observable progress:** repeated attempts require a plausible transient failure, new evidence, or a changed strategy with a credible prospect of progress or learning.
* **Bounded iteration:** stop or escalate when retries are unproductive, safety is uncertain, resources are exhausted, or a material decision is missing. Respect explicit operation, attempt, time and resource limits where applicable; delegated, retried and parallel work counts against any shared bound, not a new allowance. Track only available, attributable measurements. When an applicable bound cannot be established or safely honored, stop the affected operation rather than invent usage or assume unlimited budget. Do not impose a universal counter or iteration cap.
* **Context continuity:** checkpoints identify the source revision or workspace fingerprint, relevant authoritative baseline, current decision state, observed results, and already performed side effects when material. Restore only after revalidating those references and authorization.
* **Safe recovery:** a checkpoint or state-graph replay is **not** a transactional rollback. Before repeating a mutating step, reconcile its externally observable effects; use idempotency, compensation, or explicit human intervention as required by risk.
* **Verified completion:** avoid automatic self-approval, speculative requirement edits to make checks pass, and unbounded review/fix/review loops. Code Review remains separately owned and must examine the final relevant revision. A tool return, specialist completion, final model response, timeout or session termination does not prove the engineering goal. Report actual supported progress and remaining obligations using context-owned statuses; a blocked, exhausted, canceled or escalated operation is not a success. On cancellation cease new work, request cancellation of in-flight work if supported and authorized, and preserve known and uncertain effects for authorized reconciliation. If the host terminates before a report is possible, the available trace is incomplete evidence, not a synthesized successful report.

Rules own context-specific invariants, Skills own their concrete iteration/recovery procedures, Agents own specialist routing, Commands own invocation authorization, and runtimes enforce tool permissions where supported. Existing Contracts preserve material evidence and their own status semantics; no universal execution record, verdict enum, runtime dependency or new gate is required. Material decisions, concise rationale, performed actions, attributable observations, and uncertainty suffice; private reasoning traces are not required. Load and retain only what the decision and safety obligations require.

## Adaptive Problem Solving

Select problem-solving strategies according to the engineering objective,
available evidence, uncertainty, dependencies, reversibility, and consequence:

* **Direct execution:** prefer an established, sufficiently supported solution
  when further deliberation would not materially improve the result.
* **Evidence-based structured reasoning (CoT-inspired):** connect authoritative
  sources, assumptions, observations, decisions and consequences through concise,
  verifiable rationale, not private reasoning traces.
* **Structured decomposition (SoT-inspired):** identify relevant concerns and
  dependencies before expansion; investigate separable concerns independently
  when useful and reconcile shared assumptions, obligations and interactions.
* **Bounded alternative exploration (ToT-inspired):** explore materially
  distinct options or hypotheses when uncertainty warrants it; distinguish hard
  constraints from trade-offs, preserve unresolved paths, and reconsider
  affected choices when evidence changes their premises.
* **Graph-based synthesis and reconciliation (GoT-inspired):** when material
  concerns have shared premises, evidence or obligations, relate and combine
  supported intermediate results; inspect their interactions, preserve unresolved
  contradictions, and re-evaluate dependent conclusions when a premise changes.
  Preserve applicable unaffected evidence. Distinguish dependency, support,
  contradiction, realization and impact; adjacency alone establishes neither
  causality nor authority. Use only the smallest sufficient transient working
  state; no graph representation or persistence is mandatory.
* **Evidence-driven interaction (ReAct):** obtain authorized observations and
  adapt the next material action through the existing Agent Loop.

These are complementary strategies, not mandatory stages, modes, roles or
execution engines. Requirements' decision frontier explores conditional
questions without deciding stakeholder intent; Design compares and falsifies
technical alternatives; Debugging investigates causal hypotheses; Review
reconciles evidence across concerns. Execution planning composes the existing
[Design Plan Contract](contracts/design-plan.md) dimensions without creating a
second planning authority. The owning context remains responsible for the
coherence and sufficiency of its handoff. Apply the existing iteration,
authorization, verification and safe parallel work constraints; exploration
cannot grant permission or bypass approval and change control. Cycles in
investigation or refinement do not authorize cyclic execution dependencies,
reopening unaffected decisions, or indefinite iteration.

The conceptual foundations are [Chain-of-Thought (Wei et al., 2022)](https://arxiv.org/abs/2201.11903),
[Skeleton-of-Thought (Ning et al., 2024)](https://arxiv.org/abs/2307.15337)
[Tree of Thoughts (Yao et al., 2023)](https://arxiv.org/abs/2305.10601)
and [Graph of Thoughts (Besta et al., 2024)](https://arxiv.org/abs/2308.09687),
alongside ReAct. This is an engineering adaptation, not a claim of implementing
their formal algorithms or reproducing their experimental results.

## Safe Parallel Work

Parallelize only activities whose required inputs and decisions are sufficiently stable and whose outputs can be reconciled without violating shared contracts, authorization, repository state, or external effects. Prefer serial execution when the coordination cost or interference risk is greater than the expected benefit.

Parallel investigators may share immutable, versioned evidence; mutating workers require suitable isolation (for example separate worktrees or environments), unambiguous ownership, and an explicit integration point. Revalidate evidence after upstream changes; stale branch, test, or review results cannot support a later gate without reconciliation. Synchronization and final verdicts belong to the responsible workflow owner, not to a new universal parallelism context.

## Change Boundary and Knowledge Batches

Requirements distinguishes three related boundaries:

* **Work Scope** — the broader organizational/change work under consideration.
* **Product Boundary** — what responsibility belongs to the product/software versus its environment.
* **Change Boundary** — what a specific bounded change intends to alter, preserve, exclude, or defer.

A Change Boundary may carry its objective, included/excluded/deferred semantics, affected requirements/rules/scenarios, critical guarantees, dependencies, unresolved scope decisions, and expected state after the bounded change.

Scope discovered during elicitation, definition, or planning is not automatically approved scope. Material expansion or narrowing requires an explicit scope decision; related independent needs remain separate change candidates unless authority expands the boundary; missing critical guarantees must be resolved or block the affected slice.

Requirements work should proceed in the smallest coherent **knowledge batch** that can safely support the next material decision or handoff. This is a requirements analogue of small-batch flow, not a request to fragment semantically coupled rules, scenarios, constraints, or guarantees.

Lifecycle claims remain distinct:

```text
elicitation sufficient
        ≠
requirements specified
        ≠
requirements validated
        ≠
planning ready
        ≠
work item ready
        ≠
slice implemented
        ≠
slice accepted
        ≠
outcome demonstrated
```

Requirements may preserve downstream state references for traceability, but it must not infer those states without evidence.

Local requirements templates, schemas, and notations are representation constraints. They may shape how knowledge is expressed, but they do not redefine canonical semantics or make template completion equivalent to requirements completeness.

## Requirements Tailoring

Requirements work follows the principle **just enough requirements, with sufficient rigor for the risk**.

The Requirements context distinguishes `lightweight`, `standard`, and `high-assurance` rigor when classification is useful. Rigor changes the amount of evidence, validation, traceability, examples, review, and change discipline required; it does not create a mandatory document checklist.

Knowledge concerns are conditional. Missing documentation is not equivalent to missing knowledge, and a concern is not `N/A` merely because its preferred artifact is absent.

## Ambiguity

Use semantic states rather than numeric confidence:

* `sufficient`
* `needs-revision`
* `needs-clarification`
* `blocked`

Ask only when ambiguity can materially change semantics, scope, acceptance, behavior, compatibility, security, or the resulting operation.

## Naming

* Context names are stable engineering nouns: `requirements`, `design`, `debugging`, `implementation`, `delivery`, `testing`, `review`, `git`.
* Rule filenames name the governed concern.
* Skill directories name the reusable capability.
* Command names use a clear verb-object engineering intent and should remain understandable when surfaced outside their physical context. The context namespace may remove redundancy only when the remaining name stays unambiguous.
* Agent filenames name the specialist role.
* Contract filenames name the semantic handoff, not a workflow.

## Skill Format and Portability

Canonical Skills are stored at `contexts/<context>/skills/<capability>/SKILL.md` and follow the [Agent Skills specification](https://agentskills.io/specification). The file starts with YAML frontmatter:

* `name` matches the capability directory: lowercase letters, digits, and hyphens.
* `description` says what the skill does and when to use it. Hosts compare the request with this field and load the body only when it matches, or when the user invokes the skill by name.

The body states the procedure once, as a diagram under Workflow or in a State Model explicitly referenced from Workflow. Supporting prose and tables may define conditional selection or evidence criteria, but must not duplicate the diagram as a second numbered procedure. A decision node names the Rule section that owns its invariant without restating the policy. Foundational Guidance stays in the owning Rule. Do not add provider metadata such as model, reasoning effort, or tool allowlists to canonical frontmatter.

A host install path, such as `.claude/skills/` or `.agents/skills/`, may symlink or copy the canonical file. That installation is not a second source of truth.

## Command Terminology

A Toolkit **Command** is an explicit invocation artifact, not necessarily a mutating operation in Command–Query Separation (CQS), nor an implementation of the GoF Command pattern. A read-only invocation such as `/git/determine-semantic-version` is still a Toolkit Command.

## Command Shape

Commands should use a consistent editorial shape:

```text
# <Command>

## Intent
## Invocation
## Uses
## Inputs
## Output
## Boundary
```

Commands remain thin. `Invocation` defines what the call authorizes; `Boundary` defines what it does not authorize or what must be escalated.

## Accepted Decisions

1. Physical organization is context-first; conceptual ownership remains Rule × Skill × Command × Agent.
2. Requirements is split into Elicitor, Specifier, and Backlog Planner because discovery, formal semantics, and work decomposition have different evidence and failure modes.
3. Requirements rigor is tailored to risk and uncertainty; the framework optimizes knowledge sufficiency rather than artifact count.
4. Elicitation and specification share `contracts/requirements.md` to preserve semantic continuity without creating a workflow-specific mega-contract.
5. Example discovery belongs to Requirements and may hand a portable Scenario Set and semantic evidence to Testing through `contracts/test-basis.md` without invoking Testing internals.
6. Stable scenario identity is preserved across Requirements, planning, Testing, and adapter representations; execution coverage is reported separately through `contracts/test-evidence.md`.
7. Backlog creation and refinement are two invocation modes of one backlog-planning capability.
8. Testing consumes requirements-derived evidence optionally through `contracts/test-basis.md` and never requires Requirements workflows.
9. Git consumes planning intent only as optional evidence and never treats it as stronger than repository state.
10. Detailed atomic commit execution lives in a dedicated skill.
11. Reusable branch/integration/worktree and semantic-version decision procedures live in dedicated skills. Merge-conflict semantic reconciliation has a dedicated Git skill; the existing Git Engineer coordinates it.
12. Semantic-version analysis has a public command because it has a clear user-facing intent and a non-mutating authorization boundary.
13. Contracts exist because contexts exchange semantics. They remain neutral schemas rather than a new artifact category.
14. A generic `shared/` directory is intentionally avoided.
15. `/requirements/specify-and-plan-change` is the optional composite Requirements entry point for feature, defect, migration, regulatory, operational, or other change contexts; it routes existing capabilities and does not create a second source of requirement semantics.
16. Requirements may establish a Change Boundary distinct from Work Scope and Product Boundary, reconcile material scope drift explicitly, work in next-decision-oriented knowledge batches, preserve local representation conventions without confusing them with semantics, and keep lifecycle/completion states distinct.
17. Pull-request work is owned by Git as a review/integration concern: durable PR policy lives in `rules/pull-request.md`, reusable plan/prepare/create procedure lives in `skills/manage-pull-request/SKILL.md`, and separate commands preserve different authorization levels. Implementation remains outside Git.

18. Code Review is a separate, read-only context. It operates natively without required providers/adapters; OCR and similar helpers are optional. Requirements, Testing, and Git retain their own authority.
19. Completed Code Review, applicable tests, and lint are distinct **pre-creation prerequisites for every remote PR, including Draft**. Git initiates Review when the evidence is missing and consumes `contracts/review-evidence.md` without performing Review internals. The portable advisory review record is distinct from a protected independent gate claim. Enforcing publication requires runtime/CI controls; Markdown alone cannot block bypassing clients.
20. Review uses an optional risk-driven Agent Team, with the Code Review Lead coordinating specialist-to-specialist evidence exchange and independent falsification. R2/R3 favor relevant collaborative specialists where runtime support exists; native-solo and lead-relayed fallback remain valid. Provider-specific team orchestration is a runtime responsibility, not a requirement for canonical review.
21. One fact has one owner. A command states the authorization and points at the skill. An agent routes to the skill. The skill diagram names the rule section for each decision. The rule owns the invariant and its Foundational Guidance. The contract owns the evidence shape.

22. Agent Loop is the conceptual execution model and ReAct is the architectural foundation for evidence-driven adaptive interaction within it; context-owned procedures, authorization, verification and handoffs remain authoritative. No standalone loop capability or runtime is required. See [Controlled Iteration and Recovery](#controlled-iteration-and-recovery).

23. Entry-point invariance preserves the owning capability's gates and current evidence across invocations without mandatory Delivery mediation or persistence. See [Entry-Point Invariance and Cross-Invocation Continuity](#entry-point-invariance-and-cross-invocation-continuity).

## Framework Scope Roadmap

This foundation intentionally does not absorb every discipline into Requirements.

Future **Product Discovery** responsibility should own opportunity framing, user/customer discovery, current-work understanding, Impact Mapping, solution hypotheses, Valuable/Usable/Feasible evaluation, product prototypes/experiments, and validated learning. Requirements may preserve Need, Goals, constraints, candidate solutions, and evidence without becoming the owner of the full Product Discovery discipline.

Future **Lean / Delivery Flow** responsibility should make small batches, WIP, queue time, handoffs, feedback delay, flow efficiency, team empowerment, built-in integrity, and whole-system optimization explicit when the delivery system needs those controls.

Architecture/Design should later own design operationalization, DDD tactical design, architectural trade-offs, Use-Case Realization, and ADR workflows. Release Evidence and Solution/Outcome Evaluation should remain separate downstream responsibilities.

## Deferred Candidates

The following do not currently require first-class commands:

* parallel worktree preparation;
* merge/rebase orchestration;
* repository-composition selection.

Promote one to a command only when there is a clear user-facing invocation intent. Reusable internal procedures may remain skills without public command entry points.

## Portable Review Execution

Review uses **prepare → scoped investigation → validate evidence**, preserving the same frozen head/base or workspace snapshot, complete file inventory, and risk classification. Neither optional OCR discovery nor agent orchestration reduces native coverage. The [Review runtime guide](adapters/review/README.md) owns CLI flags, aliases, adapter behavior, and provider-specific execution details.

## Advisory and Gate Review Semantics

Canonical `contexts/review/rules/code-review.md` owns the two review
profiles and calibrated finding policy. A complete, current `advisory` PASS
may satisfy the **portable** pre-publication review floor (ready or Draft),
but it is not evidence of reviewer independence or a signed gate claim.
`gate` additionally requires independently executed review and protected,
externally verified attestation in the configured runtime. The **optional**
GitHub guarded adapter deliberately requires signed `review_profile=gate`
for both ready and Draft publication and rejects unsigned/advisory evidence;
this stronger deployment requirement does not change the canonical profile
definitions or constrain unrelated GitHub clients.

`contracts/review-evidence.md` defines portable `review_profile`, optional
`likelihood`, `origin`, `lead_confirmed`, and pinned
`external_evidence[]`. Source-based falsification prompts live **only** in
`contexts/review/rules/high-risk-patterns.md`, referenced by specialist
agents rather than copied into their prompts. Repository-owned, versioned
conventions can be discovered from existing project documentation; no
specific IDE format, tracker, provider, model or execution engine is required.

## Documentation Consistency in Code Review

The Review Rule is the sole normative source for documentation drift:
the Lead examines relevant documentation (including unchanged files) against
the actual code and applicable contracts. The existing specification and
architecture agents may contribute; no separate documentation agent or
platform-dependent review concern is created. The review skill performs
the bounded inspection and the evidence contract optionally records
`documentation_assessment`. Missing, obsolete, contradictory, ambiguous
or duplicated knowledge becomes a finding only with relevant observed impact,
not by checklist matching. The signed Git gate, reviewer independence and
risk-proportionate review policies are unchanged.
