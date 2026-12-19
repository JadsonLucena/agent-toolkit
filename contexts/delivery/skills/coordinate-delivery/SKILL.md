---
name: coordinate-delivery
description: "Coordinate or resume a software increment toward an authorized target stage. Select only needed requirements, design, implementation, testing, review, and PR handoffs using current evidence."
---

# Coordinate Delivery

## Purpose

Carry a change toward the explicitly authorized target stage, selecting only the required specialist capabilities and preserving decisions and evidence across handoffs.

## Authority and source-loading boundary

- An end-to-end target is not blanket mutation authority. Scoped implementation may permit verified local commits; **an explicit PR-creation request permits only the necessary first non-force publication of its exact unpublished topic branch** under Git's policy. A target stage or implementation alone does not authorize push. Existing remote updates, merge, release and deployment remain separate decisions.
- Before delegating a material action, retrieve the **next owner's applicable canonical Rule and procedure** if they are not already verified in the active context. Do not substitute a coordinator's summary or the model's prior knowledge for an unread gate. Load only what the next decision needs.

## Uses

* Rule: `contexts/delivery/rules/delivery.md`
* Optional Skill: `contexts/delivery/skills/assess-feedback/SKILL.md`
* Input contract: `contracts/requirements.md` when available
* Input contract: `contracts/work-item.md` when available
* Input contract: `contracts/design-evidence.md` when available
* Input contract: `contracts/design-plan.md` before implementation mutation
* Input/output contract: `contracts/test-basis.md` when available
* Input/output contract: `contracts/test-evidence.md` when available
* Input/output contract: `contracts/review-evidence.md` when available
* Optional input diagnosis: `contracts/debugging-evidence.md`
* Optional output contract: `contracts/outcome-evidence.md`

## Working State

Obtain or inherit the [execution-scoped model-selection choice](../../../../contracts/execution-preference.md) at each logical root, reusing verified session preference when applicable; pass its identity, workspace, mode, provenance and revision through every specialist handoff, retry and continuation without re-prompting while the choice remains valid. If unselected or no longer valid, reconcile through the canonical contract before specialist execution. Keep the preference separate from approved Design Plan content and mutation authority. If native automatic routing is unavailable, preserve model/effort settings and disclose fallback once.

Preserve a small slice-scoped context selection: source and baseline references, accepted Change Boundary, applicable scenarios and critical guarantees, needed design/code/test references, checked revision/freshness, missing sources and the current owner. Keep references separate from verified retrieved content.

Track the governing Product Slice or learning objective, source obligation/scenario identities, contributing PR Boundaries and their actual integration status, integrated target revisions and cross-PR verification evidence when material, alongside the next step.

Resolve the stopping stage and communicate effective operation limits under the Delivery Command before mutation. Preserve the target resolved by the Delivery Command, including its explicit invocation default; do not re-interpret an identified work item as an ambiguous stage after that resolution. If the request is only a task ID without resolved delivery intent, or material scope or authority is ambiguous, clarify and remain read-only. Track the requested `target_stage`, authorized operations and restrictions, Change Boundary, source baseline and slice readiness. Preserve PR Boundary, actual head/base, verified commit SHA (or verified no-change/uncommitted/blocked state), checks, Code Review profile/verdict, publication and merge status, external effects, blockers and next owner. Record outcome evidence separately from technical milestones. When applicable, retain the shared execution allowance, actual attributable consumption, unavailable measurements and outstanding or canceled specialist work for the next handoff. Never invent checkpoint persistence.

On entry or a new invocation, reconcile the relevant available prior handoff, including blockers and restrictions, against actual current source/repository state, intended target and current authority. Reuse contract-eligible evidence; refresh only invalidated or missing obligations. When another Command is requested, preserve the applicable handoff without making the Coordinator mandatory; do not treat a Command switch as a fresh authorization budget or a cleared blocker. If history is inaccessible, state the limitation and reconstruct only what the current operation requires.

## Optional Runtime Integrations

A host with authorized local source access may call
`adapters/context/native.py` to prepare a bounded, source-linked pack for
the already selected slice. These retrieved references are not authority,
complete coverage or a second specialist workflow.

If the host has explicitly authorized private local persistence and SQLite is
available, `adapters/delivery/checkpoints.py` may persist and read
execution metadata and uncertain external effects. A restored checkpoint
**never grants execution** or approval: reconcile current Git/source versions,
authorization, independent evidence and real external effects before any
further mutation. Do not replay an unknown external effect. If unavailable,
report that durable resumption is unavailable and continue the native
procedural workflow only where safe.

## Workflow

The five Delivery decisions below form the **coordination loop**, not replacement procedures for specialist capabilities. Select only the next necessary authorized stage; the selected owner applies its canonical rules, checks and operation-specific gates.

```mermaid
flowchart TD
    Inspect["1. Inspect objective, target stage, authority and current evidence"] --> Reached{"Requested stage supported by current evidence?"}
    Reached -->|Yes| Done["Report observed stage and separately pending outcomes"]
    Reached -->|No| Select["2. Select next necessary specialist and authorized operation"]
    Select --> Allowed{"Required source, capability and authority available?"}
    Allowed -->|No| Block["Stop affected path; report blocker and next owner"]
    Allowed -->|Yes| Handoff["3. Pass relevant slice context, source revisions and critical guarantees"]
    Handoff --> Specialist["Specialist executes canonical workflow and gates"]
    Specialist --> Reconcile["4. Verify actual result, evidence freshness and external effects"]
    Reconcile --> Decide{"5. Supported next decision?"}
    Decide -->|Verified progress; more work| Inspect
    Decide -->|Actionable new evidence or changed safe strategy| Inspect
    Decide -->|Unsafe, unverified, no progress or bounds reached| Block
    Decide -->|Requested stage evidenced| Done
```

The main diagram deliberately omits specialist-internal transitions. Route planned to Requirements, designed to Design, implemented to Implementation, reviewed to Code Review after applicable verification through Testing or authorized checks, and pr-prepared, pr-created or integrated through Git-owned preparation, publication and integration handoffs below. These routes do **not** grant additional permissions or allow a later-stage claim without its own evidence.

This workflow routes existing specialists without replacing their procedures or gates. Requirements owns elicitation, validation, and backlog; Implementation owns test-first TDD as the preferred strategy for testable behavior (with justified exceptions) and atomic Git commit handoffs; Review retains the sole technical verdict; Git owns PR planning, preparation, creation, and merge. Route Requirements composition to the Requirements owner using the applicable canonical Requirements Skills. The logical Requirements Command is a user entry point, not an internal dependency or an assumed host alias. Verify the selected capabilities are available rather than relying on an uninstalled command. Routing grants no new permissions and implies no tool execution. For an authorized standalone refactoring initiative, select Requirements only when source behavior, governing scope or preservation obligations need clarification; select Design for material structural alternatives, migration decisions or technical gaps; compose a mandatory proportional execution plan even when no new Design is needed; Implementation owns the outer mutation lifecycle, baseline, integrated checks and Git handoff; select the Refactoring Engineer's read-only assessment when materially useful and compose its bounded apply-refactoring procedure through Implementation for authorized structural work. Consume refactoring-evidence as evidence rather than completion or authority; Review independently assesses the final diff. Do not require an invented RED or a full Requirements-to-Design ceremony for an already bounded, low-risk structural change.

Debugging is a cross-context **conditional evidence-producing capability**, not a mandatory Delivery stage. If observed technical failure blocks a requested authorized stage, Delivery may route an explicitly scoped, read-only investigation and consume the resulting `contracts/debugging-evidence.md`, checking source identity and diagnosis limits. Any subsequent correction remains separately authorized and Implementation-owned; stakeholder semantics, architecture, tests and Review verdicts retain their owners.

## Transition Contract

**Read the [Delivery transition contract](references/transition-contract.md) before executing, resuming, or claiming a cross-context stage transition.** Apply only the relevant T01–T13 rows (including T04A before mutation) against current evidence and operation-specific authorization. A simple read-only readiness assessment need not load unrelated transition details. If this reference is unavailable, stop the affected transition rather than guessing its gates.

Preserve plan identity/version/digest, verified approval, active intention, observed execution record and pending blockers through the handoff. If the plan is absent or stale, apply the shared composition in the Design Plan Contract using [execution planning guidance](references/execution-planning.md); request Design only for material technical decisions or drift. Present the reconciled plan and stop affected mutation until approval is verified; preserve original target and permissions. A requested `designed` target can stop with evaluated Solution Design alone; it does not imply execution planning or approval.

### T04A — Host-visible plan presentation

Before asking for plan approval, discover how the current host presents a plan that a person can validate and then execute. Look at the host's own instructions, skills, commands, and tool schemas available in this session. Publish the same portable plan there, including plan_id, plan_version, and content digest. Use that host action (for example Cursor Build) as the approval of that exact version. A chat summary only points to the artifact. If the session exposes no such surface, write one accessible plan artifact in the host's documented fallback and wait for an explicit approval of that same version and digest. Do not start implementation, tests, docs, or configuration edits before that approval. Writing the artifact is not approval. Silence is not approval. A material change needs a new version, a new digest, and a new approval. Approval of the plan does not grant merge, force-push, or updates to an already published branch.

Apply the Design Plan Contract's discovery order and approval-binding requirements. Do not end the presentation turn with only a chat approval request when a native surface exists. A native action counts only when trusted evidence binds it to the exact presented payload; a failed native presentation or an unbound event is not evidence of absence. Preserve the presentation reference and trusted approval evidence through resumption; direct entry uses the same canonical contract.

## Git Planning and Commit Handoffs

* Before any implementation mutation of a composite initiative, request Git's read-only `plan` via `contexts/git/skills/manage-pull-request/SKILL.md` unless the PR Boundary is already current. Pass the resulting scope, base and dependencies to Implementation without expanding authorization.
* During Implementation, resolve local-commit permission from scoped implementation authority and caller/repository restrictions, then pass the effective permission to Git for verified intentions with actual changes and await its actual verified commit SHA or explicit blocked/uncommitted state. For a verified whole-intention no-op, consume the no-change evidence and reconcile remaining dependencies and PR mapping under the Design Plan Contract before routing further work. Do not schedule a review/publication of nonexistent changes or claim an unachieved target; report the actual no-change outcome and any remaining obligations. A plan's silence is not a commit prohibition, but a target stage alone grants no mutation authority. A requested commit or passing check alone never establishes commit success.
* After Implementation, use Code Review and the Git `prepare` operation as separate stages. A separately authorized `create` request may include only Git's bounded first-time source-branch publication; updating published refs, merge, release and deployment require separate permissions.

## Integration Handoffs

* After Implementation, route final code/commit identity and verification evidence into Integration; collect missing authorized checks (including applicable build) under the shared verification-scope policy in `contexts/git/rules/git.md`: affected scope for intermediate rounds, full applicable pipeline for PR readiness/publication. Then request Code Review through Review's `contexts/review/skills/review-change/SKILL.md` with `contracts/review-evidence.md`. Review owns the single verdict; the Git PR readiness rule decides which evidence permits a ready PR.
* A contract-eligible advisory or valid stronger gate Review `PASS` on the exact final head/base and full diff permits Git `prepare` for ready status when other checks pass. On missing, stale, `FAIL` or `INCOMPLETE` evidence, route correctable work to its owner and reverify affected outputs; a local Draft preparation may record gaps, but **stop before any PR-purpose push (including the first non-force push) and before remote PR creation (including Draft)** until the required Review and checks pass; report the blocker. A plan/to-do or user request to review and create a PR is not a completed Review stage.
* Preserve the actual validated Review record and its receipt through the existing evidence handoff/checkpoint `evidence_refs` where available. Recover the record and independently retained receipt, not just a review ID, for the next round; route them to Review under the Review Continuity policy. A checkpoint reference is not authentication; missing, stale or untrusted records require full investigation. Do not invent storage or a trusted receipt.
* Git owns PR `prepare` and separately authorized `create`. A request for `pr-prepared` stops before publication; a request for `pr-created` stops after verifying the remote PR and reconciling the applicable association handoff under the Delivery Rule. Route the scoped handoff to Backlog Publication when needed, without inferring tracker authorization or requiring a new backlog; report pending links separately from the achieved PR milestone. **Before `create`, Git verifies the intended source branch exists on the correct remote at the exact reviewed head and confirms the intended base.** If unpublished, Git may perform only the necessary initial non-force branch publication permitted by the explicit PR request, subject to repository policy, no-push restrictions and exact destination-ref absence. If any condition is unmet, stop and report the blocker; always reverify remote identity before creation. Never infer updates to existing remote branches, force-push or merge from PR creation.
* For an **existing published PR**, check its current remote head/base and pre-PR review/check evidence. If stale, revalidate through the same verification and Review owners, but **resume the existing PR** instead of routing to another `create`. Reconcile pending applicable work-item associations under the Delivery Rule. Never implicitly convert an existing Draft to ready, and do not claim that a fresh Review authorizes its remote status change. A correctable defect returns to its owner; unverified readiness remains explicitly pending.
* After creation or resumption of an existing PR, collect actual post-PR checks and required approvals for the current PR head/base. If code changes, return affected work to Implementation and revalidate necessary checks and Code Review. Confirm **separate merge authorization** after technical prerequisites, then merge only through the Git owner when repository protections are satisfied and verify the resulting target branch before reporting `integrated`.
* Evaluate Product Slice-wide technical completeness after an observed merge **only when applicable**. A safe merged Architectural Slice/PR is still a valid integration result even when a broader Product Slice is incomplete or cannot yet be verified.

When reviewing, testing or integrating planned work, pass the exact approved plan reference plus only relevant decisions, critical guarantees, intention/PR and verification-obligation references. Retrieve full sections on demand. Reconcile the Definition of Done against actual test, review, commit and PR evidence, distinguishing technical completion from business acceptance; retain deferred obligations and unknowns.

On every applicable Review return, before continuing or returning the blocked technical result, apply the Delivery Rule's Acceptance evidence coordination section. Route the scoped handoff to Backlog Publication for its preview and separately authorized effects, or retain/report pending synchronization. Reuse verified equivalent effects; do not defer this handoff until merge or require a PR first. Keep the existing Review/Git gates and the technical result unchanged.

## Slice-Scoped Context Handoffs

1. Identify the next authorized slice, target decision and intended specialist. Reuse its `context_id`, `change_boundary_ref`, `scenario_refs`, `source_baseline_ref`, `slice_ref` and other existing contract references when available; do not invent IDs or require a new file.
2. Assemble only the material goal, accepted scope, expected observable result or learning, relevant constraints and **critical guarantees**, versioned source references, unresolved decisions, and evidence needed for that specialist. Retain dependency and parent-goal references when omitting detail would mislead.
3. For details not yet needed, pass an actionable source reference rather than copying entire histories, transcripts or unrelated files. Retrieve additional code, rules, examples or test evidence **on demand** using authorized tools; distinguish referenced, actually retrieved, and verified information.
4. Reconcile the source baseline, material decisions, shared contract and actual code/PR revision at the receiving handoff, resumption and pre-gate use. If new evidence invalidates an assumption, reselect the affected context and request updated specialist evidence instead of silently preserving an obsolete summary.
5. If a relevant source, authority or critical guarantee cannot be verified, report the gap and next owner; block only the dependent decision. Never solve a context limit by dropping safety or acceptance obligations or by requesting unauthorized secrets/remote data.

This procedure reuses `contracts/work-item.md`, `contracts/design-evidence.md`, `contracts/test-basis.md` and existing source identifiers; it does **not** define a new context-packet contract or mandate a retrieval engine.

For material documentation, pass existing artifact references and relevant sections/dependencies, distinguishing proposed, accepted and realized knowledge. Reconcile versions at the receiving handoff and after compaction; expand targeted retrieval only when needed and authorized. Apply the Delivery Rule's Slice-Scoped Context Integrity and Product Slice Continuity policies; carry unresolved material documentary obligations into the existing completion evidence.

Apply Delivery's Slice-Scoped Context Integrity guidance for externally authored items. Select only necessary authorized recovery/refinement and preserve source authority, unresolved gaps, existing item identity and any scoped documentary obligation. No formal artifact prerequisite or new stage.

## Optional Feedback Handoff

When an observation about agent/tool/workflow execution or an actual product outcome is supplied, or when material new evidence arises at a specialist handoff, use `contexts/delivery/skills/assess-feedback/SKILL.md` if feedback assessment would inform the next decision. This is an optional read-only side path, not a mandatory stage, extra Code Review verdict or license to repeat the Delivery pipeline. After assessment, route proposed work to its canonical owner; resume an affected stage only with fresh evidence and appropriate authorization. Do not treat a feedback record as an accepted source baseline or claim that downstream fixes have happened.

## Product Slice Completion Handoff

* For a Product Slice spanning multiple PRs, reconcile each required PR's actual merge status and target revision with the original Work Item, Change Boundary, and accepted scenario or learning objective. Explicitly account for pending, deferred, removed, and superseded obligations based on authorized decisions.
* Verify the combined result when cross-PR interfaces, behavior, migration, or guarantees can interact. Use real integrated-snapshot test evidence or an appropriately scoped verification source; green PR checks alone do not establish combined correctness. When the overall slice is not complete or its evidence is unavailable, report the exact remaining scenarios and next responsible owner.
* Return separately the **PR integration status**, **Product Slice technical verification status**, **business/stakeholder acceptance**, and **outcome observation**. Never infer acceptance, rollout, or value from merged PRs. A learning slice can instead close with an evidence-backed learning result and a recorded decision, not a fictional feature delivery.

## Output

Report the actual reached stage, per-slice completed and blocked work, applicable source, implementation and PR head/base identities, PR Boundary, Git-verified commits or explicit verified no-change/uncommitted/blocked state, specialist evidence, Code Review profile/verdict and tested scope where performed, readiness and remote PR status when available, post-PR checks/approvals, merge verification only when observed, Product Slice coverage and integrated-behavior evidence or explicit incompleteness when applicable, pending authorizations, recovery risks, next owners and unresolved outcome observations. When supplied, report an optional `contracts/outcome-evidence.md`-compatible observation handoff; never fabricate deployment or results.

## Boundary

Never silently expand scope, execute an unapproved mutation, promote self-review to independent gate, replay unsafe side effects, publish branches beyond Git's defined first-publication scope, create/merge PRs, deploy, release or claim operational effectiveness without corresponding authorization and evidence.

## Stop Conditions

Stop the affected path on missing material authority or source meaning, stale evidence that cannot be refreshed, unsafe shared writes, unknown side effects, repeated non-progress, or mandatory checks that cannot run. Apply the Delivery Rule's Controlled Coordination and Recovery section for shared bounds, partial results and cancellation. Preserve completed independent work.
