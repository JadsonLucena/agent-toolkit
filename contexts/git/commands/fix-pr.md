---
name: fix-pr
description: "Assess review comments, threads and failing checks on an existing PR. Read-only by default. Correct or publish only explicitly requested changes."
---

# Fix PR

## Intent

Handle a bounded request about feedback or CI on an existing pull request. Git coordinates the work and reports the observed result.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

`/fix-pr #123` selects read-only analysis. A narrower question limits the inspection. Additional instructions select only the requested operations under the Existing PR feedback rule.

* “Fix confirmed findings” permits scoped local corrections under the current approved Design Plan and normal Implementation and Git commit rules, without pushing, replying, or resolving threads unless publication or a PR update is also requested. If the plan is absent or stale, reconcile and present the exact bounded correction plan through the Design Plan Contract’s host discovery/native presentation and trusted approval procedure before edits; when applicable, offer an optional separately approved conditional tracker batch in the same presentation.
* A request to fix review findings and publish or update the existing PR (for example, “Fix confirmed findings and publish the improvements to this PR” or “Fix the review findings and update this PR”) includes the guarded update to that verified source branch, a public reply on each handled review thread (stating what changed, the published head SHA and evidence, or the evidence-backed reason for `invalid`, `obsolete`, or `out-of-scope`), and resolution of each handled thread after the reply is published. Apply the existing publication checks and Review. Clarify ambiguous targets or effects before acting.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/handle-pr-feedback/SKILL.md`
* Rule: `contexts/git/rules/pull-request.md`
* Rule: `contexts/git/rules/git.md`

## Inputs

PR number in a known repository, URL or unambiguous existing PR from context. Optional review, thread, check or revision references, desired actions, restrictions and prior evidence.

## Output

Report applicable plan identity/version/digest, host presentation and approval disposition; the inspected revision, findings and check causes with evidence, actual local and remote changes, per-thread reply and resolution states after re-read, threads left open with reasons, unresolved items and any decision needed.

Report individual acceptance checklist effects from the immediate Review handoff, plus per PR/item association results after a verified update (actual PR repository/ID/URL, head/base and mapping), including reused, applied, pending, failed or unknown and reasons. Resume any approved conditional batch through Backlog Publication at its specified milestone; do not infer tracker authority from this command.

## Boundary

Analysis grants no writes. Permission to correct locally does not imply push, reply, or thread resolution. An authorized fix-and-publish request for an existing PR includes the guarded source-branch update, public reply on each handled review thread, and resolution of each handled thread after that reply; it does not grant merge, force-push, a new PR, release, deploy, continuous CI monitoring, or a remote CI rerun, each of which still requires its own explicit request. Never resolve by bulk status, never resolve before the remote head contains the verified remedy or the explanatory reply, and leave a thread open when the disposition is inconclusive, the remedy is incomplete, publication failed, the host cannot reply or resolve, or the user explicitly said not to reply or not to resolve.
