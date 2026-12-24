---
name: prepare-pr
description: "Inspect an implemented diff to prepare PR scope, title, description, checks, and readiness. Use for read-only preparation, not remote PR creation."
---

# Prepare PR

## Intent

Inspect an implemented change and prepare a truthful, reviewable pull request title, description, scope assessment, verification summary, and readiness state.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Use when a branch or diff is intended for review and needs to be reconciled with its objective, repository conventions, PR template, tests/evidence, and reviewability constraints.

Invocation authorizes read-only repository inspection and non-destructive project verification when available, including discovery of effective hooks/CI, execution of missing authorized lint/tests and established coverage checks, and reconciliation of contract-eligible Code Review evidence under `contracts/review-evidence.md`. Advisory does not require a separate reviewer session or gate attestation; a gate claim still requires both. It does not authorize push or remote PR creation or modification. Preparation may report missing evidence as a local `draft`/`blocked` state, but PR-purpose push and remote PR creation (ready or Draft) require the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md` to pass first.

## Uses

* Agent: `contexts/git/agents/git-engineer.md`
* Skill: `contexts/git/skills/manage-pull-request/SKILL.md` in `prepare` mode
* Rule: `contexts/git/rules/pull-request.md`
* Rule: `contexts/git/rules/git.md`
* Rule: `contexts/git/rules/gitflow.md` when applicable
* Optional contract: `contracts/work-item.md`
* Optional contract: `contracts/test-basis.md`
* Optional review evidence contract: `contracts/review-evidence.md`
* Optional contract: `contracts/test-evidence.md`

## Inputs

* Current or explicitly identified head branch/diff.
* Intended base or repository workflow evidence from which it can be determined.
* Optional PR Boundary or prior PR plan.
* Optional requirement, rule, use case, scenario, work item, defect, or slice references.
* Optional contract-eligible Code Review evidence, including the actual review profile, target identity and coverage.
* Optional completed test/verification evidence, effective hook and CI information, and corresponding code revision/scope.

## Output

A PR preparation result containing:

* readiness: `ready`, `draft`, or `blocked`;
* reconciled PR Boundary;
* scope drift, accidental-change, complexity, and decomposition findings;
* the applicable repository PR template source, or explicit fallback decision;
* proposed PR title;
* complete PR description based on the final diff;
* observed Code Review verdict/profile, target identity, coverage and applicable tests/lint evidence;
* effective hooks/CI evidence, required checks discovered, and explicitly executed missing checks;
* observed tests/checks and their results;
* unexecuted, failed, or blocked verification;
* material impacts, risks, dependencies, and remaining work.

Reconcile planned work with the approved `contracts/design-plan.md` PR boundary; report missing, stale or divergent evidence as a blocker to remote publication, not as readiness. Preserve legitimate retrospective provenance.

## Boundary

This command does not authorize modifying production/test code, staging, committing, pushing, rewriting history, creating/updating a remote PR, assigning reviewers, applying labels, enabling auto-merge, merging, closing, deleting branches, releasing, or deploying.

A preparation finding may recommend implementation or decomposition changes, but the command must not perform them without separate authorization.

Do not claim that a task, Product Slice, story, deployment, or release is complete merely because the PR is prepared or ready for review.
