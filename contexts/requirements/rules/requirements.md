---
description: "Apply when eliciting, defining, changing, or validating supported requirements, scenarios, business rules, quality constraints, and traceable domain evidence."
alwaysApply: false
---

# Requirements Rules

Apply `contexts/requirements/rules/tailoring.md` when deciding how much rigor and representation are necessary.

## Core Principles

* Requirements must express stakeholder or system needs as verifiable constraints on observable behavior, outcomes, qualities, interfaces, data, or operating conditions.
* Preserve the distinction between source evidence, derived requirement, assumption, option, decision, and unresolved question.
* Derive requirements only from supported evidence and explicit context. Do not invent stakeholder intent to make a specification appear complete.
* Preserve traceability from each material requirement to its supporting source or rationale and through later derived artifacts when identifiers are available.
* Use terminology consistently with the domain and source material. Define ambiguous or overloaded terms when their meaning affects behavior.
* Keep requirements solution-neutral unless a technology, architecture, interface, standard, or implementation constraint is itself part of the supported requirement.
* Judge sufficiency by the next decision and selected rigor, not by whether a template is fully populated.

## Strategic Framing

When material to the change, keep these concepts distinct:

* **Need** — the problem, opportunity, obligation, or undesirable condition that justifies change.
* **Business Goal** — the desired outcome that addresses the need.
* **Success Metric** — evidence that an outcome or value changed; do not confuse it with an output, fit criterion, acceptance criterion, or test assertion.
* **Current State** — relevant behavior, process, policy, data, system, constraints, and outcomes today.
* **Future State** — the desired future condition independent of unsupported implementation detail.
* **Change / Gap** — the material difference between current and future state. A gap is evidence for change, not automatically a requirement.

When current-state knowledge matters, distinguish genuine business rules from accidental or historical implementation limitations.

## Scope and Solution Boundary

* Distinguish **Work Scope** from **Product Boundary** when the broader change may include people, process, policy, purchased products, manual operations, or partial automation.
* Do not assume that every need should be solved by software.
* Treat a proposed API, dashboard, queue, framework, datastore, service, or other technical mechanism as a candidate solution unless supported as an explicit constraint or decision.
* When solution uncertainty is material, preserve candidate options and the evidence needed to compare them rather than collapsing prematurely to one design.
* A prototype, experiment, probe, or spike may be valid work when its purpose is to reduce a material uncertainty.

## Structural Engineering Needs and Semantic Preservation

A source-bound refactoring assessment may supply evidence of structural costs and preservation obligations. Consume its findings without invoking mutation or treating technical recommendations as accepted business semantics.

* Treat confirmed change friction, coupling, architecture erosion, or testability barriers as possible engineering needs, not automatically as a new user feature or an approved solution. Identify the observed symptom, credible cost or risk, affected behavior, sources and open questions; speculative smells alone do not establish a need.
* Distinguish **structural-only** improvements from intended changes to user-visible behavior, business rules, acceptance criteria or service guarantees. Existing implementation behavior is evidence about the current state, not automatically stakeholder-approved policy.
* When revising a requirements artifact for clarity, terminology, decomposition or traceability, compare old and proposed meanings against the authoritative baseline; preserve accepted semantics, identities and links. Material semantic changes require the existing Requirement Change and Impact authority and assessment.
* Requirements may capture preservation obligations and critical invariants for a refactoring initiative, but must not prescribe Strategy, SOLID, microservices, Strangler Fig or another design technique as the solution without a supported constraint or accepted design decision. Route technical strategy to Design.
* A justified engineering-risk or maintainability item may proceed through backlog planning without manufacturing a product story; missing scope authorization remains unresolved.

## Problem Investigation and Decision Evidence

Use investigative methods only to reduce uncertainty that materially affects the next requirements decision. A named method is a reasoning aid, not evidence, a required artifact, or authority to choose a solution.

* Distinguish observed symptoms, plausible contributing factors, causal hypotheses, and causes supported by evidence. A fishbone diagram or five-whys chain does not prove causation; seek competing explanations and disconfirming evidence, and leave unresolved causes explicit.
* Challenge solution-first framing and inherited assumptions using first-principles reasoning, but do not discard established business, legal, security, or operational constraints merely because they were questioned.
* Use MECE-style decomposition to check coverage and duplication when useful, not to force genuinely overlapping actors, causes, rules, or concerns into artificial mutually exclusive categories.
* Compare solution or learning options against decision-relevant criteria, constraints, consequences, cost, expected benefit, and uncertainty. Keep criteria and any weights traceable to sources or explicit decision authority; do not fabricate numeric scores, priority, ROI, cost, benefit, or a winning option.
* Treat pre-mortem failure paths as prospective risk hypotheses, not defects already demonstrated. Preserve relevant critical guarantees and the evidence needed to assess consequential risks.
* Frame important uncertain claims as falsifiable hypotheses with observable evidence and a feasible way to learn. Distinguish a proposed experiment from one actually authorized or executed, and a measured outcome from a prediction.
* For a material business outcome, distinguish the goal, affected actors, hypothesized behavior changes or impacts, and candidate deliverables. An Impact Mapping link expresses a proposed contribution, not proof that shipping a deliverable will cause the outcome.
* Treat opportunities as evidence-backed needs, pain points, or desires rather than renamed features. In an Opportunity Solution Tree, keep outcome, opportunities, candidate solutions, and assumption tests conceptually distinct; an untested branch is not an approved requirement or a demonstrated result.
* When reconstructing domain behavior, separate observed business events, triggers, actors, policies, exceptions, and timing from hypothesized or missing links. An EventStorming-style map is a working model, not an authoritative event log or evidence of a workshop that never occurred.
* When stakeholder definitions of success conflict, preserve each perspective, affected parties, desired transformation, relevant worldview, decision owner, and external constraints when material. CATWOE/Soft Systems framing cannot manufacture consensus or replace authorized rule ownership.
* Connect success questions to goals and measurable evidence using Goal Question Metric (GQM) reasoning where useful. Specify what question a metric answers, relevant population, observation window, unit, source, interpretation and collection feasibility when known; do not invent baselines, targets, measurement results or confuse outcome metrics with fit criteria or test assertions.
* In genuinely safety-critical contexts, surface potential losses, hazards, control boundaries, unsafe or missing control actions and required constraints as questions for qualified safety authorities. STPA-inspired elicitation is not a completed STPA analysis, verified safety case, formal proof or authorization to change safety policy.
* Treat Cynefin situation categories and Kepner-Tregoe analysis modes as fallible ways to choose an investigative approach, not objective diagnoses. Reassess the approach as evidence changes; neither classification overrides stakeholder authority, applicable standards or the next-decision sufficiency rule.
* Do not use additional analysis to replace an authorized stakeholder decision, silently expand the Change Boundary, or delay a sufficiently supported handoff. If no technique has material decision value, use none.

## Change Boundary and Scope Drift

When a specific change is being shaped, preserve a **Change Boundary** when it materially improves scope control and downstream traceability.

A Change Boundary describes the current change, not the permanent product boundary. When known and relevant, it should identify:

* the primary objective and expected observable change;
* included behavior, rules, actors, data, qualities, transitions, or other obligations;
* explicitly excluded scope;
* explicitly deferred scope and the authority or decision supporting the deferral when material;
* affected requirements, rules, use cases, scenarios, or other semantic sources;
* critical guarantees that must hold for the bounded change to be valid or safe;
* material dependencies and unresolved scope decisions;
* the expected product/business state after this change, without implying that the larger initiative is complete.

Keep these boundaries distinct:

* **Work Scope** — the broader organizational or change work under consideration.
* **Product Boundary** — what responsibility belongs to the product/software versus its environment.
* **Change Boundary** — what this specific change currently intends to alter, preserve, exclude, or defer.

Preserve the **Original Change Boundary** as the baseline that first made the change coherent enough to shape. The **Current Change Boundary** may evolve as evidence and authorized decisions improve understanding. Reconcile material discoveries rather than silently absorbing them.

Classify each material discovery by what it means for the bounded change:

* **clarification** — makes already included intent more precise without materially expanding it;
* **necessary consequence** — work required for the original objective to become true, complete, compatible, or operable, even when it was not named initially;
* **missing critical guarantee** — an obligation required for the bounded change to remain valid or safe;
* **explicit expansion or narrowing** — an authorized material change to what the current change includes;
* **separate change candidate** — a related need or opportunity with independent value that is not required for the original objective.

A related but independently valuable need defaults to a separate change candidate. Do not present it as a broader interpretation of ambiguous wording merely to keep it inside the current change. A necessary consequence or missing critical guarantee may enter the Current Change Boundary when evidence shows it is required for the original objective.

### Counterfactual Scope Classification

For a material discovery whose classification affects the Change Boundary, test the classification against exclusion rather than relying on relatedness, implementation coupling, or expected future usefulness.

Ask: **If this discovery were excluded from the Current Change Boundary, could the Original Change Boundary's objective still be achieved as stated under the known operating conditions?**

* If **no**, classify it as a **necessary consequence** only when supported evidence identifies the objective, required path, compatibility condition, or operating condition that would fail without it.
* If **yes**, ask whether exclusion would violate a **critical guarantee** required for the bounded change to remain valid or safe. If so, classify it as a **missing critical guarantee** and identify the affected guarantee and supporting evidence.
* If the objective remains achievable and required guarantees still hold, a related discovery with independent value remains a **separate change candidate** by default. It enters the Current Change Boundary only through an explicit expansion decision.
* If the discovery only makes already included meaning more precise without adding obligation, classify it as a **clarification**.
* If available evidence cannot establish the counterfactual result, keep the classification unresolved and obtain the missing fact or decision. Do not choose the classification that most conveniently preserves the current plan.

Shared repository, route, service, implementation proximity, probable future need, or a plausible causal story is not sufficient evidence that exclusion would prevent the original objective or violate a critical guarantee. Preserve the counterfactual rationale and evidence when it materially governs scope.

Individual scope decisions do not by themselves establish that the accumulated Current Change Boundary remains the smallest coherent and desirable change. When multiple material boundary decisions accumulate, or when the affected actors, systems, repositories, delivery path, cost, risk, or coordination footprint changes materially, reconcile the Current Change Boundary against the Original Change Boundary. Surface the aggregate delta and rationale before downstream external publication or mutation.

Preserve enough history or rationale to reconstruct the Original Change Boundary, the Current Change Boundary, material boundary revisions, and their downstream impact.

## Business Events and Business Response

When event completeness is useful:

* identify material external, temporal, human-initiated, and system-initiated business events;
* identify the required business response without assuming the entire response belongs to software;
* distinguish a business response from the product behavior that implements only part of it.

Do not require a formal Business Use Case when another representation captures the same knowledge adequately.

## Transition Requirements

When a change moves data, users, operations, or systems between states, identify temporary obligations separately from permanent solution requirements, including when relevant:

* migration, backfill, conversion, or reconciliation;
* temporary compatibility or dual operation;
* feature flags, rollout, rollback, or cutover;
* training or temporary permissions;
* decommissioning and data lifecycle consequences.

Do not hide transition work inside permanent product behavior.

## Business Knowledge and Rules

* Keep important domain terms explicit and consistent; distinguish domain language from technical implementation vocabulary.
* Capture material facts and relationships between domain concepts, including n-ary relationships when the domain requires them.
* Treat business rules as declarative business knowledge that may define concepts or structures, constrain behavior, establish eligibility or authorization, classify or derive information, define calculations, or govern decisions and actions across multiple requirements, scenarios, work items, or tests.
* Keep **Business Rule**, **Domain Invariant**, **Functional Requirement**, **Process**, and **Implementation** conceptually distinct. A business rule may lead to an invariant, requirement, decision, or enforcement mechanism, but is not automatically any one of them.
* Keep rule meaning separate from enforcement. The same rule may be enforced by domain logic, application policy, workflow, database constraints, external policy services, or another justified mechanism.
* Do not bury authoritative business rules only inside code, SQL, use-case steps, stories, or acceptance criteria.
* For critical rules, preserve governance information when known and useful: stable identity, statement, source, rationale, owner or authority, effective/expiration conditions, exceptions, dependencies, conflicts, and enforcement locations.
* A rule's absence of an owner or authority is a governance finding when changing that rule requires business authorization.

## Evidence and Provenance

* Record the origin of material requirements, constraints, business rules, and decisions when that origin is known.
* Distinguish directly stated needs from analyst-derived implications.
* Treat existing software behavior, documentation, tickets, policies, regulations, contracts, interviews, data, and developer context as evidence with potentially different authority; do not silently resolve conflicts between them.
* Surface conflicting evidence and identify what must be clarified or decided.
* Newer evidence supersedes older evidence only when the supersession relationship is explicit; preserve enough provenance to explain what changed and why.
* Never present an unsupported inference as a stakeholder-approved requirement.
* User proxies, historical software behavior, and existing documentation are evidence, not automatically authoritative stakeholder intent.

## Ambiguity, Assumptions, Unknowns, and Options

* State material assumptions explicitly.
* Continue with an explicit assumption only when uncertainty is low impact and does not materially alter semantic intent, scope, acceptance criteria, behavior, compatibility, security, or the resulting operation.
* Ask for clarification when ambiguity can materially change the requirement or a downstream decision.
* Stop only the affected decision when missing information is blocking; preserve work that remains valid independently.
* Keep unresolved questions visible until they are answered, intentionally deferred, or declared out of scope.
* For material unknowns, record when useful: the unknown statement, risk if unresolved, how it can be learned, and any decision deadline.
* For material options, record when useful: alternatives, evidence needed, option-expiration conditions, and the cost or consequence of committing now versus delaying.
* Treat uncertainty as knowledge to manage, not as a defect to hide.

## Representation and Local Conventions

When a project, organization, regulation, or stakeholder process already defines a requirements template, schema, notation, document structure, or mandatory fields:

* inspect and preserve the applicable local convention before introducing a generic representation;
* treat the local structure as a presentation and integration constraint, not as the source of requirement semantics;
* preserve required headings, identifiers, fields, and relationships when they do not conflict with semantic integrity;
* do not populate unsupported fields merely to make the template appear complete;
* do not omit material requirements knowledge merely because the local template has no dedicated field for it; use the closest supported representation or an explicit extension when permitted;
* if multiple templates or schemas may apply and no reliable selection rule exists, surface the ambiguity rather than choosing arbitrarily;
* use a generic or canonical fallback representation only when no applicable local convention exists or the user explicitly requests it.

Template completeness is not requirements completeness, and requirements completeness does not require a particular template.

Use the shared [Preferred artifact formats](../../../ARCHITECTURE.md#preferred-artifact-formats) when no adequate local convention governs. For independently represented behavioral scenarios, prefer Gherkin only when it preserves material semantics and serves their consumers; reuse equivalent accepted scenarios or executable specifications instead of duplicating them. Scenario identity and evidence remain independent of serialization or execution tooling.

## Requirement Quality

A requirement should be, to the degree appropriate for its scope and rigor:

* necessary and supported by evidence;
* clear and unambiguous;
* singular enough to reason about and trace;
* feasible within known constraints, or explicitly marked when feasibility is unverified;
* verifiable through observable evidence;
* consistent with other accepted requirements and business rules;
* sufficiently complete for the decision or downstream artifact that consumes it;
* traceable to its source, rationale, parent need, goal, or governing constraint;
* proportional in value and rigor to the cost and risk it introduces.

Do not create false precision. Unknown values, thresholds, priorities, dates, actors, metrics, or policies must remain explicit unknowns when evidence does not establish them.

## Functional Behavior, Use Cases, and Scenarios

* Distinguish stakeholder goals from technical steps and CRUD operations.
* When Use Cases are useful, preserve the actor goal and relevant scope, trigger, preconditions, guarantees, main behavior, and meaningful alternatives or exceptions.
* Keep the actor goal whole; incremental delivery may slice realization without inventing artificial mini use cases.
* Treat scenarios as first-class behavioral knowledge when they improve understanding. Useful dimensions may include current/desired state, positive/negative, misuse, instance/type, system-internal/interaction/context, main/alternative/exception, and exploratory/explanatory/descriptive.
* These scenario dimensions are not mutually exclusive.
* Distinguish an invalid business condition from a caller/callee contract violation when that distinction affects behavior or verification.

## Data Requirements

When data semantics are material, define enough of the following to avoid implementation-driven assumptions:

* meaning, source, ownership, type, precision, units, and nullability;
* temporal semantics, timezone, and historical behavior;
* integrity and consistency expectations;
* business-significant functional dependencies, candidate identities and independent facts when supported, without inferring business policy from existing keys or sampled rows and without prescribing a physical schema;
* lifecycle, retention, archiving, and disposal;
* lineage, reporting, acquisition, and privacy classification.

For distributed or replicated data, consider when relevant:

* system of record and derived data;
* freshness and stale-read tolerance;
* duplicates, ordering, replay, and reprocessing;
* idempotency;
* event or schema versioning and compatibility;
* materialized views and lineage;
* consumer guarantees.

A storage type such as `datetime` or `decimal` is not a complete data requirement.

For a collection-access need, elicit only material consumer guarantees: sequential versus random page access; expected cardinality and mutation frequency; filtering, ordering, projection and authorization; completeness/snapshot versus best-effort traversal; consistency, latency and export limits. Record observable needs and uncertainty **without prescribing** offset, keyset, cursor, OData or a query language unless a supported constraint requires one. Design owns the selection and trade-offs.

## Quality Requirements

* Capture quality concerns as contextualized goals rather than vague adjectives.
* Refine broad concerns when necessary to make trade-offs and verification meaningful.
* When objective acceptance is required, use fit criteria that state the relevant context, operation or stimulus, conditions/workload, expected response, metric or observable property, threshold when justified, and rationale.
* For material quality fit criteria requiring objective acceptance, identify the **verification approach** (inspection, analysis, demonstration, testing, or equivalent), the **evaluation conditions** needed for a meaningful result, and the **expected evidence** that supports an acceptance decision. Specify the observation boundary, measurement window, or sampling assumptions when they materially affect interpretation.
* Keep the verification approach technology-neutral unless an authoritative constraint requires a specific tool, framework, or environment. Requirements define what credible verification must establish; Testing selects and executes the technical procedure.
* If a necessary verification approach or evaluation condition is unsupported, preserve it as an explicit unknown and assess whether it blocks the intended downstream decision. Do not invent a method, measurement, threshold, or acceptance evidence merely to claim completeness.
* Do not invent arbitrary thresholds or percentiles merely to make a requirement measurable.
* Record relevant quality trade-offs and assumptions when one decision helps one goal while hurting another.
* For material reliability concerns, make the expected failure model explicit enough to reason about timeouts, retries, partial failure, duplicates, crashes, dependency outages, lag, and concurrent updates.
* When quality acceptance has temporal obligations, also apply **Temporal Behavior and Formal Assurance**; fit criteria must identify observable conditions, justified limits, and how satisfaction could be verified.

## Temporal Behavior and Formal Assurance

For requirements whose correctness depends materially on **states, time, event order, or duration**, make the observable obligation explicit before selecting any formal notation. Inspired by NASA FRET/FRETish, identify as applicable:

* **component or responsible actor**, scope or mode in which the obligation applies, triggering condition/event, required response, and timing relationship (e.g. always, until, within a bounded interval);
* origin of the time interval, clock or time zone when material, units, inclusive/exclusive endpoints, expiration semantics, and the distinction between an action started before a deadline and completed afterward;
* initial and terminal states, allowed transitions, late/out-of-order/duplicate events, concurrency, interruption, and environmental assumptions when they can change the obligation;
* whether the requirement is a **safety** property (something bad must not happen), a **progress/liveness** property (something good eventually happens), or a combination; do not invent deadlines to make an unbounded obligation appear measurable.

Use structured natural language or the project's established notation. **FRETish is optional**, not a mandated schema or a claim that a natural-language sentence has been translated to temporal logic. Unknown semantics remain explicit questions; avoid false precision and unsupported guarantees.

Distinguish three evidence levels: **semantic inspection/examples**, **formalization against a defined model**, and **executed formal analysis**. Satisfiability is not realizability: a consistent trace does not prove that an implementation can meet all obligations against admissible environment behavior. Claim a formal result only with actual tool/model evidence, property and assumption scope, version when available, and outcome; otherwise report **not executed**, **inconclusive**, or **not applicable** as appropriate. Never claim model-checking or realizability from an LLM's reasoning alone.


## Security Requirements

When security is material, reason beyond a generic "secure" requirement. Preserve relevant knowledge about:

* actors, responsibilities, dependencies, and delegations;
* information assets, ownership, representation, and flows;
* authorization: who may perform which operation on what information, for what purpose, and under which delegation constraints;
* organizational obligations such as separation or binding of duties, non-repudiation, need-to-know, least privilege, redundancy, non-delegation, or purpose limitation;
* misuse, malicious threats, accidental violations, and ordinary negative business scenarios as distinct concepts.

For information disclosed to consumers, elicit only material, source-supported needs: intended recipient and purpose, data classification under the applicable jurisdiction/policy, required fields, field-level access conditions, minimum necessary precision, retention and downstream disclosure restrictions. Distinguish PII, context-sensitive *sensitive PII* (SPII), and legally defined categories such as Brazil's LGPD `dado pessoal sensível`; these labels are **not interchangeable** and do not determine a universal masking rule. Ask whether a field can be omitted rather than assuming masking is sufficient; do not invent consent, legal basis, regulatory classification or business entitlement. Record unknown authority and observable forbidden disclosures as requirements/acceptance questions, not as a mandated Presenter or DTO design.

Check security requirements for conflicts with each other and with required business goals or operations.

## Requirement Patterns

Patterns may be used as reusable requirements knowledge to improve elicitation, specification, and validation. They are investigation and specification guides, not pre-written requirements.

When a pattern is applicable, preserve only the guidance that is useful to the current context, which may include:

* the recurring problem or intent the pattern addresses;
* applicability and non-applicability signals;
* questions and knowledge that should be obtained;
* expected requirement content or semantic dimensions;
* templates or examples used only as guidance;
* related or extra requirement concerns that are often worth checking;
* development considerations that may affect feasibility or downstream design;
* testing considerations that may affect verification.

Check applicability before expanding related concerns. A pattern may point to other patterns without making those concerns mandatory. For example, an inter-system interface may lead to authentication, authorization, availability, response-time, throughput, compatibility, logging, upgrade, documentation, error-handling, or data-longevity questions only when the context supports them.

Treat pattern relationships as a graph of candidate questions and concerns rather than a checklist. Do not create requirements solely because a pattern contains them.

When the same requirements problem recurs across initiatives, it may become a candidate organizational pattern after review. Reuse should capture learned questions and omissions without duplicating live business rules or turning a domain-specific specification into a generic pattern prematurely.

## Rationale, Acceptance, and Validation

* Significant requirements should have a discoverable rationale when the reason is not obvious from their source.
* A missing or weak rationale may indicate gold plating, an obsolete requirement, or an unsupported assumption and should be surfaced.
* Acceptance criteria must describe observable evidence that can distinguish acceptable from unacceptable behavior.
* Acceptance criteria refine verification of a requirement; they must not silently introduce unrelated stakeholder intent.
* Do not prescribe a test level, framework, or implementation technique unless that is itself required.
* A requirement may be valid before executable tests exist, but it must be possible to explain how its satisfaction could be evaluated.
* Requirements validation asks whether the specified thing is the right thing for the supported need; do not equate requirements validation with software testing.
* Validation evidence may come from stakeholder review, walkthrough, examples, prototypes, model review, inspection, checklists, or other supported evidence.

## Completion-State Semantics

Keep Requirements lifecycle and downstream delivery states distinct. A generic claim that a requirement or change is "complete" is insufficient when the intended state is material.

When applicable, distinguish at least:

* **elicitation sufficient** — enough supported stakeholder/domain knowledge exists for the intended next decision or for requirement definition;
* **requirements specified** — the required semantics for the selected scope/rigor have been defined, including explicit unknowns;
* **requirements validated** — a separate validation pass found the requirements sufficiently correct, coherent, traceable, and verifiable for its stated downstream target;
* **planning ready** — validated requirements are sufficient for the intended planning horizon;
* **work item ready** — a planning item is sufficiently shaped for its stated downstream use;
* **slice implemented** — downstream implementation exists;
* **slice accepted** — required acceptance evidence demonstrates the bounded behavior at the defined environment/level;
* **outcome demonstrated** — evidence shows the intended business/product outcome, not merely delivery output.

Requirements owns the semantics of its own stages but must not infer downstream states. An accepted requirement is not thereby implemented, and an implemented slice is not thereby accepted or successful in outcome terms.

Use semantic `status` values such as `sufficient`, `needs-revision`, `needs-clarification`, and `blocked` together with an explicit `readiness_for` target when the target matters. Do not overload one status with multiple lifecycle meanings.

## Requirement Change and Impact

* Treat a material change in stakeholder need, goal, constraint, business rule, acceptance semantics, or governing evidence as a requirement change rather than a silent edit.
* Preserve the superseded interpretation or enough history to explain the change when the surrounding system supports it.
* Re-evaluate affected acceptance criteria, dependent requirements, planning items, design decisions, implementation references, examples, and test evidence after a material requirement change.
* Do not preserve an obsolete interpretation merely because downstream artifacts already depend on it.
* Impact analysis should identify what remains valid independently and what requires revision, clarification, re-planning, re-design, or re-verification.
* When a previous authoritative specification or baseline exists, compare the **old and proposed meanings** by stable identities, not just textual diffs. Classify additions, removals, meaning changes, and unchanged semantics; retain original source and explicit governing decision. A formatting-only edit is not automatically a new requirement.
* Distinguish **proposed**, **authorized/accepted**, **rejected**, and **deferred** semantic changes when those states matter. A proposal cannot silently replace an accepted baseline; missing authority remains unresolved.
* Follow known inbound and outbound links to requirements, rules, scenarios, acceptance/fit criteria, work items and downstream evidence. For each material relationship, distinguish **confirmed impact**, **possible impact needing inspection**, **unaffected with rationale**, and **unavailable evidence**. An uninspected consumer is not confirmed current merely because another test passed.
* Identify the next responsible owner and needed re-evaluation for each material impact without performing unauthorized edits to downstream contexts. Preserve existing identifiers; do not force a new ID merely because wording changed.
* If no comparable baseline or consumer evidence exists, say so explicitly. Do not invent revisions, external IDs, a complete graph, or an approval to make traceability appear closed.

## Requirements Architecture and Traceability

Preserve useful relationships when the corresponding knowledge exists, for example:

```text
Source / Rationale
        ↓
Need → Goal
        ↓
Policy / Rule / Constraint
        ↓
Requirement
        ↓
Use Case / Scenario / Slice
        ↓
Example / Acceptance Evidence
        ↓
Design / Implementation / Test
        ↓
Outcome Evidence
```

* Preserve identity across transformations without requiring a matrix when hyperlinks, graph relationships, or another representation already solve the problem.
* Traceability identifiers must be stable within their scope and must not be fabricated from external systems.
* Detect material orphan relationships, such as a requirement with no supported need/rationale, a work item with no source, a test with no behavior, or a design decision with no evidenced driver.
* Downstream artifacts may summarize a requirement but must not silently change its semantics.
* When a downstream artifact exposes a material ambiguity or contradiction, return the issue to the requirement source rather than resolving it by invention.
* Traceability closure is scoped to the **known evidence and intended downstream decision**; do not claim complete impact coverage for inaccessible or absent consumers.

## Quality Guardrails

* Do not treat a backlog item, implementation detail, commit message, or test as the authoritative source of stakeholder intent when a requirement source exists.
* Do not mark a requirement complete merely because a template is filled.
* Do not treat scope discovered during elicitation or specification as automatically approved scope for the current Change Boundary.
* Do not use one completion state as evidence for another; for example, validated requirements do not imply implementation or acceptance.
* Do not equate elicitation notes with validated requirements.
* Do not equate a user story with the complete requirement set when additional rules, constraints, quality attributes, states, or acceptance conditions exist.
* Do not use priority as a substitute for semantic clarity.
* Do not let formatting or template completeness hide unresolved semantic ambiguity.
* Do not hide uncertainty behind generic wording such as "as appropriate", "user friendly", "fast", or "secure" when the missing criterion is material.
* Do not combine independent obligations into one requirement when doing so harms verification, traceability, or change control.
* Do not split a coherent requirement solely to satisfy an arbitrary format.
* Do not impose Scrum, a specific ticketing system, a specific requirements notation, or a vendor-specific schema.
* Do not require every artifact or technique in this rule for every change; apply only the knowledge concerns justified by `tailoring.md`.


## Durable Requirements Knowledge

* Apply the shared [Minimal Living Documentation principles](../../../ARCHITECTURE.md#minimal-living-documentation). Discover and reuse relevant accepted domain knowledge, rules, requirements, use cases, scenarios and quality/temporal/data guarantees in existing authoritative sources. Prefer consolidation into the applicable requirements family; preserve local conventions, existing identities and references to executable scenarios instead of duplicating their full semantics.
* Identify material documentary impact and the smallest coherent knowledge delta for the change. Preserve the prior accepted revision, proposed change, approval or unresolved authority, and applicable dependencies. An accepted future requirement is not proof of implementation or deployment; reconcile conflicting versions with the actual requirement authority.
* Definition and validation may describe proposed maintenance without writing consumer repository documentation or mutating an external tracker. Preserve applicable source revisions, relevant sections and authority through the requirements handoff; do not infer permission from linked or attached content.

### Work Items and Knowledge Recovery

A work item may originate outside the toolkit and omit SRS, BDD, use cases, attachments or explicit references. For any work item, discover relevant authorized knowledge associations under the shared representation and retrieval principles before assessing sufficiency for the next material decision against the bounded change, applicable behavior, rules, invariants, quality and acceptance obligations. Neither document presence nor authorship establishes sufficiency. If knowledge is sufficient, proceed without redundant elicitation, artifact creation or backlog publication.

Recover only relevant authorized knowledge from the item, its permitted attachments and links, material related/parent items, comments and decisions, existing authoritative project/organizational documentation, contracts and applicable code, tests or history. Resolve material dependencies and preserve available source identity, revision, authority, scope and actual consultation or supported reuse; retain material gaps in discovery, access, freshness or content instead of assuming sufficiency. Distinguish accepted normative knowledge, observed implementation or verification, inferred/proposed knowledge and conflicting/unknown meaning. Existing behavior or passing tests may support characterization, not establish stakeholder intent. Refine only unresolved material gaps with the actual Requirements authority; block affected decisions until sufficient, not independently authorized unrelated work. No full legacy specification reconstruction or mandatory refinement stage.

When recovered or newly validated knowledge has durable value, identify the smallest material delta to the existing authoritative artifact (or an appropriate new one where needed) within the authorized change. Retain provenance and unresolved gaps in the existing handoff. Refinement grants neither repository-write authority nor external tracker publication authority.

When a work item has no explicit acceptance criteria, or its conditions are incomplete, ambiguous or contradictory, apply the same sufficiency and recovery procedure to the intended behavior and completion conditions. Preserve established criteria and faithfully derive missing observable conditions from sufficient authorized meaning, including technical or operational completion conditions where business acceptance is not the appropriate concept. Separate derived conditions from proposed decisions requiring validation under the Requirements Contract. Do not infer desired behavior from existing code or tests (especially for defects), invent thresholds or business rules, or require a full refinement merely to obtain a formal checklist. Return only material unresolved meaning to its authority before dependent work; record unresolved conditions and allow independently authorized decisions with sufficient evidence.

## Foundational Guidance

The optional discovery guidance is informed by Gojko Adzic's *Impact Mapping*, Alberto Brandolini's *Introducing EventStorming*, Teresa Torres's *Continuous Discovery Habits*, Peter Checkland's Soft Systems Methodology and CATWOE, Victor Basili's Goal Question Metric approach, and Nancy Leveson and John Thomas's [STPA Handbook](https://www.mit.stamp-institute.com/handbooks). Cynefin and Kepner-Tregoe inform diagnosis of the investigative mode, not mandatory classifications. None of these techniques is a required runtime, artifact or authority for a stakeholder decision.

Temporal structuring and the distinction between formalization and executed formal analysis draw on [NASA FRET](https://github.com/NASA-SW-VnV/fret) and its [FRETish requirements guide](https://github.com/NASA-SW-VnV/fret/blob/master/fret-electron/docs/_media/user-interface/writingReqs.md). This guidance does not make FRET a required dependency.


These rules synthesize established requirements-engineering guidance on stakeholder needs, scope, evidence, requirement quality, scenarios, use cases, traceability, validation, and change management. Supported project evidence and authorized decisions remain authoritative for the semantics of a specific change.

Foundational references used to shape this rule include:

* ISO/IEC/IEEE 29148:2018, *Systems and software engineering — Life cycle processes — Requirements engineering*.
* Klaus Pohl (2010), *Requirements Engineering: Fundamentals, Principles, and Techniques*.
* Karl Wiegers and Joy Beatty (2013), *Software Requirements*, 3rd Edition.
* Suzanne Robertson and James Robertson (2012), *Mastering the Requirements Process: Getting Requirements Right*, 3rd Edition.
* Alistair Cockburn (2001), *Writing Effective Use Cases*.
* Ivar Jacobson, Ian Spence, and Kurt Bittner (2011), *Use-Case 2.0: The Guide to Succeeding with Use Cases*.

These references inform the rule's semantics and quality principles; they do not make every technique or artifact mandatory for every change.

## Cross-cutting security

Before any potentially sensitive read (including initial reconnaissance and direct Skill entry), apply the [canonical safe evidence inspection reference](../../security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) independently of material security impact. This is a read-safety precondition, not a requirement for a Security specialist or artifact.

Screen the affected decisions, including direct entry; when material, load and apply the [canonical Security Rule](../../security/rules/security.md). Identify supported protection properties, actors, data classification, misuse/abuse cases and missing security obligations. Requirements owns semantic decisions; Backlog Planning retains traceable external prerequisites and acceptance conditions.
