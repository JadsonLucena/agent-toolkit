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

* “Fix confirmed findings” permits scoped local corrections under the current approved Design Plan and normal Implementation and Git commit rules. If the plan is absent or stale, reconcile and present the bounded correction plan for approval before edits.
* “Publish those fixes to this PR and resolve the corresponding threads” additionally requests an update to that verified source branch and resolution of those eligible threads. Apply the existing publication checks and Review. Clarify ambiguous targets or effects before acting.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/handle-pr-feedback/SKILL.md`
* Rule: `contexts/git/rules/pull-request.md`
* Rule: `contexts/git/rules/git.md`

## Inputs

PR number in a known repository, URL or unambiguous existing PR from context. Optional review, thread, check or revision references, desired actions, restrictions and prior evidence.

## Output

Report the inspected revision, findings and check causes with evidence, actual local and remote changes, unresolved items and any decision needed.

## Boundary

Analysis grants no writes. Permission to correct does not imply push. Treat a PR branch update, public reply, thread resolution and remote CI rerun as separate permissions. Never resolve by bulk status or infer permission to force-push, create another PR, merge, release, deploy or monitor continuously.
