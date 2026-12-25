---
name: requirements-elicitation
description: "Elicit stakeholder needs and investigate evidence, ambiguity, and decision dependencies before specification. Use when change intent or boundaries are not yet understood."
---

# Requirements Elicitation

## Purpose

Use to discover and structure the knowledge needed to understand a change before formal specification, applying only the rigor justified by its risk and uncertainty.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/requirements.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

At an independent user-initiated root, apply the [model preference contract](../../../../contracts/execution-preference.md); inherit a verified parent choice or no-override path without re-prompting. Skill selection never authorizes operations.

## Uses

* Rule: `contexts/requirements/rules/tailoring.md`
* Rule: `contexts/requirements/rules/requirements.md`
* Contract: `contracts/requirements.md`
* Optional technical diagnosis input: `contracts/debugging-evidence.md`
* Optional security evidence: `contracts/security-evidence.md` when materially applicable.

## State Model

```mermaid
stateDiagram-v2
    [*] --> AssessContext
    AssessContext --> Discover
    Discover --> SelectInvestigation
    SelectInvestigation --> Investigate
    Investigate --> MapDecisionDependencies
    MapDecisionDependencies --> ResolveFacts
    ResolveFacts --> SelectQuestionFrontier
    SelectQuestionFrontier --> EvaluateUnderstanding

    state EvaluateUnderstanding <<choice>>
    EvaluateUnderstanding --> Clarify: material ambiguity
    EvaluateUnderstanding --> Consolidate: evidence sufficient
    EvaluateUnderstanding --> Blocked: required evidence unavailable

    Clarify --> MapDecisionDependencies: clarification received
    Consolidate --> ValidateUnderstanding
    ValidateUnderstanding --> Validation

    state Validation <<choice>>
    Validation --> Complete: knowledge sufficient for intended next decision
    Validation --> Investigate: actionable contradiction or material gap
    Validation --> Clarify: stakeholder decision required
    Validation --> Blocked: no useful learning or execution bounds reached

    Complete --> [*]
    Blocked --> [*]
```

## Working State

Maintain only the concerns that are material to the context, including when relevant:

* selected rigor: `lightweight`, `standard`, or `high-assurance`, with rationale;
* applicable and explicitly non-applicable knowledge concerns;
* need, business goals, desired outcomes, and success evidence;
* current state, future state, and material change gaps;
* work scope, product/software boundary, Original Change Boundary, and Current Change Boundary when useful;
* intended next decision or handoff and the smallest coherent knowledge batch needed to support it;
* material scope discoveries classified as clarification, necessary consequence, missing critical guarantee, explicit expansion/narrowing, or separate change candidate, with counterfactual scope rationale when material;
* applicable local requirements template/schema/notation when one exists;
* stakeholders, affected actors, and relevant authority;
* business events and business responses;
* domain terms, facts, business rules, and external constraints;
* candidate solutions or learning options when solution uncertainty matters;
* transition needs for migration, rollout, compatibility, cutover, training, or decommissioning;
* risks, dependencies, assumptions, unknowns, options, conflicts, and provenance;
* open questions and decisions required;
* when material, a transient decision map: each decision's prerequisites, source/authority, current resolution, impact on the next handoff, and questions unblocked by its resolution; conditional alternatives, material consequences, shared prerequisites, distinguishing evidence needs and unresolved/deferred/refuted paths where useful.

## Workflow

Follow the State Model.

* AssessContext applies `contexts/requirements/rules/tailoring.md`.
* Discover through Consolidate apply Strategic Framing, Scope and Solution Boundary, Change Boundary and Scope Drift, and Business Knowledge and Rules in `contexts/requirements/rules/requirements.md`.
* SelectInvestigation applies Problem Investigation and Decision Evidence from that rule and the conditional technique selection below. Investigate may proceed without a named technique.
* Do not restate those sections.
* MapDecisionDependencies through SelectQuestionFrontier apply the protocol below; it is an elicitation procedure, not a second source of business rules.

When security is material, consult the owning Rule and actual applicable Security Evidence. Use supported assets, actors, misuse and unresolved protection semantics as discovery inputs; do not adopt an advisory recommendation as stakeholder acceptance.

### Contextual investigation selection

Select only an approach that can change a material interpretation, evidence need, option comparison, risk, or next question. These are optional techniques, not a checklist or a mandatory sequence.

| Decision-relevant signal | Useful technique | Investigative result |
| --- | --- | --- |
| A symptom has an uncertain or contested cause | Fishbone (Ishikawa) or five whys where a causal chain is plausible | Competing causal hypotheses, counterevidence, and facts still needed; no asserted root cause without evidence |
| A proposed solution rests on hidden assumptions, or the problem breakdown may be incomplete | First principles; MECE as a coverage/overlap diagnostic | Supported constraints versus assumptions, meaningful gaps and overlaps without forcing false exclusivity |
| Several viable solutions or learning approaches require comparison | Decision matrix or cost-benefit reasoning, combining them only when necessary | Sourced criteria, known trade-offs, uncertain costs/benefits, and the decision authority; no invented weights or ranking |
| Failure could be consequential or hard to reverse | Pre-mortem | Plausible failure paths, critical guarantees, and verification or mitigation questions |
| A high-impact claim is uncertain but can be investigated | Hypothesis testing | Falsifiable claim, observable signal, proposed learning method, and decision it would inform; no claim that an experiment ran |
| A business outcome is known but the actors or behavioral contribution are unclear | Impact Mapping | Goal → affected actors → hypothesized impacts or behavior changes → candidate deliverables; retain assumptions rather than inventing stakeholder intent |
| Multi-actor domain behavior, events, policies, or exceptional paths are poorly understood | EventStorming-style domain exploration | Supported events, triggers, actors, policies, time boundaries, conflicts and missing links; do not claim a workshop happened |
| A desired outcome has multiple possible customer or stakeholder opportunities and solution ideas | Opportunity Solution Tree | Outcome → evidence-backed opportunities → candidate solutions → assumptions or proposed tests, without silently approving branches |
| Stakeholders disagree on what is wrong, who benefits, or who may decide | Soft Systems Methodology / CATWOE | Distinct stakeholder worldviews, transformation and constraints, with the authority conflict left visible rather than reconciled by invention |
| A goal is stated but evidence of success or how to observe it is unclear | Goal Question Metric (GQM) | Decision-relevant questions and supported metric definitions or collection unknowns; no invented targets, measurements or verification claims |
| A safety-critical control system may produce unacceptable losses | STPA-informed hazard exploration | Potential losses, hazards, control/feedback boundaries, unsafe action hypotheses and safety-authority questions; not a completed STPA or safety assurance |
| The problem type is uncertain and choosing the investigation approach is itself difficult | Cynefin or Kepner-Tregoe as provisional routing heuristics | An explicitly revisable investigation approach, not a forced complexity label or mandatory full analysis |
| Evidence already supports the next decision at the selected rigor | No specialized technique | Proceed to the decision frontier without analysis ceremony |

Select these techniques only when the relevant decision signal is present. Prefer a narrow question, event sequence, relationship list or comparison over a formal map, workshop or classification when it conveys the same knowledge. Do not imply that interviews, workshops, metric collection, experiments, hazard analysis or independent safety review occurred when they have not. Preserve relationships through the existing need, goal, actor, event, option, assumption, risk, decision and provenance semantics in `contracts/requirements.md`; no new artifact is required.

Use techniques in combination only when each resolves a distinct material uncertainty. After investigation, re-evaluate what remains unknown and stop when further analysis cannot change the next decision without new evidence or authority. Preserve proposed tests or experiments as learning options; elicitation alone does not authorize execution.

### Unexpected technical behavior during discovery

When elicitation observes a **specific existing-system failure** whose mechanism materially affects Current State, an available technical diagnosis may be consumed through `contracts/debugging-evidence.md`. If the mechanism is not yet supported and further diagnosis would change the next requirements decision, request a separately authorized Debugging investigation rather than imitating its code/log procedure here. Requirements still owns the expected business semantics, stakeholder decisions and Change Boundary. A technical trace does not prove what stakeholders intended; do not require a repository or Debugging for ordinary ambiguity.

### Decision-frontier interview protocol

The state model determines order and re-entry. The following are **selection
constraints**, not a second procedural sequence:

* **Materiality:** Include only decisions that could alter the Need, Change Boundary, requirements, critical guarantees or next handoff. Distinguish supported facts, stakeholder decisions, assumptions and conditional branches. Do not manufacture a full decision tree for trivial changes.
* **Authority and provenance:** Resolve factual prerequisites from inspectable sources. Preserve missing authoritative decisions or inaccessible evidence as unresolved. A missing authoritative business decision is not a fact the agent may infer.
* **Decision frontier:** Ask a question only after its prerequisite facts and decisions are settled. Two questions may share a round only if answering one cannot change whether, or how, the other should be asked. Prioritize pivots that reshape the next material decision; defer dependent, speculative or out-of-scope questions.
* **Bounded conditional exploration:** When materially different answers could reshape the Change Boundary, critical guarantees, requirements or subsequent questions, inspect plausible conditional consequences before selecting the next question. Retain them as hypotheses, not accepted stakeholder decisions. Prefer questions that resolve material uncertainty or unlock dependent decisions. Expand only decision-relevant branches; eliminate paths contradicted by authoritative evidence and defer paths with unsettled prerequisites. Relate paths through their common prerequisites and obligations rather than duplicating decisions. Resolve a shared prerequisite once against its authority and reuse it only where applicable. If a premise changes, follow the material dependencies (including shared ones) to reconsider affected paths and downstream conclusions; retain unaffected decisions with still-valid evidence. Distinguish deferred paths from paths refuted by evidence and from alternatives whose support remains unknown. Do not simulate stakeholder approval, exhaustively enumerate combinations or require branching for straightforward changes.
* **Interaction cost:** Explain why each proposed question matters. Present supported options and trade-offs; label recommendations distinctly from approved decisions and wait for authorized confirmation. Ask sequentially where dependencies or cognitive load warrant it.
* **Reconciliation:** After new evidence, update dependencies, provenance and the Current Change Boundary while preserving the Original Change Boundary baseline. Reopen previously settled decisions when contradicted. Before classifying a material discovery as a necessary consequence or missing critical guarantee, apply the Counterfactual Scope Classification in `requirements.md`: test whether excluding it would prevent the original objective or violate an evidenced critical guarantee. If that result cannot be established, keep the classification unresolved rather than using relatedness or implementation proximity as proof. When accepted scope decisions accumulate materially, compare Current against Original, classify the aggregate delta, surface the resulting footprint, and obtain aggregate boundary confirmation before downstream external publication or mutation. Do not treat incremental approvals as permanent authorization or disguise an adjacent need as clarification.
* **Sufficiency and stop:** Stop on sufficiency, not exhaustive interviewing: exit when the next material decision is supported at the selected rigor and retain explicit unresolved or deferred branches. A missing critical guarantee, conflicting authority or material semantic ambiguity blocks only the affected path.

The decision-tree/frontier technique draws on [Matt Pocock's grilling skill](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md); the toolkit's tailoring, scope authority and stop criteria remain canonical.

For material durable requirements knowledge, apply the Requirements Rule's Durable Requirements Knowledge section. Preserve relevant authoritative source revisions, identities and dependencies, distinguish proposed and accepted semantics, and report documentary impact and unresolved conflicts through the existing requirements handoff. No repository or tracker mutation is inferred.

For work-item inputs, apply the Requirements Rule's Work Items and Knowledge Recovery section before judging source sufficiency. Use supported knowledge and target only material unresolved meaning within the existing scope and handoff.

## Output

Produce an elicitation handoff conforming to `contracts/requirements.md`. Include the selected rigor and applicable concerns when material, plus supported strategic framing, Change Boundary and material scope changes when used, stakeholder/domain knowledge, constraints, risks, assumptions, options, conflicts, provenance, local representation convention when applicable, and open questions.

Do not silently convert unresolved intent into formal requirements, architecture, backlog items, or software scope.

## Stop Conditions

Stop only the affected line of work and surface the issue when:

* a materially required stakeholder perspective or authoritative source is unavailable;
* conflicting evidence cannot be resolved within the authorized interaction;
* continuing would require inventing material stakeholder intent;
* product/software scope would have to be assumed without evidence;
* the requested scope exceeds the available authority or evidence;
* a material Change Boundary expansion or narrowing requires authority that is not available;
* repeated clarification or discovery attempts are not producing useful learning.
