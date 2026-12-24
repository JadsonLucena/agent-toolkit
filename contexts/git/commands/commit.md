---
name: commit
description: "Create verified atomic commits for an explicitly authorized change set. Use for local commit creation, never implicit push, merge, release, or history rewrite."
---

# Commit

## Intent

Create one or more safe, atomic semantic commits from an explicitly authorized set of repository changes.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command authorizes commit creation only for the defined change scope. It does not authorize push, merge, tag, release, remote-ref mutation, or rewriting published history.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/create-semantic-commits/SKILL.md`
* Rule: `contexts/git/rules/git.md`
* Rule: `contexts/git/rules/semantic-commit.md`

## Inputs

* Authorized change scope.
* Repository state and conventions.
* Optional developer intent, requirement, issue, or work-item references.
* Optional verification constraints.

## Output

Verified atomic commits, commit identifiers, verification evidence, remaining repository state, and any blocker or unresolved semantic ambiguity.

For implementation-origin changes require the approved Design Plan and verified pre-edit evidence under `contracts/design-plan.md`. Explicit post-hoc commits are limited to independently existing changes with supported provenance; unknown origin or unresolved prior blockers must not be silently bypassed.

## Boundary

The staged diff and verified repository state remain authoritative for what is committed. If semantic intent or change partitioning is materially ambiguous, ask before committing. Authorization does not silently expand to adjacent Git mutations.
