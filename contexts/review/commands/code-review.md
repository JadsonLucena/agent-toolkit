---
name: code-review
description: "Review a bounded code change or PR diff read-only with evidence-backed findings and a verdict in advisory or gate profile. Use for explicit review and pre-PR checks, not routine implementation checks."
---

# Code Review

## Intent

Perform an evidence-based review in the requested `advisory` or independently enforced `gate` profile, producing portable findings and a single verdict without authorizing PR creation.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Use to review a specified PR, branch diff, commit/range, file set, or current workspace changes. Invocation authorizes read-only inspection and non-destructive verification only where allowed by the runtime, including risk-selected collaboration between read-only review agents if the platform supports isolation and peer messaging. It does not authorize remediation or PR publication.

**Mandatory semantics; optional adapter:** Freeze repository, target SHA/workspace fingerprint, full Git inventory, risk and separable concerns before any review. The Python runner is a reference implementation, not a mandatory runtime. Hosts may perform preparation, authorized review and evidence validation through native capabilities with the same semantic guarantees. The adapter-specific CLI flags and examples belong in `adapters/review/README.md`; record which checks actually ran and their provenance.

## Uses

* Agent: `contexts/review/agents/code-reviewer.md`
* Skill: `contexts/review/skills/review-change/SKILL.md`
* Rule: `contexts/review/rules/code-review.md`
* Output contract: `contracts/review-evidence.md`
* Optional input contract: `contracts/test-evidence.md`

## Inputs

* Explicit target or identified current workspace change, intended comparison base when known, and `review_profile: advisory | gate`. Profile meaning is in `contexts/review/rules/code-review.md`. Whether the record satisfies a ready pull request is decided in `contexts/git/rules/pull-request.md`. The Python reference CLI exposes `--review-profile`; any host can implement equivalent semantics.
* Resolve review continuity under the Review Rule before selecting the current investigation: use the last reliably reconciled target for the same requested change, recover attributable prior evidence when available, and honor an explicit full review request. Round 1 investigation covers the impact of the requested change; later rounds cover that round's delta impact, invalidated dependencies, and open finding anchors. Missing history is a requested-change investigation fallback, not permission to review only the last commit or the untouched repository. No change of profile or publication authority is inferred.
* Optional change objective, Change Boundary, requirements, scenarios, work item, ADRs, PR claims, test evidence, risk constraints or project review instructions.
* Determine available host capabilities, risk profile, relevant concerns and verified reviewer isolation according to `contexts/review/skills/coordinate-review-team/SKILL.md`. Adapter-specific CLI syntax and aliases are documented only in `adapters/review/README.md`.
* Optional helper opt-out `--no-ocr` (or equivalent host-native setting) follows the mandatory behavior in `contexts/review/rules/code-review.md`.

**Helper policy:** Optional OCR and native fallback are defined once in `contexts/review/rules/code-review.md`. No helper result proves review completion; inspect all original Git paths.

## Output

A `PASS`, `FAIL`, or `INCOMPLETE` machine verdict labeled by `review_profile` (for example `PASS (advisory)` in the human report), with the frozen target, complete scope, calibrated findings, documentation assessment (including justified non-applicability), observed checks and collaboration evidence. Format follows `contracts/review-evidence.md` and `contexts/review/templates/human-review-report.md`; checklist heuristics are never automatic blockers.

For known applicable work-item acceptance conditions, return the Review Evidence Contract's post-review handoff after the verdict. For direct invocations, return the resulting synchronization obligation and evidence to the outer invoking workflow, which must route the scoped handoff immediately after Review to Backlog Publication for its preview when supported; otherwise report pending synchronization. No Coordinator is required. The review command itself remains read-only and does not authorize tracker mutation.

## Boundary

Read-only. Does not authorize changing code or tests, staging, committing, pushing, creating/publishing PRs or review comments, approving a hosted PR, merging, releasing, deploying, installing OCR, or transmitting code to an unapproved provider. If the target or evidence cannot be inspected, record `INCOMPLETE` rather than inventing a clean review.

