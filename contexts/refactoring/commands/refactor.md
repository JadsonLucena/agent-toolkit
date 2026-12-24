---
name: refactor
description: "Assess or apply a specified behavior-preserving refactoring; read-only for assessment, scoped execution only with approved Design Plan. Not feature changes or PR review."
---

# Refactor

## Intent

Assess a structural opportunity or execute a bounded justified refactoring while preserving behavior.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Select the Refactoring Engineer. Resolve assess (read-only) or apply (explicit scoped mutation intent); absent or ambiguous mutation intent, remain read-only. Apply uses the existing Implementation lifecycle and mandatory durable approved Design Plan before any source/test edit. Use proportional read-only plan composition if absent; obtain explicit approval after presentation under the Design Plan Contract's Host plan presentation and approval procedure. Discover and use the actual native human-visible surface when available; a chat summary is not approval or a substitute. If no native surface exists, use the contract's accessible fallback. Require trusted approval bound to exact version/digest, revalidate on handoff, and stop for failed presentation, stale or unbound approval. Local commits follow the existing Implementation/Git policy only for verified authorized intentions unless prohibited; the inner transformation cannot commit. No mandatory Delivery Coordinator.

## Uses

* Agent: `contexts/refactoring/agents/refactoring-engineer.md`
* Skills: `contexts/refactoring/skills/assess-refactoring/SKILL.md`, `contexts/refactoring/skills/apply-refactoring/SKILL.md`
* Rule: `contexts/refactoring/rules/refactoring.md`
* Input contract: `contracts/design-plan.md` (apply)
* Output contract: `contracts/refactoring-evidence.md`

## Inputs

Bounded target, structural problem or requested transformation, relevant source and behavior, preservation obligations, current repository/workspace, operation permissions/restrictions, approved plan when applying, and verification constraints. Unknowns remain explicit.

## Output

Assessment with alternatives or actual transformation evidence and outer Implementation status, verified Git result when authorized, and blockers. Report verified whole-intention no-change separately from applied changes; follow the outer lifecycle's evidence and dependency checks, without empty commits. No independent Review or PR readiness claim.

## Boundary

Assessment does not authorize edits; apply does not authorize silent behavioral changes, unrelated source, unapproved effects, push, PR creation, merge, release or deployment. Keep prior restrictions and stop before unapproved edits.
