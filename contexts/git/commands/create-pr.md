---
name: create-pr
description: "Create a remote pull request after verified checks and review; when authorized, publish only its missing source branch. Never infer merge or force-push permission."
---

# Create PR

## Intent

Create a remote pull request using a verified head/base, truthful description, repository template/conventions and explicit readiness state. Publish the intended source branch only after the Pre-Creation Quality Gate passes, when needed and permitted by the Git-owned remote authorization invariant.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

**Before any remote action:** An explicit PR-creation request may include **only the necessary initial non-force publication of its unpublished source branch** to the verified hosting remote. Verify the exact intended source ref, remote and permission to create the PR. If the remote source is already at the intended SHA, reuse it without pushing. If publication is needed, confirm push is permitted and perform only the Git Rule's atomic creation conditioned on absence. Stop on missing permission, an ambiguous or divergent ref, or an unavailable required conditional write. Do not infer force-push, merge, release or deployment authority. Apply the Git-owned remote authorization invariant before acting.

Use only when remote pull-request creation is explicitly requested, with or without prior Delivery. Reconcile current evidence, scope, restrictions and blockers under the Git-owned workflow. **Before any PR-purpose push and before creating either a ready PR or a Draft**, satisfy the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md`, unless an explicit user-only Draft waiver applies. This request authorizes the missing Review-owned, read-only `/review/code-review` evaluation (`review_profile=advisory`) without a second authorization. Consume contract-eligible evidence under `contracts/review-evidence.md`; a bare PASS or missing, failed, stale, or incomplete material evidence blocks both operations, unless an explicit user-only Draft waiver applies. Route unresolved findings to their owner for correction and fresh review. Git does not perform Review internals.

Readiness, draft, and gate claims are the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md`. Execute that decision through `contexts/git/skills/manage-pull-request/SKILL.md` in `create` mode. Check discovery stays in `contexts/git/rules/git.md`. This invocation does not authorize a description that claims gate when that rule does not.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/manage-pull-request/SKILL.md` in `create` mode
* Rule: `contexts/git/rules/pull-request.md`
* Rule: `contexts/git/rules/git.md`
* Rule: `contexts/git/rules/gitflow.md` when applicable
* Optional contract: `contracts/work-item.md`
* Optional contract: `contracts/test-basis.md`
* Required review handoff contract: `contracts/review-evidence.md`
* Optional contract: `contracts/test-evidence.md`

## Inputs

* Intended source branch (local unpublished or already published) and verified hosting remote.
* Intended base branch.
* Prepared title/description when available, otherwise sufficient evidence to prepare them.
* Optional PR Boundary and traceability references.
* Existing Code Review `PASS` evidence for the intended revision with complete scope, if valid; otherwise obtain it under Invocation. Actual test/lint and established coverage results (or documented genuine non-applicability) must identify execution source and revision/scope; missing checks must be executed when authorized during preflight.
* Optional explicit draft/ready intent when repository policy does not determine it.

## Output

A verified remote PR result containing:

* PR identifier and URL/reference;
* repository and verified head/base;
* title and description used;
* draft/ready state;
* Code Review verdict and profile (`advisory` or `gate`), target/coverage, provenance, and applicable test/lint evidence;
* preparation and verification summary;
* relevant limitations, dependencies, and follow-up work.

If an equivalent open PR already exists, report/reuse it instead of creating a duplicate. Apply the PR Rule's Work-item traceability section: when a verified result carries supported item mappings, route the association handoff to the Backlog Publication owner (`contexts/requirements/skills/backlog-publication/SKILL.md`) under its own preview, approval and effect policy. Stop after confirming the remote PR and applicable handoff. Do not wait for checks or reviewers. Report actual PR state and association outcome separately; this invocation does not grant tracker mutation authority.

Also report individual acceptance checklist effects from the immediate Review handoff, including partial assessments on blocked Review, and each PR/item association disposition. At verified PR creation or reuse, supply actual identity/head/base and evidence to Backlog Publication for any applicable advance-approved conditional batch; report pending, failed or unknown effects independently without another approval for an unchanged eligible subset.

Consume the applicable approved `contracts/design-plan.md` PR boundary; verify intended head/base and planned intentions or explicitly eligible retrospective provenance. Missing mandatory plan evidence or unresolved prior blockers prevent remote publication, including Draft. Existing checks and Review requirements remain unchanged.

## Boundary

This command authorizes remote PR creation, the necessary read-only checks, and conditional initial publication of the exact source branch under Git's remote authorization invariant.

It does not authorize creating commits, updating existing remote refs, force-pushing, rewriting history, changing the implementation, changing the remote or source repository, assigning reviewers, applying labels or milestones, enabling auto-merge, merging, closing an existing PR, deleting branches, releasing or deploying unless separately authorized. A push explicitly prohibited by the user is never inferred from a PR request.

Do not push to open a PR or create **any** pull request, including Draft, when `contexts/git/rules/pull-request.md` does not allow that publication. Report the blocker. Do not claim gate in the description unless that rule says the gate is satisfied.
