---
name: semver
description: "Assess API compatibility and repository release policy to recommend a SemVer increment. Use for version analysis without tagging or release mutations."
---

# SemVer

## Intent

Determine the semantic-version increment supported by verified compatibility impact and repository release policy.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

This command performs version analysis only. It does not authorize editing version files, creating commits, tagging, pushing, publishing, deploying, or releasing.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/determine-semantic-version/SKILL.md`
* Rule: `contexts/git/rules/semantic-version.md`

## Inputs

* Current version and repository release policy.
* Relevant changes and public compatibility evidence.
* Optional requirement, work-item, issue, or release context as supporting evidence.

## Output

Current version, proposed increment, resulting version when computable, compatibility rationale, supporting evidence, and unresolved ambiguity.

## Boundary

If compatibility impact, public API boundaries, or release intent is materially ambiguous, ask the developer or release owner rather than guessing.
