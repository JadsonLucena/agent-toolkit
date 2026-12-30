---
name: implement
description: "Coordinate a software change toward a requested delivery stage, from requirements and backlog through design, implementation, tests, code review, and pull requests. Each mutation needs authorization."
---

# Implement

## Intent

Coordinate a change from Requirements and backlog through Design, Implementation, Testing, Review, and PR creation, or stop at the requested delivery stage.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Select the Delivery Coordinator and its cross-context workflow.

* An explicit operational or outcome feedback request without a delivery target routes only the read-only `assess-feedback` capability. For a request limited to an existing PR's feedback or checks, select the separate Git capability (`/fix-pr`) without applying the implementation default.
* Resolve the stopping stage from an explicit `target_stage`, then unambiguous natural-language intent, then a still-applicable explicitly retained prior target for a genuine resumption. For a new explicit invocation of this Command with no other stage or read-only intent, default to `target_stage=implemented`; the invocation itself expresses implementation intent. For example, `/implement TASK-123` selects `implemented` without a redundant stage question. An explicit end-to-end request through PR creation selects `target_stage=pr-created`. A task ID alone without an explicit invocation or unambiguous delivery intent, a workflow name mentioned rather than invoked, or an inferred desire for completion does not select a stage. Conflicting stage and operation instructions or material ambiguity require a focused clarification; remain read-only until resolved.
* Apply the following intent examples (not additional authorization): planning → `planned`; technical design → `designed`; implement → `implemented`; implement and review → `reviewed`; prepare PR locally → `pr-prepared`; implement and create PR → `pr-created`. Stop at the requested milestone. Reject an unsupported target, including one restored from a checkpoint, before applying defaults or editing. A request to merge is outside Delivery and cannot imply PR creation.
* An explicit read-only assessment request remains read-only; do not apply the implementation default to it. An explicit implementation invocation with an identified, unambiguous work item expresses scoped implementation intent, subject to source/scope reconciliation, inherited restrictions, runtime permissions and the approved Design Plan. If material mutation authority is still missing, remain read-only and request only that missing decision. The default selects a stage, not blanket mutation authority.
* Communicate the resolved target and material operation limits before mutation without redundant confirmation for unequivocal intent. If the target or authorized mutation scope is absent, assess readiness read-only and request only the missing material decision.
* A target stage alone does not authorize code mutation. Once implementation mutation is authorized, verified in-scope atomic intentions may be locally committed under Git rules unless expressly prohibited.
* An explicit, authorized PR-creation request can include initial non-force publication of its required, unpublished source branch under Git policy; implementation or a mere target stage never implies push. Updating existing remote refs, merge, release and deployment require separate authorization. Routed specialists retain their own checks and authority gates.

## Uses

* Agent: `contexts/delivery/agents/delivery-coordinator.md`
* Skill: `contexts/delivery/skills/coordinate-delivery/SKILL.md`
* Rule: `contexts/delivery/rules/delivery.md`
* Optional input contract: `contracts/requirements.md`
* Optional input contract: `contracts/work-item.md`
* Optional input contract: `contracts/design-evidence.md`
* Optional input contract: `contracts/test-basis.md`
* Optional input contract: `contracts/test-evidence.md`
* Optional input contract: `contracts/review-evidence.md`
* Optional output contract: `contracts/outcome-evidence.md`

A requested implementation target requires the approved durable `contracts/design-plan.md` before source/test/documentation/configuration edits. Preserve the already resolved target and restrictions while waiting for explicit approval of the presented version; do not ask again for an unchanged target.

## Inputs

* Change objective, approved scope and current artifacts or source references.
* Optional operational feedback or observed outcome references, with expected/actual behavior and source/revision identity when known; feedback assessment alone is read-only.
* Resolved `target_stage` (explicit, unambiguous intent, applicable retained target or explicit invocation default as above): `planned`, `designed`, `implemented`, `reviewed`, `pr-prepared`, or `pr-created`. This last stage requires an explicit request to create PRs and permits bounded initial branch publication only when necessary and authorized.
* Existing repository snapshot, stage evidence, accepted source and scenario references with revision identity, Git-owned PR plan/Boundary when available, local-commit restrictions and blockers when known. Missing source material is retrieved only when relevant and authorized.
* Runtime capabilities, intended PR base/head and PR publication state, pre-publication evidence, applicable repository protections, and resource/approval limits when known.

## Output

Report the actual stage, source revisions, next owner, specialist handoffs, blockers, and pending decisions. Include verified commits (or uncommitted/blocked state), applicable checks and Code Review evidence, and PR plan/publication status when observed. For `pr-created`, report the verified PR identity, head/base, Draft or ready state and applicable handoff results, then stop. Do not monitor CI, reviews or approvals, pursue a merge or infer task completion.

Include the immediate individual acceptance checklist handoff (including partial assessments on FAIL/INCOMPLETE) and each applicable PR/item association result: exact PR identity/head/base, mapping, observed native or other representation, reused/applied/pending/failed/unknown outcome and reason. Report tracker effects separately from Review and PR success; resume any advance-approved conditional batch through Backlog Publication at its approved milestone.

## Boundary

Default is read-only assessment when the target or material mutation authority is absent, or read-only intent is explicit. A target stage alone does not authorize code mutation or commits. Authorized implementation may include verified local commits but does not by itself imply push or PR publication. A separate explicit request to create PRs can include only the required first-time branch publication under Git policy; merge, release, deployment, unrelated third-party transmission and acceptance of a business outcome remain separately authorized. A PR ready for review requires current applicable tests/lint and a complete Review advisory PASS under Git policy; an explicitly authorized remote Draft still requires passing pre-publication tests/lint and Code Review unless an explicit user-only Draft waiver applies; local preparation may disclose unresolved gaps without publication. A target stage expresses intent, not blanket tool authorization; escalate missing permission before effects.
