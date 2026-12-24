---
description: "Apply when building, refining, slicing, or assessing readiness of traceable backlog items; preserve supported scope, dependencies, and acceptance semantics."
alwaysApply: false
---

# Backlog Rules

Apply `contexts/requirements/rules/tailoring.md` when deciding how much decomposition, traceability, slicing, and planning detail are necessary.

## Core Principles

* A backlog is a planning view of work derived from supported needs, requirements, defects, risks, decisions, learning needs, or other explicit work sources.
* Backlog decomposition must preserve source intent. Do not introduce new requirements merely to make an item appear implementation-ready.
* Keep backlog structure process-neutral unless the project explicitly adopts a specific delivery framework.
* When a target planning system has an established hierarchy, item taxonomy, or required metadata, preserve those conventions unless they conflict with semantic integrity.
* Every material work item should have a coherent purpose and enough context for its intended planning horizon.
* Keep the goal whole; slice delivery rather than inventing artificial mini-goals or technical stories.

## Planning horizons

* Select the requested horizon and detail according to Tailoring, the next decision, uncertainty, risk and consumer; allow items to have different horizons and readiness. An explicit request for fully detailed planning remains valid, but unsupported future decisions and implementation readiness remain unresolved.
* Preserve an initiative-level view of supported objectives, Change Boundary, material requirements, risks, critical guarantees and significant dependencies. Future items retain the supported outcome, constraints and conditions for later refinement; do not require speculative subtasks or invented acceptance conditions. Account for material unallocated source obligations during Planning Closure.
* Make the next increments sufficiently detailed for their intended decision and assess implementation readiness separately. If uncertainty may materially change later work, use Learning and Uncertainty; keep first-applicable critical guarantees in each usable increment.
* When evidence changes, trace impact to affected sources, decisions and work items, preserve stable identities and refine the affected scope; investigate unknown impact. A learning result informs the authorized decision owner and does not itself change approved scope or authorize a design.

## Source Integrity and Traceability

* Trace work items to the requirements, needs, goals, defects, risks, decisions, learning objectives, Change Boundary, or other evidence that justify them.
* Preserve requirement identifiers, business rules, critical guarantees, and acceptance semantics when they exist.
* Treat requirement and work-item identities as different: one requirement may map to multiple work items, and one coherent work item may satisfy multiple related requirements.
* When a work item reveals unsupported behavior, materially changes source intent, or expands/narrows an explicit Change Boundary, return the issue for requirements clarification or an authorized scope decision rather than silently changing scope.
* A task, test, architecture change, or implementation step with no evidenced parent outcome is a traceability finding.

## Structural and Enabling Work

* Accept evidence-backed structural improvement work (including preparation for a supported slice, legacy risk reduction and independently valuable refactoring) as a planning input when its engineering outcome, source, scope, verification and critical guarantees are explicit. Do not invent a user-facing feature or silently alter accepted requirements to justify it.
* Distinguish a structural-only change with preserved behavior from a behavioral change or defect fix; separate independently revertible intentions and track dependencies, including characterization, compatibility and migration steps where material.
* Treat suspected code smells and design preferences as investigation candidates, not automatic backlog commitments. Unapproved scope expansion or changes to acceptance semantics return to the appropriate owner.

## Decomposition and Vertical Slicing

* Decompose by coherent deliverable intent, observable behavior, learning, risk, dependency, or independently valuable outcome rather than by arbitrary file, layer, component, or organizational boundary.
* Prefer end-to-end slices that are observable, verifiable, coherent, informative, and expandable when the product/domain permits it.
* Keep coupled work together when separation would create an invalid, misleading, unverifiable, or operationally unsafe intermediate state.
* Split work when independent intents, acceptance conditions, risks, dependencies, learning objectives, or delivery paths can be reasoned about separately.
* Avoid premature decomposition beyond the level needed for the current planning horizon.
* Technical or enabling tasks may exist when they represent necessary work, but they should remain subordinate to the coherent outcome, slice, requirement, constraint, dependency, risk, or learning objective that justifies them.
* Do not manufacture implementation tasks when the solution has not been selected and the task would encode an unsupported design decision.

## Sibling Coherence and Coordination

* Sibling work items should represent non-overlapping intents at a comparable semantic level. Do not place a broad capability or slice beside peer items that it already contains unless the broader item is an explicit parent or coordination item.
* Before declaring a backlog ready, compare sibling items for semantic containment, duplicated acceptance semantics, the same outcome expressed with different wording, parent/child work mixed at one level, and work that only verifies another item.
* When one item materially subsumes another, make the hierarchy explicit, merge the items, or narrow their boundaries. Keep them as peer delivery items only when each has an independently meaningful intent.
* The fact that work touches the same repository, service, endpoint, interface, file, layer, or component is not sufficient reason to merge or split it.
* A repository or service boundary may justify separate work only when it represents a material delivery, ownership, compatibility, or rollback boundary for the change.
* When multiple items alter the same interface, contract, endpoint, or deployable unit, record coordination, dependency, sequencing, compatibility, rollout, or rollback constraints when independent delivery can create conflicting semantics or an invalid, unsafe, or misleading intermediate state.
* Distinguish delivery, technical-enabler, verification, learning, migration, and operational work when the distinction prevents semantic ambiguity. Work whose primary purpose is to prove another item should remain linked as verification rather than appear as an unrelated peer delivery intent, unless the verification itself is an independently meaningful deliverable.

## Use-Case and Journey Slicing

When use cases, journeys, or story maps exist:

* preserve the actor/user goal and narrative context;
* identify the meaningful use-case story, flow, or scenario covered by a slice;
* keep the known behavioral space distinct from the behavior committed to the current release and from behavior already implemented;
* prefer the simplest useful story that can traverse the goal coherently, then add enough stories to make the release sufficient before pursuing the remaining tail;
* do not require all known use-case stories to be fulfilled before a release can be useful;
* avoid splitting a user goal into artificial CRUD or technical-layer stories merely to fit an iteration;
* keep relevant business rules, quality/security constraints, acceptance evidence, and expected tests traceable to the slice.

When Story Mapping is useful:

* preserve the journey or narrative flow horizontally;
* use a backbone to retain the larger activity/task context;
* place details, alternatives, and smaller user tasks beneath the relevant backbone activity;
* distinguish a **User Task** in the story map from an **Engineering Task** used to implement a slice;
* shape release slices as coherent traversals of the experience rather than arbitrary collections of individually high-priority items.

Story Mapping is an optional context-preserving technique, not a mandatory backlog format.

## User Stories

When User Stories are useful, treat them as lightweight units for conversation and planning rather than as complete requirement containers.

Preserve the intent behind **Card, Conversation, Confirmation**:

* the card or item is a reminder of the need;
* conversation establishes shared understanding;
* confirmation identifies observable evidence of satisfaction.

Use INVEST only as a diagnostic heuristic: Independent enough, Negotiable, Valuable, Estimatable, Small, and Testable. Do not assign an INVEST score or turn it into a universal Definition of Ready.

Do not force bugs, spikes, migrations, technical enablers, compliance work, operational work, or Use-Case Slices into a User Story template.

## Learning and Uncertainty

* When uncertainty is the dominant risk, prefer explicit learning work such as an experiment, prototype, probe, spike, or thin real slice over building large speculative scope.
* A learning item must state the uncertainty it reduces, the decision it is intended to inform, the evidence sought, completion condition and affected requirements or items when known.
* Do not treat "we do not know yet" as justification for silently selecting an implementation.

## Critical Guarantees During Slicing

Do not remove or defer guarantees that are required for a slice to be valid or safe, including when applicable:

* financial integrity;
* security and privacy;
* compliance;
* fundamental domain invariants;
* no-duplicate or consistency guarantees;
* minimum observability and operability.

A smaller slice is not acceptable if it violates a guarantee that must hold from its first use.

## Change-Boundary Integrity

When planning is derived from an explicit Change Boundary:

* preserve its objective, included/excluded/deferred scope, critical guarantees, and relevant source relationships;
* trace work items to the Change Boundary when the relationship is material;
* do not treat work discovered during decomposition as automatically approved scope;
* classify material planning discoveries as clarification within the boundary, proposed boundary change, separate change candidate, or missing critical guarantee;
* return proposed boundary changes to Requirements authority instead of deciding them as a planning convenience;
* preserve explicitly deferred scope rather than silently reintroducing it through tasks;
* do not use a smaller work item as justification for dropping a guarantee required by the bounded change.

## Acceptance and Readiness

* Preserve relevant acceptance criteria, examples, fit criteria, and critical guarantees from source requirements.
* Add planning-specific completion conditions only when they do not alter stakeholder intent.
* Keep material unknowns, assumptions, dependencies, risks, and blockers visible.
* Assess readiness against the stated downstream use: material ambiguity blocks the affected implementation or verification when it prevents reliable execution, but need not block future planning or publication when the conditional scope and uncertainty can be represented truthfully. Preserve the existing publication gates.
* Missing implementation detail is not automatically a blocker when source semantics are clear and design or implementation can legitimately decide the detail later.
* Readiness is contextual; do not impose a universal Definition of Ready.
* Keep work-item readiness distinct from requirements validation, implementation completion, slice acceptance, deployment, release, and demonstrated business outcome.

## Acceptance checklist planning

* Apply the Requirements Rule's Work Items and Knowledge Recovery guidance to missing or insufficient acceptance/completion conditions, including externally authored items. Material unresolved semantics go to their authority; do not silently expand the Change Boundary. Preserve established, faithfully derived and proposed conditions under the Work Item Contract. Represent accepted conditions as individually identifiable checklist entries, initially without an agent-verified check unless valid prior evidence supports it. Keep proposed conditions distinguishable from accepted obligations. For future work, preserve known accepted conditions without inventing further criteria; unresolved future conditions remain explicit and cannot establish implementation readiness.
* Reuse equivalent existing checklists and stable item/condition identities; preserve human-authored text and unrelated entries. Record the intended verification scope and material integration, operational or stakeholder prerequisites. A checklist representation is not an assessment, a prerequisite for read-only Review, or a reason to require retroactive full backlog publication. Route the proposed creation/complementation to Backlog Publication when supported and authorized.

## Operational work and lifecycle closure

* During build/refine, create a distinct planned subtask for every required change-specific external operational obligation of a work item, whether manual or automated (for example, environment configuration, secrets, database execution/backfill, infrastructure, feature management, A/B experiments, observability, access, external integrations or rollout). Reuse and link an equivalent existing item, including an item already dedicated to that obligation; do not recursively decompose the same operation. Use an explicitly linked operational item when the tracker cannot represent the required hierarchy. Do not duplicate routine CI/CD steps with no additional change-specific obligation. Keep the versioned change and its external application separately verifiable, without inventing deployment work for a code-only change.
* For each temporary intervention, including temporary code-only compatibility mechanisms, plan a separate linked lifecycle closure item at discovery time (disable, remove, revoke, restore, decommission or replace as appropriate). Cover both versioned and external cleanup when necessary; apply this same decomposition to distinct external closure obligations without duplicating them. Distinguish planned closure from contingency rollback. Preserve the intended exit condition and evidence, explicit unknowns and accountable next owner when supported; do not invent dates, metrics or owners. Reuse equivalent existing closure work.
* Apply the Work Item Contract and Dependencies and Ordering section to the actual affected transition: development, testing, deployment, activation or completion as applicable. Record separate work items where necessary to express these conditions using start/completion semantics. Do not block independent development or initial delivery on a later lifecycle closure unless the accepted scope, safety or acceptance actually requires it. Where tracker hierarchy would force such a false dependency or hide later work, use a visible linked follow-up that remains open after parent closure.
* Apply this policy to known obligations and late discoveries from Design, Implementation or Review; do not invent speculative operational tasks for unresolved future choices. Refine only affected work; reconcile scope under Change-Boundary Integrity and preserve obligations not yet ready or published as explicit pending work. Planning does not create external cards or authorize operational effects.

## Prioritization

* Assess priority during build and refinement. Preserve explicit stakeholder or project priorities and use the established vocabulary and prioritization method. Do not silently reprioritize existing items.
* When useful, propose priority or relative order based on supported value, urgency/cost of delay, risk, learning and ability to unblock work. Identify proposals, rationale and source separately from established priorities; return unresolved material trade-offs to the authorized decision owner. Leave unsupported priority unspecified. Do not invent values, weights, estimates, deadlines or a mandatory prioritization framework.
* Priority guides selection among eligible work; dependency conditions constrain eligibility. Keep business priority, planned sequence, tracker rank and execution readiness distinct. A lower-priority prerequisite may precede a higher-priority dependent item without changing either business priority.

## Dependencies and Ordering

* Represent material dependencies using the Work Item Contract: stable identities, required predecessor condition, affected start/completion transition, hard constraint or preferred sequence, and source/rationale. Distinguish coordination or parent relationships from actual dependencies.
* Identify missing/ambiguous references, self-dependencies, conflicting constraints and infeasible cycles. Analyze start and completion conditions rather than treating every cycle in an item-level graph as a deadlock. Surface unresolved hard constraints and block only affected transitions; never remove a dependency to force an order.
* Return a dependency-feasible order or partial order for the planning horizon, using supported priorities among eligible items and preserving parallel work. A finish-to-finish dependency does not by itself block start. When order is undetermined, report ties or uncertainty instead of fabricating business priority. Preferred sequencing alone does not impose a hard gate.
* Distinguish planned prerequisites from satisfied ones. Record the specific required condition and available evidence; an open PR, a reported status or a requested operation does not prove an integration, acceptance or completion condition unless it is the exact required condition and verified.

## Scope Trimming and Disposition

* Identify speculative flexibility, rare variants, unused configurability, or low-value tail work that may be a candidate for deferment or removal.
* Distinguish candidates for now/later/maybe/never when that classification is supported by an authorized product or stakeholder decision.
* Do not discard a requirement or scenario merely because it is rare; preserve mandatory financial, security, privacy, compliance, or invariant-related behavior.
* The planner may recommend trimming or deferral but must not invent the business decision.

## Refinement

* Refinement may improve clarity, decomposition, traceability, dependencies, risks, learning intent, examples, and acceptance evidence without changing underlying requirement semantics.
* A semantic scope change requires requirements evidence or an explicit decision; it is not merely backlog refinement.
* Preserve history or rationale for material planning changes when the surrounding system supports it.

## Planning Closure

* Account for every material source requirement, defect, risk, decision, learning obligation, or other source that entered the planning scope.
* Identify source items with no planned realization and classify them explicitly when they are deferred, rejected, external, out of scope, or otherwise intentionally unplanned.
* Identify work items with no evidenced source or purpose; do not retain orphan work merely because it already exists.
* Check for duplicated scope, hidden scope expansion, inconsistent acceptance semantics, lost critical guarantees, and unresolved dependency cycles before treating the backlog as current.
* When an Original Change Boundary exists, compare the resulting backlog with both the Original Change Boundary and the Current approved Change Boundary. Identify work introduced only by later discoveries or derived consequences and preserve its classification and rationale.
* Before external tracker publication, surface a material aggregate boundary delta and require confirmation of the resulting Current Change Boundary. Incremental approval of each discovered addition is not sufficient evidence that the accumulated boundary remains coherent or desirable.
* Keep planning closure distinct from external publication. A ready backlog is not authorization to create, update, comment on, transition, cancel, or delete tracker items.
* A closed traceability loop does not require every source to become a work item, but every material omission must be explainable.

## Quality Guardrails

* Do not invent estimates, priorities, owners, iteration assignments, or deadlines. Apply Prioritization for evidence-based, explicitly labeled proposals; do not publish them as established decisions without applicable authority.
* Do not force every item into a user-story template.
* Do not equate small size with readiness, verticality, or value.
* Do not duplicate the same obligation across multiple items without an explicit coordination reason.
* Do not hide unresolved requirement questions inside implementation notes.
* Do not hide a Change Boundary expansion inside backlog decomposition or refinement.
* Do not impose a specific issue tracker, agile framework, story-map notation, or vendor schema.


## Artifact associations

* Associate each item with the smallest relevant knowledge set, including material parent context, requirements, scenarios, constraints and available design/contract references. Preserve scope and source revisions; do not assume tracker inheritance or permission to read parent attachments.
* Prefer an accessible versioned reference when sufficient; plan an attachment or equivalent authorized snapshot for a newly produced material deliverable when required by the user, portability, auditability or access. A session-local path or chat output is not an externally accessible reference without access evidence; plan an appropriate authorized representation. Inline small item-specific content when sufficient. Do not duplicate an entire parent corpus across children or create a competing normative source.
* Before declaring readiness, reconcile the known material artifacts produced or recovered in the planning scope against all their relevant work-item consumers, and each item's material obligations against its associated knowledge. Account for each material association and any intentional disposition (for example no consumer in scope, equivalent knowledge, superseded source, authorized deferment, or unresolved access). Do not silently omit a source or consumer or use a disposition to waive an accepted obligation. Correct missing material mappings before readiness; retain limitations and block only decisions with insufficient material meaning or required evidence.
* Record intended associations, dispositions and access/freshness gaps in the Work Item Contract. Planning is not publication; return missing material knowledge to its authority and apply the existing publication gate for any external association.

For an existing work item, apply the Requirements Rule's Work Items and Knowledge Recovery guidance. Reuse its supported content and newly discovered references; only refine material gaps and propose relevant associations. Do not require re-creation, republishing or retroactive attachments as a condition of delivery. External updates retain the existing publication gate.

## Foundational Guidance

These rules synthesize lightweight backlog representation, conversational user stories, journey-oriented planning, use-case slicing, and incremental delivery/learning. They treat planning techniques as context-sensitive heuristics rather than mandatory process mechanics.

Foundational references used to shape this rule include:

* Mike Cohn (2004), *User Stories Applied: For Agile Software Development*.
* Jeff Patton (2014), *User Story Mapping: Discover the Whole Story, Build the Right Product*.
* Ivar Jacobson, Ian Spence, and Kurt Bittner (2011), *Use-Case 2.0: The Guide to Succeeding with Use Cases*.
* Bill Wake (2003), *INVEST in Good Stories, and SMART Tasks*.
* Donald Reinertsen (2009), *The Principles of Product Development Flow*.
* DORA, [Working in small batches](https://dora.dev/capabilities/working-in-small-batches/).

DORA relates small-batch planning to INVEST and rapid feedback, providing empirical context for the existing slicing guidance.

User-story, INVEST, story-mapping, and slicing guidance remains diagnostic and optional unless the surrounding project explicitly adopts those practices.

## Security obligations

Before any potentially sensitive read (including initial reconnaissance and direct Skill entry), apply the [canonical safe evidence inspection reference](../../security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) independently of material security impact. This is a read-safety precondition, not a requirement for a Security specialist or artifact.

Apply the [canonical Security Rule](../../security/rules/security.md) for material planning decisions. Consume available material Security Evidence content through approved artifact references and preserve accepted security conditions, source-linked threat/control verification obligations, external prerequisites and closure conditions under the existing Work Item Contract; do not invent requirements or authorize operations from Security advice.
