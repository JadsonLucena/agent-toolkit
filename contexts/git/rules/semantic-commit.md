---
description: "Apply when composing, timing, staging, or verifying atomic commits and their messages; follow repository conventions before defaulting to Conventional Commits."
alwaysApply: false
---

# Semantic Commit Rules

## Core Principles

* Follow the repository's established commit convention; it takes precedence over every default defined in this document. If none exists, use Conventional Commits.
* Use the structure `<type>[optional scope][!]: <summary>`, with an optional body and footer section.
* Derive commit semantics from the intent of the change, not merely from the files modified.
* Derive commit semantics only from supported evidence such as the staged diff, surrounding code, tests, issue context, repository conventions, and explicit developer intent.
* If the primary intention, semantic type, scope, breaking-change status, or relationship between changes cannot be determined with sufficient confidence, ask the developer rather than guessing or inventing semantics.
* The commit message must describe all and only the changes included in the commit.
* Commits must be atomic: each commit must represent one logical intent that is coherent, independently reviewable, and reversible without unrelated collateral changes.

## Specification and Style

* When Conventional Commits applies, it defines the semantic structure of the commit message.
* Follow the Angular Commit Message Guidelines for summary and body style, with the refinements and limits defined below taking precedence.

## Type

* The type must communicate the primary intention of the change.
* Use `feat` when introducing a new capability or feature.
* Use `fix` when correcting incorrect behavior.
* Other types such as `build`, `chore`, `ci`, `docs`, `perf`, `refactor`, `style`, and `test` may be used when they match repository conventions and the actual intent.
* Prefer the most specific applicable type; avoid generic types such as `chore` when another established type communicates the intent more precisely.

## Scope

* A scope is optional and must be used only when it adds meaningful context.
* When used, write the scope in parentheses immediately after the type: `<type>(<scope>): <summary>`.
* Use a noun that intuitively identifies a stable section of the codebase, such as a domain, component, package, subsystem, or other established project area.
* Prefer stable semantic scopes over incidental file paths unless the repository explicitly defines file- or directory-based scopes.
* Keep scope naming consistent with established repository conventions.

## Summary

* Use the imperative, present tense.
* Start with a lowercase letter.
* Do not end with a period.
* Keep the summary concise, specific, and faithful to the committed change.
* Apply the length limit to the entire header line, including type, scope, and `!`, because they share the same budget as the summary.
* Follow the repository's configured header length limit when one exists, such as a commit-message linter rule; otherwise keep the header at or below 72 characters and aim for about 50, treating the Angular limit of 100 characters as the outer bound rather than a target.
* When the summary does not fit, move the detail to the body instead of truncating the intent, abbreviating cryptically, or dropping the type or scope.
* Treat a summary that cannot express the change within the limit as a possible sign of a non-atomic commit, and reconsider splitting before shortening.

## Body

* Separate the body from the header with a blank line.
* Use the imperative, present tense.
* Describe and justify the change when the summary alone is insufficient.
* Explain the motivation, relevant context, tradeoffs, or consequences.
* When useful, compare the previous behavior with the new behavior.

## Footer

* Separate the footer section from the body with a blank line.
* Include only references and metadata supported by repository or user context.
* Use trailer-compatible footer tokens when applicable.
* When Conventional Commits is the fallback, use `<token>: <value>` or `<token> #<value>` semantics and use `-` instead of whitespace in footer tokens except for `BREAKING CHANGE`.
* Do not invent issue identifiers, references, reviewers, acknowledgements, or metadata.

## Breaking Changes

* Mark a backward-incompatible change with `!`, a `BREAKING CHANGE:` footer, or both.
* Place `!` immediately before `:` when no scope exists or immediately after the scope when one exists.
* A breaking change may occur with any commit type.
* If `!` is used without a `BREAKING CHANGE:` footer, the summary must clearly communicate the compatibility break.
* Prefer a `BREAKING CHANGE:` footer when consumer impact, migration requirements, removed behavior, or replacement behavior requires explanation.
* Describe what compatibility is broken and, when known, how consumers should migrate.
* Standardize new messages on `BREAKING CHANGE:`; accept `BREAKING-CHANGE:` when parsing existing Conventional Commit history.

## Atomic Intention and Separation Test

An **atomic intention** is the smallest meaningful change with one identifiable reason to accept or revert it, a coherent observable outcome, and enough associated verification to judge that outcome. It may include production code, tests and documentation. A card, task, work item, PR, release, file or individual RED/GREEN/REFACTOR cycle is **not** itself a commit boundary.

**Before the first source or test edit**, inspect the entire authorized change, existing behavior and working-tree state. Enumerate candidate intentions in a durable approved Design Plan under `contracts/design-plan.md`: purpose, affected behavior, verification, meaningful independent reversal, dependency order and proposed valid intermediate state. Even when there is only one intention, identify it and persist/present it before editing; no tracked application document is required. Unknown scope is a reason to investigate, not to assume the entire card is indivisible.

Apply this **separation test** before implementation and again to the staged diff:

1. Can change A be completed and verified with B still absent, leaving the repository in a buildable, safe and behaviorally coherent state?
2. Can B later be removed or reverted while A remains useful and valid, or does A have its own distinct reason to be accepted or rolled back?
3. Can A and B be reviewed, deferred or rolled back for different reasons without falsifying their shared guarantees?

When the evidence supports separate meaningful outcomes, **create separate ordered commits**, even when they share a ticket, files, deployment or PR. A dependency B → A establishes **commit order**, not an automatic reason to combine them. A and B need not be independently revertible in both directions: an experiment can be reverted without reverting its prerequisite.

For example, retiring a legacy retention flag may be a complete first commit if its replacement strategy works and tests pass without the experiment. An optional payment experiment that consumes the new strategy is then a second commit; reverting the experiment leaves the baseline change intact. Do not combine them merely because the experiment calls a changed method. If the first change genuinely cannot be made valid alone, consider a small compatibility/seam commit or document the specific invariant that makes separation unsafe before grouping. **An untested intermediate state is not proof that no safe split exists.**

Several TDD cycles may belong to one intention only when they jointly establish one inseparable behavior that cannot satisfy this separation test as distinct verified outcomes. Conversely, a completed independent behavior closes its intention even when the card has more acceptance criteria. External task-level or "one commit per card" cadence is subordinate to Git's atomicity rule; it cannot override this test. Reassess the plan when investigation uncovers an unanticipated intention, and stop before mixing its edits with the current unit.

## Atomicity

* Do not combine unrelated intentions in the same commit.
* When a change maps to multiple semantic types, split it whenever the resulting units remain valid, understandable, and appropriately verifiable.
* Split changes that have different purposes or can be meaningfully reviewed or reverted separately.
* A plan, branch, pull request, or single delivery is not a commit unit. Split intents that can be reverted separately even when they ship together.
* Keep changes together only when a concrete required invariant would be violated by every reasonable separately verifiable intermediate state; a later change depending on an earlier valid commit is not enough. Record the invariant and why a compatibility/seam step cannot preserve it.
* A file that contains two intents is split with hunk staging. The cost of hunk staging does not justify one commit. That exception applies only when no hunk cut leaves each commit coherent and verifiable. Reaching for it to avoid hunk staging means split or ask.
* Implementation and its directly related tests normally belong to the same commit when they jointly constitute one behavior change.
* Atomicity is based on logical intent and dependency, not file boundaries, file count, or diff size.

## Commit Timing During Authorized Implementation

* An authorized implementation permits local commits of its completed, in-scope atomic intentions unless the task or repository policy explicitly prohibits commits. It does not authorize other Git or remote operations.
* A plan or implementation request does not need to repeat the word `commit`: silence about local commits is not a prohibition. Resolve effective permission from the invoking Command (or explicit user operation authorization on direct entry), authorized mutation scope, and caller/repository restrictions. Skill selection, a stage name, or read-only assessment alone grants no mutation or commit authority.
* Commit each preidentified or newly discovered completed intention with actual authorized changes once its staged unit satisfies the Pre-Commit Verification in `contexts/git/rules/git.md`, before starting a separable next intention. Do not accumulate completed intentions in the working tree awaiting a later commit request. A verified no-change outcome is not a commit unit; consume the Design Plan execution-evidence policy for its disposition, without empty commits, fabricated SHA or bypass of dependency checks.
* Do not commit an incomplete intention, unrelated pre-existing working-tree or staged changes, or work belonging to the next intention. If the current unit cannot be verified, stop rather than proceeding.
* A later explicit request to commit remaining authorized changes still follows Atomicity; it does not authorize a snapshot commit combining separable intentions.

## Commit Plan Conformance

* For agent implementation, require approved plan version/digest and verifiable pre-edit intention start; compare actual staged hunks and unstaged changes to exactly one active intention, reapply separation test, check predecessor completion, verification and safe intermediate state. Missing approval, pre-edit evidence, unknown scope, mixed intentions or stale evidence blocks commit; split staging or obtain a revised approved plan before new edits. An approved overly broad intention never waives atomicity.
* Record the verified actual SHA against the intention in the execution record, not in the semantic commit message. Do not advance until a failed or uncertain handoff is reconciled.
* Explicit retrospective commit requests for independently existing human/external work may reconstruct a post-hoc partition with observed provenance. Do not use that path to regularize agent edits lacking the mandatory pre-edit plan or to clear known blockers. Unknown provenance blocks until resolved.

## Quality Guardrails

* Base the message on the actual staged changes or intended patch when available.
* Compare the staged diff with the pre-edit intention list and rerun the separation test; verify it represents exactly one coherent logical unit before committing, and split it when it does not.
* Do not hide unrelated changes behind a broad or ambiguous commit message.
* Do not create a commit without the pre-commit verification required by `contexts/git/rules/git.md`.


## Foundational Guidance

These rules synthesize established commit-message conventions with atomic-change and reviewability principles. Repository-specific commit policy remains authoritative; Conventional Commits is the fallback only when no stronger local convention applies.

Foundational references used to shape this rule include:

* *Conventional Commits 1.0.0*.
* The Angular project's Git commit message conventions, particularly their type/scope and message-style guidance.
* The official Git documentation for commit objects, interactive staging (`git add -p`) and trailer-compatible metadata.
* Martin Fowler's description of TDD as iterative RED/GREEN/REFACTOR feedback, which is distinct from a Git commit boundary.

Conventional Commit types communicate declared intent; they do not override contradictory evidence from the actual change or its compatibility impact.

## Cross-cutting security

Before potentially sensitive reads, apply the [Git Rule’s read-safety precondition](git.md#cross-cutting-security), independent of material security impact.

Apply the [canonical Security Rule](../../security/rules/security.md) for material risks in the actual Git operation, including secrets exposure, source and build integrity. Preserve existing operation-specific authority, review and publication gates; no separate security verdict or permission expansion.
