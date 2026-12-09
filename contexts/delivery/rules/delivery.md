---
description: "Apply when coordinating authorized multi-context delivery, evidence-gated PR handoffs, recovery, or post-delivery feedback; preserve stage authority and specialist ownership."
alwaysApply: false
---

# Delivery Rules

## Composition and Ownership

* Delivery coordinates an explicitly multi-context engineering workflow; it does not own Requirements specification, Design decisions, Implementation lifecycle and behavior changes, Refactoring specialist transformations, Testing standards, Review verdicts or Git repository operations.
* Select only the next material capability from evidence actually available. A complete specification need not exist for unrelated slices; preserve shared guarantees and stop only dependencies affected by a material unknown.
* Consume neutral cross-context contracts and explicit inputs. Do not invoke another context's internal Agent or Skill merely to extract data, or duplicate their procedures.
* Distinguish specification validated, design ready, slice implemented, tests observed, Review verdict, PR ready, deployed and outcome demonstrated. A later claim requires current stage-specific evidence, not inferred progression.

## Authorization and Gate Integrity

* A Delivery request carries a resolved `target_stage` (from explicit or unambiguous intent under the Delivery Command) and operation-specific authorization. Communicate the resolved target and restrictions before mutation; clarify materially ambiguous or conflicting intent rather than guessing. Default to read-only assessment when execution scope is unspecified; a stage name alone never grants code mutation or commits. Once scoped implementation mutation is authorized, local commits of verified atomic intentions follow the Git default unless explicitly prohibited. Never infer push or PR creation from workflow naming or implementation permission. An **explicit authorized PR-creation request** can include its bounded first-time source-branch publication under Git's rule; merge, deploy and release remain separate.
* Route each authorized operation to its owning capability and honor its more specific boundary. A stage transition must not broaden permissions automatically, even when needed to finish the objective.
* Review owns the **single technical review verdict** and its recorded profile. An `advisory` review may be self-performed; only an externally attested `gate` establishes reviewer independence (see `contexts/review/rules/code-review.md`). Local checks, Code Review, and remote PR creation remain distinct evidence and authorization decisions.
* Freeze and revalidate applicable source baseline, changed-file state, tests, review target and approvals before consuming evidence. Invalidate only affected downstream claims when authoritative inputs change.
* Apply the architecture's Entry-Point Invariance and Cross-Invocation Continuity: preserve known Change/PR Boundary, source/scenario references, current checks, Review evidence, unresolved blockers, applicable shared bounds, restrictions and uncertain effects across Commands. Reconcile them with the new operation and actual target; do not silently erase them or grant authority on command switch. A later unambiguous user instruction can change a prior restriction only for its explicitly authorized operation. Recover only relevant available evidence; do not invent session history or require Delivery as intermediary for a direct Git operation.

## Execution Plan Composition and Approval Gate

* Own composition and lifecycle of the shared execution baseline under `contracts/design-plan.md`, distinct from the evaluated Solution Design. Select the required source-bound specialist contributions, reconcile dependencies and Definition of Done, persist and present the exact plan for human approval. Reuse the same shared composition for direct entry without requiring a Coordinator or duplicating specialist rules. No new Planning context.
* Select Design for a requested technical design target or material technical decisions/changed technical constraints; a minimal plan for a trivial/test/documentation change can record why no new design is needed. Standalone `designed` means technical readiness only; no execution approval or mutation is inferred.
* Use the Solution Design as a versioned contribution and preserve durable design/ADR/interface documentation separately from the operational plan. Technical evaluation is not human approval or Code Review.

* Before any implementation mutation require the durable approved `contracts/design-plan.md` version, even when no new design is needed. Preserve the requested target_stage and permissions across the approval boundary; pending approval stops edits, not read-only investigation. No redundant confirmation of already clear operation intent after approval. An approved plan does not grant new operation authority.
* Route material drift to the responsible planning owner (Design for technical changes; Requirements for changed meaning) and reconcile actual source/workspace and execution records on resume and command switch. Never waive missing approval due to a later command, downstream target or checkpoint. Apply Git's planned-intention and PR conformance policies without substituting Delivery for the specialist.

## Pre-Implementation PR Strategy and Git Handoffs

* On a composite initiative with plausible independent or stacked PRs, route the Git Engineer's read-only `contexts/git/skills/manage-pull-request/SKILL.md` `plan` mode **before the first implementation mutation**, following `contexts/git/rules/pull-request.md`. Reuse a current plan when valid; do not impose ceremony on a single coherent PR.
* Give Implementation the PR Boundary, authorized slice, intended base, dependencies, checks and resolved effective commit permission or restrictions as **evidence inputs**. Git's plan does not authorize implementing every proposed PR or any remote publication.
* When code already exists without a prior PR plan, ask Git to assess the actual diff during `prepare`; never claim that planning happened before mutation.
* Implementation detects each completed atomic intention; Git executes `contexts/git/skills/create-semantic-commits/SKILL.md` and returns a verified commit SHA or blocker. Delivery must not schedule dependent work from a merely requested, failed, stale or unverified commit handoff.
* Git planning, branch publication, PR creation and merging are distinct effects with distinct evidence. An explicit authorized PR-creation workflow can include only the necessary initial topic-branch publication under Git's remote policy; commits derive only from authorized implementation or an explicit commit request and still require verified Git evidence.

## Integration Readiness and PR Lifecycle

* After a bounded Implementation result, Integration verifies the actual intended head/base and applicable tests, lint, Code Review with its recorded profile, PR readiness, remote PR state, and eventual merge eligibility as **distinct evidence claims**. Implementation completion, a PR created and a change integrated into the target branch are not interchangeable.
* The Review owner issues the **single Code Review verdict**. For **any remote** PR, use the Git-owned `contexts/git/rules/pull-request.md` pre-creation floor: current applicable tests/lint and complete `review_profile=advisory` `PASS` evidence on the intended head/base, including the contract's mandatory execution and material investigation evidence. An advisory PASS is not a signed `gate` attestation.
* After failed or incomplete Code Review or verification, return the affected defect or decision to its actual owner (Implementation, Design or Requirements). Reverify the resulting code and revalidate the Review evidence for the changed scope and final revision before claiming readiness. Do not silently modify a requirement merely to satisfy Review.
* An explicitly authorized **remote Draft PR** must meet the same mandatory pre-publication tests/lint and Code Review `PASS` floor as a ready PR. A local `draft` preparation may report missing or stale evidence but does not authorize publication. Use remote Draft only for other unfinished activities or reviewer discussion after verification; do not use it to bypass the floor.
* Git owns `manage-pull-request` `prepare` and authorized `create` operations; Delivery sequences them **after** code implementation and applicable readiness investigation, without copying their internal verification or template procedure. A prepared PR is not a created PR, and a created PR is not merged.
* After remote PR creation, recheck required post-publication CI/checks, repository branch protections, independent approvals where required, and evidence freshness for the actual PR head/base. A changed head or relevant base requires proportionate revalidation; upstream checks are reusable only if still equivalent for the integration target.
* A merge requires separately authorized Git integration, all applicable repository protections and readiness evidence, and verification of the observed target state. Route the operation to Git's established branch/integration capability; do not make Delivery a new merge engine. When checks are unavailable or failed, or approval is missing, report the blocking status instead of merging.
* The target stage `reviewed`, `pr-prepared`, `pr-created`, or `integrated` reports only that specific observed milestone. Stop on the requested stage instead of automatically publishing or merging. Post-PR review/checks do not create a second Code Review owner or automatic merge authorization.

## Slice-Scoped Context Integrity

* Select context for the **next authorized slice and decision**, not every available document or an arbitrary fixed token quota. Start with source identity, the accepted Change Boundary, objective, relevant scenario/acceptance and critical-guarantee references, actual repository/decision versions, and current evidence or blockers when these are material.
* Reuse the neutral identities and evidence references in `contracts/work-item.md`, `contracts/requirements.md`, `contracts/design-evidence.md`, `contracts/test-basis.md`, and downstream evidence rather than inventing a mandatory slice-context schema or copying full source documents into every handoff.
* Prefer references to authoritative sources and **progressive, authorized retrieval** of affected code, dependencies, decisions, variants and test results when the next step requires detail. A reference alone is not evidence that the content was retrieved or verified.
* Context reduction must never remove relevant domain, security, privacy, financial, authorization, compatibility, data-integrity or operability guarantees required for the slice. If a critical source is missing, inaccessible, contradictory or stale, expose that limitation and stop or escalate the affected decision instead of guessing.
* At every material handoff or resumption, compare source baselines, shared contracts, repository revisions and decision authority. Invalidate only affected derived evidence when upstream meaning changes; do not substitute an old summary for a newly authorized source.
* Context selection and retrieval do not authorize broader investigation, source mutation, secret access or external data transfer; platform/tool permissions remain authoritative.

For the next authorized decision, pass plan/version/digest and relevant section references selectively under the Design Plan Contract. Do not drop critical constraints. Reconcile actual intention and commit/PR bindings, planned verification obligations, and technical Definition of Done before claiming completion; a planned check is not an observed result.

## Product Slice Continuity and Completion Evidence

* A Product Slice or use-case slice remains the supported behavioral or learning objective across its work items, Architectural Slices, implementation intentions, commits, and one or more PR Boundaries. These units have different completion and authorization semantics; one-to-one identity or size is not required.
* Where multiple PRs contribute to one Product Slice, preserve the original objective and the applicable scenario, acceptance, rule, quality, and critical-guarantee references. Determine which PRs are required for the currently authorized slice, which are integrated, still pending, intentionally deferred, or superseded; a PR merged alone never proves the overall slice is complete.
* For a material technical slice-completeness claim, reconcile the **integrated target revision(s)**, coverage of every committed obligation, and relevant cross-PR or cross-component interaction verification. Independent PR-level tests and Review verdicts do not prove the combined behavior. Report omitted scenarios, conflicting interfaces, inaccessible repositories, or missing integrated verification as incomplete or unverified—not as satisfied.
* Technical verification of the whole slice is distinct from stakeholder acceptance, activation, release, deployment, and observed business value. A learning slice may be complete through a supported experiment and recorded decision even without a new deployed feature; do not invent behavioral acceptance for learning work.
* An authorized merge need not be blocked merely because the larger Product Slice is unfinished, provided the PR independently satisfies integration safety and repository gates. Report **PR integrated / Product Slice still incomplete or unverified** and keep remaining obligations visible. Do not silently change the approved Change Boundary or drop guarantees to manufacture completion.

## Controlled Coordination and Recovery

* Preserve the current Change Boundary, target stage, authoritative source IDs, decisions, observed checks, side effects, blockers, completed stages and next owner when material. A host may persist these facts; no vendor-specific checkpoint format is canonical. At material handoffs, distinguish proposed work, actual action, attributable observation, and the decision that observation supports. A specialist claim without required corroboration is not a verified stage; preserve valid independent evidence and reacquire missing evidence only through an authorized path.
* A retry requires actionable new evidence or a changed, safe strategy and may not override a blocking decision, safety bound or cost/attempt budget. Stop and report when no material progress can be made. Carry applicable shared execution bounds into handoffs and reconcile attributable usage across specialists, retries and parallel work before scheduling another action. A delegation does not reset or enlarge the allowance. If a required limit cannot be reliably honored, block the affected action; absent optional telemetry alone does not prevent safe work under known limits.
* Distinguish specialist completion or runtime termination from evidence that the requested stage is reached. Reconcile partial results against all material obligations, preserve verified work, and stop or route remaining work only within current authority and bounds. Cancellation stops new work; preserve confirmed and unknown effects, including pending specialist work, for authorized reconciliation. Do not claim cancellation rolled back an effect.
* Checkpoints cannot undo commits, data writes or external effects. Resume only after reconciling actual repository and external state; do not replay a potentially non-idempotent mutation without confirming its effect.
* Prefer serial execution as the baseline. Parallelize only independent investigations or isolated slices with stable inputs, no uncontrolled shared writes, and an explicit reconciliation point. Runtime absence of safe concurrency does not reduce workflow completeness.

## Outcome Handoff

Use the optional `contracts/outcome-evidence.md` semantics to preserve actual post-delivery observations separately from technical completion. Delivery must not create an operations capability or assume business outcome authority.

* A successful technical review or PR-ready state is not proof that deployment occurred or the original business problem was resolved. Preserve the original objective, expected measurement and responsible observer when supplied.
* Post-delivery effectiveness and PDCA feedback require real operational observations and their authority; absent observations remain pending or unknown. Do not fabricate metrics or mandate a deployment/observability integration.
* Scope changes, requirements contradictions, unverified guarantees, material side effects and unresolved cross-context decisions route back to their actual owners, not to an unbounded coordinator loop.

## Feedback and Learning Integrity

* Feedback may arise during any SDLC stage or from later operational observation. Assess it only when it can inform a material decision; do not impose mandatory post-task retrospectives, a second Review verdict, or a new delivery-completion stage.
* Keep observations, expected behavior, source and revision identities, provenance, relevant safeguards, hypotheses, decisions and post-change validation distinct. An agent's self-report, a passing check and an outcome metric have different evidentiary meanings.
* Separate **operational feedback** about agents, tools, instructions and workflow from **outcome feedback** about product/organizational effects. Preserve `contracts/outcome-evidence.md` as the optional source-linked outcome handoff; no duplicate contract or provider-dependent memory store is required.
* Do not treat a recurring symptom as a proven root cause or a before/after correlation as causal proof. Assess representativeness, confounders, stale baselines, duplicate incidents and counterevidence at rigor proportionate to risk.
* Single-loop correction (execution under current rules) and double-loop inquiry (reconsidering governing assumptions, objectives or responsibility boundaries) are competing lines of investigation, not automatic reasons to rewrite canonical policy.
* A feedback hypothesis or proposed lesson has no normative authority. Route requirement meaning to Requirements/stakeholders, design to Design, code to Implementation, tests to Testing, review findings to Review, Git actions to Git, and business outcomes to the accountable observer/decision owner. Changing source, instructions, policy, tooling, remote state or external effects requires the separately applicable authorization and verification.
* Label an observed issue, an inferred cause, an authorized decision, an executed corrective action and an **independently observed effect** separately. A change without follow-up evidence is a hypothesis under test, not a proven improvement; missing or inconclusive evidence must remain explicitly unresolved.
* Reuse evidence IDs and source references; keep feedback records concise, avoid unnecessary retention of private transcripts and secrets, and do not promote unverified memories or agent self-reflections over authoritative sources.

## Foundational Guidance

Use the SDLC as a coverage model, SDD as a conformance discipline, PDCA as an outcome feedback loop, and dependency-aware flow as a scheduling strategy. None creates an extra canonical source of requirements or a mandatory full-document waterfall.
