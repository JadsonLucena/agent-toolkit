# Architecture

This document defines the canonical structure and responsibility boundaries of EngCraft.

## Canonical Structure

The directory conventions below describe **where** capabilities belong; they
are not a second file-by-file inventory. The [Artifact Matrix](docs/artifact-inventory.md)
is the **exhaustive canonical inventory** of Rules, Skills, Commands, Agents,
and Contracts. `scripts/engcraft_lint.py` reconciles that matrix with the
repository filesystem and checks optional integration manifests against those canonical sources. Supporting Skill `references/` and Review `templates/`
are intentionally noncanonical and remain under their owning context.

```text
contexts/
  <context>/                       # requirements, design, debugging, security,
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

Canonical Rules, Skills, Commands, Agents and Contracts remain usable without provider-specific adapters. Optional [integrations](docs/integrations.md) consume canonical sources; neither registration nor an adapter defines new authority or proves host discovery or enforcement.

The [integration guides](docs/integrations.md) own host-specific details and version constraints. Host APIs must actually implement isolation, peer messaging, remote effects and protected policy checks; Markdown cannot do so. Optional hints never reduce required native review coverage. On failure, fall back only when the relevant evidence and operation remain safely verifiable.

Bundled third-party security guidance under `.agents/skills/security-audit/` is an **explicitly approved external skill**, not another canonical agent, rule, or source of policy. Its pinned Skills CLI lock and read-only adapter are described in `adapters/security-audit/README.md`. Security and other authorized contexts may consume its selected references as conditional knowledge in guidance mode, without invoking the full audit workflow or acquiring new authority. Design owns technical decisions and intended assurance; Review owns independent source investigation and the Code Review Lead retains the verdict. Plugin manifests may expose this single noncanonical skill; availability of guidance does not prove host activation, coverage or verification.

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

## Discovery and routing metadata

Metadata identifies applicable capabilities; it is not policy, procedure, authorization, or proof of activation. Load the selected capability, mandatory applicable constraints and evidence before the protected decision; load conditional knowledge when materially relevant. A host may expose only metadata or truncate descriptions. See [contribution conventions](CONTRIBUTING.md#discovery-and-routing-metadata) and [routing evaluations](evals/routing/README.md) for authoring and observed-host assessment.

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
* Refactoring separates knowledge consultation (Rule/Reference; no execution), read-only specialist assessment, and bounded transformation within the already authorized Implementation lifecycle. `implement-slice` and `test-driven-development` declare the inner `apply-refactoring` execution edge in `## Composes`, outside internal `Uses`; the inner Skill must not invoke the outer lifecycle or TDD. For `Composes` declarations, the linter permits these exact execution edges and includes them in its cycle check; other existing authorized specialist handoffs remain subject to their owning policies. This lexical validation includes known outer entry-point references in the inner Skill, including relative links and agents; it does not infer arbitrary indirect calls from prose and is not runtime enforcement. A direct refactoring command selects the Refactoring Engineer, who composes the existing outer lifecycle for apply; assessment remains read-only. No new stage, approval or Git authority.
* Git and Testing must remain independently usable when Requirements artifacts are absent.
* Requirements must remain independently usable when no repository exists.
* Vendor adapters may depend on canonical artifacts; canonical artifacts never depend on a vendor adapter.

## Cross-cutting Security knowledge and collaboration

Security owns shared secure-development policy, advisory assessment, threat modeling and investigation knowledge. All contexts apply applicable security policy at their own protected decisions, including direct entry, with risk-proportional knowledge selection. No mandatory stage or universal subagent spawn. A link to a Rule/reference is knowledge consultation, not execution. The Security applicability clause in each non-Review context explicitly permits that context's owner to compose a bounded read-only Security specialist assessment when its existing authorized workflow materially needs it; no separate root Command is required. This is a narrow cross-context collaboration edge, not permission for arbitrary internal Skill calls. Use the host's actual specialist controls where supported, inherit a valid verified execution-scoped choice when one exists, or the reconciled no-override path under the [execution-preference contract](contracts/execution-preference.md), and constrain the assignment to the approved read scope. The Security Engineer may receive a source-bound question within this shared workflow and return optional `contracts/security-evidence.md` evidence; no dependency on caller internals, command invocation, recursive orchestration or authority expansion. The caller consumes the relevant evidence content under its own authority, reconciles stale sources and preserves material obligations in existing artifact references rather than duplicating reports. The [safe evidence inspection reference](contexts/security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) is a read-safety precondition before potentially sensitive reads, including initial reconnaissance and direct Skill entry, regardless of material security impact; host enforcement and actual execution must be distinguished from instructions. The caller retains artifact and decision ownership. Security Reviewer consumes shared knowledge under Review's frozen-scope and independence rules, not a second assessment or gate. The existing Lead remains the sole verdict authority. Security does not execute Ops; existing planning and delivery owners retain external prerequisites and closure semantics. Actual host capabilities and evidence determine delegation and fallback; static registration does not prove activation.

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

## Execution and Session Model Preference

An optional [native-only host resolution contract](adapters/execution/native-model-resolution.md):
trusted, fresh host capability snapshots are filtered against independent
evidence-backed task capability requirements; eligible candidates may be **requested** via
documented per-invocation host controls. Request, observed execution and
partial telemetry are distinct evidence states. A pure Claude Code Agent
parameter builder is provided, not a replacement runtime. No consumer or
global configuration mutation, Agent duplication, manifest override,
permission expansion or workaround for unsupported host behavior is allowed.

Optional [capability profiles](adapters/execution/README.md)
for deterministic, evidence-sensitive **recommendations** per task. The
reference JSON and pure resolver live in `adapters/execution/`, not in
canonical Agent frontmatter, Rules, or the approved Design Plan. Selecting a
qualitative tier/effort is not selecting, applying, or observing a host
model; actual host application requires independent runtime evidence. Review's existing R0–R3
activation and independence requirements remain separately authoritative.


Each independent root has a distinct execution identity. Apply the execution-preference contract: when a verified native control is applicable, use valid human consent or ask once for **automatic** or **preserve**; offer session scope only with verified host support. Otherwise keep settings, report the no-override fallback and do not invent consent or block independently authorized work merely to ask. Verified descendants/resumed work inherit valid choice or no-override path after reconciliation; if a control becomes applicable require valid choice before use. Missing or untrusted selection never authorizes dispatch. Direct Commands and eligible direct Skill invocations need no Delivery Coordinator; selecting a Skill never grants operation authority or inherits Command-only defaults.

The single canonical handoff, identity and fallback semantics are defined in [Execution and Session Model Selection Preference](contracts/execution-preference.md). This is mutable execution metadata, not part of the approved Design Plan digest or operation authority. Hosts control actual prompting and routing; unsupported hosts preserve settings and disclose the limitation. Provider-specific model and effort metadata must not be added to canonical frontmatter.

## Minimal Living Documentation

Consumer project documentation preserves useful knowledge across delivery and subsequent changes. Select the smallest coherent set of authoritative artifacts that serves material decisions, guarantees, consumers and maintenance needs. Reuse existing project conventions and sources rather than imposing names, directories, templates or document counts.

Before selecting or creating an artifact, discover applicable documentary conventions from project instructions, representative existing sources and their ownership, location (including authorized external knowledge stores), templates, naming, notation and access constraints. Use EngCraft preferences only where no adequate local convention governs. If a convention cannot preserve material meaning, surface the gap and propose a scoped adjustment rather than silently converting or duplicating the project corpus.

The following are conceptual families, not required files:

| Family | Knowledge responsibility |
|---|---|
| README / project overview | Purpose, entry points and essential usage |
| SRS / requirements specification | Business context, domain terms, rules, requirements, behavioral models, scenarios and fit criteria |
| SDD / software design description | Architecture, technical mechanisms, interactions, data/persistence, security and operational design |
| ADR / decision records | Significant technical decisions, alternatives, rationale, consequences and supersession |
| Native interface contracts | Machine-readable interface semantics, e.g. OpenAPI, AsyncAPI or project-native schemas |

Consolidate related knowledge where that reduces maintenance without obscuring meaning. Separate artifacts when authority, lifecycle, consumers, machine processing, complexity, regulation or operational use justify it. An executable scenario, generated view or existing source may supply equivalent knowledge; do not reproduce it merely to complete a template. Preserve a single semantic authority per obligation, with references rather than competing normative copies. A work item or execution plan is a delivery artifact, not automatically the durable source of project knowledge. Distinguish accepted intended behavior/design from observed implementation, integration and deployment.

Behavioral tests can serve as executable specifications within living documentation when they express observable guarantees and are traceable to supported behavior sources. Reference those specifications instead of duplicating examples; they do not replace authoritative business meaning, rationale or technical decisions. Testing owns test naming, independent oracles and discovery/verification; existing code and tests are not automatically evidence of accepted intent.

### Representation and retrieval

Prefer the representation that faithfully expresses the concern. Prefer diagrams over procedural lists for material relationships, decisions, workflows, state transitions, interactions and dependencies; prefer Mermaid for suitable textual diagrams when supported. Use native notations for contracts or where Mermaid cannot preserve semantics; respect applicable local conventions. Embed diagrams in their owning artifact unless independent use justifies separation. Complement diagrams with declarative prose, guards, exceptions, rationale, examples and constraints rather than restating every edge. Lists and checklists remain useful for simple linear steps and independent checks. A diagram is not proof or a reason to prescribe unnecessary agent reasoning steps. When transforming an existing representation, preserve normative strength, owners, gates, exceptions and stop conditions; verify syntax where supported and semantic consistency separately.

For decisions from a work item, discover its relevant authorized associations before judging sufficiency, even when its description appears complete. Use metadata for triage rather than evidence of content; distinguish a known reference from actual consultation or supported reuse of current evidence. Retrieve relevant sections and their material semantic dependencies at the point of need. Preserve identity, revision, scope, authority and unresolved conflicts in handoffs and compaction; expand retrieval when evidence is insufficient. No compulsory full-document loading, fixed retrieval quota, index, database or renderer. Context savings require measurement, not a claim based on format.

A consulted source may be reused within an execution only while the receiving context can actually access the relevant material and its scope, authority and freshness remain verifiable. A separate agent, compacted context or resumed session must receive or retrieve the necessary scoped evidence; a Markdown link does not load it. Recheck affected evidence after material changes and avoid repeating a verification only when its target, basis and validity are established. This is an instruction to reconcile evidence, not a host cache or a guarantee of token savings. The [Work Item Contract](contracts/work-item.md#planning-continuity) defines the planning projection; its source contracts retain authority.

### Preferred artifact formats

These are fallback preferences for new or appropriately extended artifacts, not mandatory files, templates, extensions or migrations. Discover applicable project conventions, consumer/tool compatibility and any required formal or native representation first. Semantic fidelity and applicable contracts take precedence; choose an alternative when the preferred representation cannot express the knowledge or is not supported.

| Knowledge or artifact | Preferred representation when applicable |
|---|---|
| SRS, use cases, SDD, ADR, README, runbooks and other textual documentation | Markdown (`.md`), with embedded models where useful |
| UML-like views, conceptual domain models, MER/ERD, architecture and workflows | Mermaid embedded in the owning Markdown artifact; standalone `.mmd` when independent consumption justifies it |
| Independently represented BDD scenarios | Gherkin (`.feature`) when adequate for the audience and semantics; reuse equivalent accepted scenarios or executable specifications |
| OpenAPI and AsyncAPI contracts | YAML (`.yaml`, or local `.yml`) when supported; JSON or the established native representation when appropriate |
| Formal models, data schemas and specialized contracts | Required native notation/format, e.g. BPMN (`.bpmn`), DMN (`.dmn`), JSON Schema (`.json`), Protobuf (`.proto`), Avro (`.avsc`), GraphQL (`.graphql`) or database-native schema/migrations |
| Source code and automated tests | Project language and tooling; apply Testing's existing executable specification file-naming policy for tests |

Markdown-first, Mermaid-first, Gherkin-first and YAML-first are conditional preferences, not a reason to convert existing sources, introduce a renderer, BDD runner or schema tooling, or create a second authoritative representation. Mermaid does not imply formal UML/BPMN/DMN conformance; preserve native models where their semantics or consumers require them. A `.feature` file does not imply executable automation. Preserve scenario identities across representations, and validate syntax, tool compatibility and semantic consistency separately where applicable.

### Lifecycle and authority

Requirements owns accepted business meaning; Design owns technical decisions; Implementation realizes authorized documentation changes alongside affected software; Testing owns observed verification; Review owns its existing consistency assessment and verdict; Delivery reconciles handoffs; backlog publication and Git retain their operation-specific gates. References and authorized snapshots may accompany work items; durable knowledge belongs in its authorized source, not necessarily in the tracker or repository. Evaluate documentary impact during the existing plan and reconcile it before technical completion. Preserve approved execution and publication boundaries; a document or attachment grants no execution authority. Do not add a separate Documentation stage, agent or approval gate.

## Evaluation Methodology

The [evaluation principles](evals/README.md) define how to assess EngCraft claims and distinguish documented guidance, structural validation, observed agent behavior, and technically enforced safeguards. They belong to the evaluation layer, **not** to a new canonical Rule, agent responsibility, approval gate, or authority source. Context-owned rules and host permissions remain decisive; behavioral conclusions require actual execution evidence.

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

EngCraft adopts the Agent Loop as the conceptual model for iterative agent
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

For optional delegation, weigh the additional evidence or expertise against
the cost of transferring and reconciling context. Pass the bounded objective,
authoritative references, constraints and completion criteria. Redirect work
when evidence changes the next decision. Preserve mandatory specialist and
Review obligations. Reports should support the next decision without imposing
a universal response format or additional queries.

Rules own invariants; Commands define invocation and operation-specific
authorization; Contracts carry evidence. Hosts enforce actual permissions and
technical budgets where supported. Optional adapters may supply capabilities
such as retrieval, checkpoint persistence and isolated execution; none acquires
authority or becomes a standalone universal loop engine. Semantic completion
remains owned by the applicable engineering context, not the runtime.

### Progressive Autonomy

When changing a workflow, consider who should make each decision. Permission
to gather evidence or analyze alternatives does not imply permission to
choose a product rule, change an approved design or publish an effect.
Keep operation authority, plan approval, verification and Review intact.

Within those bounds, let the owning Skill take the smallest useful next step.
Proceed on supported work, report a relevant internal adjustment without
asking for the same decision twice, or investigate a contradicted premise.
Route a material choice to its owner and pause dependent work. Stop on
cancellation or exhausted limits. Reconcile unknown effects before retrying.
Carry restrictions, evidence and remaining limits across handoffs and resume.

Across runs, maintainers can reduce optional supervision for a specific
decision class when comparable [evaluations](evals/README.md) show fewer
needless interruptions without missed interventions or weaker outcomes.
Recheck that a precedent still fits the current source, scope and risk.
Restore supervision on drift or regression. Approval frequency, model
capability and past success never grant authority. This principle adds no
runtime mode, persistent history requirement or approval gate.

### Evidence-Driven Adaptive Execution (ReAct)

EngCraft adopts [ReAct (Reasoning and Acting)](https://arxiv.org/abs/2210.03629)
(Yao et al., ICLR 2023) as a foundational pattern for adaptive agent execution:
interleave decision-making and environment interaction, using actual observations
rather than a fixed plan alone to inform subsequent decisions. The safeguards
below are EngCraft-specific engineering constraints, not guarantees of ReAct.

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
quality attributes (HTTP, relational data, security, reliability, privacy,
operability) are not automatically capabilities. Refactoring now owns specialist
structural knowledge and bounded assessment/transformation capabilities; Debugging,
Testing, Git, Refactoring and Review contribute across contexts without becoming
mandatory stages. Design retains material architecture decisions. No new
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

## Requirements boundaries and knowledge batches

The [Requirements Rule](contexts/requirements/rules/requirements.md) owns Change Boundary, scope drift, representation and completion-state semantics; [Tailoring](contexts/requirements/rules/tailoring.md) owns risk and knowledge batch sufficiency. [Requirements evidence](contracts/requirements.md) preserves these meanings across handoffs. Requirements does not infer downstream acceptance or authorize scope expansion.

## Command Terminology

An EngCraft **Command** is an explicit invocation artifact, not necessarily a mutating operation in Command–Query Separation (CQS), nor an implementation of the GoF Command pattern. A read-only invocation such as `/git/semver` is still an EngCraft Command.

## Context boundaries

Requirements separates discovery (Elicitor), formal semantics (Specifier), and planning (Backlog Planner) because their evidence and failure modes differ. Elicitation and specification share [Requirements evidence](contracts/requirements.md), not a workflow-specific mega-contract. Example discovery belongs to Requirements; Testing may consume its portable Scenario Set without invoking Requirements internals. Backlog creation and refinement are invocation modes of one planning capability. [Plan](contexts/requirements/commands/plan.md) is an optional composite entry point that routes existing capabilities without acquiring a second semantic authority.

[Delivery](contexts/delivery/commands/implement.md) stops at the requested milestone, at latest `pr-created`. Git confirms the remote identity, head/base and state of a new or equivalent PR. Delivery reconciles the applicable handoff and stops. Later CI, reviews, approvals, integration and outcome observation are outside this execution. Evidence of creation alone cannot close a Product Slice.

Git owns PR planning, preparation and creation as distinct authorization levels; Implementation is not part of Git. Atomic commit execution, branch/integration/worktree operations, semantic-version analysis, and conflict reconciliation have dedicated Skills coordinated by Git Engineer. Semantic-version analysis has a public, non-mutating command. Git consumes optional planning intent without overriding observed repository state. Git and Testing remain independently usable when Requirements artifacts are absent.

[Fix PR](contexts/git/commands/fix-pr.md) is a separate, on-demand Git entry point for an existing PR. The Git Engineer coordinates [hosted feedback](contexts/git/skills/handle-pr-feedback/SKILL.md) and owns remote effects. Review corroborates technical claims, Debugging investigates failures, Implementation owns authorized corrections and Testing verifies behavior. These bounded handoffs reuse existing evidence and authorization rules. Operational learning stays with Delivery. No creation path starts a watcher.

Review is a distinct read-only context. Its Lead coordinates risk-proportionate specialist investigation and falsification with native, relayed or direct collaboration as supported and permitted by policy. Requirements, Testing and Git retain their own authority. The separate review, checks and publication obligations apply at direct and composed entry points. See [Review boundaries](#review-boundaries).

Keep organization context-first and authority artifact-specific: one owner per fact. Commands declare authorization and point to Skills; Agents route and coordinate; Skills identify the applicable Rule at decisions; Rules own invariants; Contracts own evidence shape. No generic shared directory or universal orchestration layer is required. See [roadmap](docs/roadmap.md) for prospective responsibilities, not active policy.

## Review boundaries

[Code Review Rules](contexts/review/rules/code-review.md) own review profiles, documentation drift, risk, findings and verdict; [Review Change](contexts/review/skills/review-change/SKILL.md) owns preparation, scoped investigation and evidence validation. Optional discovery or orchestration does not reduce required native coverage. [Review Evidence](contracts/review-evidence.md) carries portable semantics; [PR policy](contexts/git/rules/pull-request.md) owns the pre-publication floor for ready and Draft. Integration-specific enforcement and tooling details belong in the [integration guides](docs/integrations.md). Source-based falsification prompts remain in [High-risk patterns](contexts/review/rules/high-risk-patterns.md); the existing specialist roles contribute without a separate documentation agent or new gate.
